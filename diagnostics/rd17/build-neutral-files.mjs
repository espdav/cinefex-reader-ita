// RD-17: builds the neutral files for the hosting test. No magazine content is copied or downloaded:
// only the sizes of real images are used, to create noise images of the same weight.
// Usage: node diagnostics/rd17/build-neutral-files.mjs <output folder>
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const PAGES = { 1: [6, 9, 13, 14], 12: [10, 12, 15, 19], 132: [17, 19, 23, 31] }; // Issues of the prototype.
const COVERS = 12, PACK = 24 * 1048576; // Cloudflare Pages accepts files up to 25 MiB.

function noise(seed, length) { // Deterministic and incompressible.
  const out = Buffer.alloc(length);
  let x = (seed * 2654435761) >>> 0 || 1;
  for (let i = 0; i < length; i++) { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; out[i] = x & 255; }
  return out;
}
function chunk(type, data) {
  const body = Buffer.concat([Buffer.from(type), data]), out = Buffer.alloc(body.length + 8);
  out.writeUInt32BE(data.length, 0); body.copy(out, 4); out.writeUInt32BE(zlib.crc32(body) >>> 0, body.length + 4);
  return out;
}
// A valid PNG of exactly `size` bytes; an extra chunk fills the last bytes.
export function neutralPng(size, seed) {
  const width = 320, line = width * 3 + 1, height = Math.max(1, Math.floor((size - 400) / 1.001 / line) - 1);
  const pixels = noise(seed, line * height);
  for (let y = 0; y < height; y++) pixels[y * line] = 0;
  const head = Buffer.alloc(13);
  head.writeUInt32BE(width, 0); head.writeUInt32BE(height, 4); head.set([8, 2, 0, 0, 0], 8);
  const parts = [Buffer.from('89504e470d0a1a0a', 'hex'), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(pixels, { level: 0 }))], end = chunk('IEND', Buffer.alloc(0));
  const fill = size - parts.reduce((n, p) => n + p.length, 0) - end.length - 12;
  if (fill < 0) throw Error('Size too small: ' + size);
  return Buffer.concat([...parts, chunk('teSt', noise(seed + 7, fill)), end]);
}
export function sample() {
  const load = (file, name) => { const w = {}; vm.runInNewContext(fs.readFileSync(path.join(root, file), 'utf8'), { window: w }); return name ? w[name] : w; };
  const groups = [], covers = [];
  for (const [issue, numbers] of Object.entries(PAGES)) {
    const assets = load(`issues/${issue}/data.js`, 'ISSUE').localAssets;
    for (const n of numbers) {
      const images = Object.entries(assets).filter(([url]) => /^https:\/\/archive\.org\/.*\.(png|jpe?g)$/i.test(url) && Number(/[-_]p(\d+)[^/]*$/i.exec(url)?.[1]) === n);
      if (!images.length) throw Error(`No images: issue ${issue}, page ${n}`);
      groups.push({ id: `${issue}-${n}`, label: `Fascicolo ${issue}, pagina ${n}`, files: images.map(([url, m]) => ({ url, size: m.size })) });
    }
  }
  for (const entry of Object.values(load('assets/data/catalog.js')).find(Array.isArray).slice(0, COVERS)) {
    const meta = load(`issues/${entry.issue}/data.js`, 'ISSUE').localAssets[entry.cover];
    if (meta) covers.push({ url: entry.cover, size: meta.size });
  }
  groups.unshift({ id: 'home', label: `Home, ${covers.length} copertine`, files: covers });
  return groups;
}
export function build(output) {
  fs.mkdirSync(path.join(output, 'single'), { recursive: true });
  fs.mkdirSync(path.join(output, 'page'), { recursive: true });
  const groups = sample(), all = [];
  let offset = 0, seed = 1;
  for (const group of groups) {
    const page = [];
    let inside = 0;
    for (const file of group.files) {
      const data = neutralPng(file.size, seed++);
      Object.assign(file, { name: `single/${seed}.png`, crc32: zlib.crc32(data) >>> 0, offset, inside });
      fs.writeFileSync(path.join(output, file.name), data);
      page.push(data); all.push(data);
      offset += data.length; inside += data.length;
    }
    group.page = `page/${group.id}.bin`;
    fs.writeFileSync(path.join(output, group.page), Buffer.concat(page));
  }
  if (offset > PACK) throw Error('The sample does not fit in one pack');
  fs.writeFileSync(path.join(output, 'pack.bin'), Buffer.concat([...all, Buffer.alloc(PACK - offset)]));
  fs.writeFileSync(path.join(output, 'index.json'), JSON.stringify({ schemaVersion: 1, neutral: true, pack: 'pack.bin', packSize: PACK, groups }));
  fs.writeFileSync(path.join(output, '_headers'), '/*\n  Access-Control-Allow-Origin: *\n  Access-Control-Expose-Headers: Content-Range, Content-Length\n  X-Robots-Tag: noindex\n/single/*\n  Cache-Control: public, max-age=31536000, immutable\n/page/*\n  Cache-Control: public, max-age=31536000, immutable\n/pack.bin\n  Cache-Control: public, max-age=31536000, immutable\n');
  fs.copyFileSync(path.join(root, 'diagnostics/rd17/archive-worker.mjs'), path.join(output, '_worker.js')); // Asks for the code.
  fs.writeFileSync(path.join(output, 'index.html'), '<!doctype html><meta charset="utf-8"><title>RD-17</title><p>File neutri per una prova di velocità. Nessun contenuto della rivista.</p>\n');
  return { groups: groups.length, images: all.length, bytes: offset };
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (!process.argv[2]) throw Error('Output folder required');
  console.log(build(path.resolve(process.argv[2])));
}
