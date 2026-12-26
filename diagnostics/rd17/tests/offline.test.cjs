'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), os = require('node:os'), { execFileSync } = require('node:child_process'), { createHash } = require('node:crypto');
const Core = require('../offline-core.js'), root = path.resolve(__dirname, '../../..'), BASE = 'https://site.test/reader/', PROTO = BASE + 'issues/1/?rd17-prototype=1';
const digest = async b => createHash('sha256').update(Buffer.from(b)).digest('hex');
function storage() { const map = new Map(); return { map, match: async url => map.get(url)?.clone(), put: async (url, r) => { map.set(url, r); }, delete: async url => map.delete(url), keys: async () => [...map.keys()].map(url => ({ url })) }; }
const packed = files => { const index = {}, bodies = []; let at = 0; for (const [name, text] of Object.entries(files)) { const b = Buffer.from(text); index[name] = [at, b.length]; at += b.length; bodies.push(b); } const head = Buffer.from(JSON.stringify(index)); return Buffer.concat([Buffer.from(String(head.length).padStart(10, '0')), head, ...bodies]); };
async function site(groups, font = 'font') {
  const net = new Map(), asked = [], packs = [];
  for (const [name, files] of Object.entries(groups)) { const b = packed(files), sha256 = await digest(b), file = `${name}.${sha256.slice(0, 16)}.txt`; net.set(BASE + Core.FOLDER + file, b); packs.push({ name, file, size: b.length, sha256 }); }
  const url = 'https://archive.org/a%2FF.otf'; net.set(url, Buffer.from(font));
  net.set(BASE + Core.FOLDER + 'index.json', Buffer.from(JSON.stringify({ schemaVersion: 1, packs, fonts: [{ url, size: 4, crc32: Core.crc32(Buffer.from('font')) }] })));
  return { net, asked, packs, url, fetch: async u => { asked.push(u.split('/').pop()); const b = net.get(u); if (b === 'down') throw TypeError('Failed to fetch'); return b ? new Response(b) : new Response('', { status: 404 }); } };
}
const text = async (cache, file) => (await Core.read(cache, BASE, file))?.text();
const FIRST = { shell: { 'index.html': 'home', 'assets/js/a.js': 'è uno' }, 'issue-1': { 'issues/1/index.html': 'uno', 'content/it/issues/1/pages/004.json': '{}' } };

test('stored once, read by file, with the right type; the addresses keep working with a version or without index.html', async () => {
  const s = await site(FIRST), cache = storage(), steps = []; await Core.prepare({ cache, base: BASE, fetch: s.fetch, digest, progress: p => steps.push(p.done) });
  assert.equal(await text(cache, Core.fileOf(BASE + 'assets/js/a.js?v=9', BASE)), 'è uno'); assert.equal(await text(cache, Core.fileOf(PROTO, BASE)), 'uno'); assert.equal(await text(cache, Core.fileOf(BASE, BASE)), 'home');
  assert.match((await Core.read(cache, BASE, 'index.html')).headers.get('content-type'), /text\/html/); assert.equal(await text(cache, 'issues/5/index.html'), undefined); assert.equal(await text(cache, 'constructor'), undefined); assert.ok(await cache.match(s.url));
  assert.deepEqual(steps, [...steps].sort((a, b) => a - b)); s.asked.length = 0; await Core.prepare({ cache, base: BASE, fetch: s.fetch, digest }); assert.deepEqual(s.asked, ['index.json']);
});
test('a new version replaces the old one only when complete, downloads the changed pack only and keeps other files', async () => {
  const cache = storage(), a = await site(FIRST); await Core.prepare({ cache, base: BASE, fetch: a.fetch, digest }); await cache.put('https://x.test/index.json', new Response('mine'));
  const b = await site({ ...FIRST, 'issue-1': { 'issues/1/index.html': 'due' } }), changed = BASE + Core.FOLDER + b.packs[1].file, body = b.net.get(changed);
  b.net.set(changed, 'down'); await assert.rejects(Core.prepare({ cache, base: BASE, fetch: b.fetch, digest }), { code: 'NETWORK' }); assert.equal(await text(cache, 'issues/1/index.html'), 'uno');
  b.net.set(changed, Buffer.from('damaged')); await assert.rejects(Core.prepare({ cache, base: BASE, fetch: b.fetch, digest }), { code: 'UNAVAILABLE' }); assert.equal(await text(cache, 'issues/1/index.html'), 'uno');
  b.net.set(changed, body); b.asked.length = 0; await Core.prepare({ cache, base: BASE, fetch: b.fetch, digest }); assert.deepEqual(b.asked, ['index.json', b.packs[1].file]); assert.equal(await text(cache, 'issues/1/index.html'), 'due');
  assert.equal(await cache.match(BASE + Core.FOLDER + a.packs[1].file), undefined); assert.ok(await cache.match('https://x.test/index.json'));
});
test('the texts are ready even if the fonts are not; the private archive is asked first', async () => {
  const s = await site(FIRST, 'nope'), cache = storage(); await assert.rejects(Core.prepare({ cache, base: BASE, fetch: s.fetch, digest }), { code: 'UNAVAILABLE' }); assert.equal(await text(cache, 'index.html'), 'home');
  await Core.prepare({ cache, base: BASE, fetch: s.fetch, digest, font: async () => new Uint8Array(Buffer.from('font')) }); assert.ok(await cache.match(s.url));
});
test('turned off half way: nothing is declared ready', async () => {
  const s = await site(FIRST), cache = storage(), stop = new AbortController(); await assert.rejects(Core.prepare({ cache, base: BASE, digest, signal: stop.signal, fetch: async u => { if (/issue-1/.test(u)) stop.abort(); return s.fetch(u); } }), { code: 'STOPPED' }); assert.equal(await Core.ready(cache, BASE), null);
});
test('only the prototype: the normal Reader, videos, other sites and parts of files are left alone', () => {
  const ask = (url, more = {}) => Core.mine({ url, method: 'GET', mode: 'cors', referrer: '', range: false, ...more }, BASE);
  assert.equal(ask(PROTO, { mode: 'navigate' }), 'page'); assert.equal(ask(BASE + 'assets/js/a.js', { referrer: PROTO }), 'file'); assert.equal(ask(BASE + 'issues/1/pages/reset.css', { referrer: BASE + 'issues/1/pages/003.html' }), 'inside');
  for (const [url, more] of [[BASE + 'issues/1/index.html', { mode: 'navigate' }], [BASE + 'assets/js/a.js', { referrer: BASE + 'issues/1/index.html' }], [PROTO, { method: 'POST' }], [PROTO, { range: true }], ['https://archive.org/a.jpg', { referrer: PROTO }], ['https://site.test/other/', { referrer: PROTO }]]) assert.equal(ask(url, more), false, url);
});
test('the packs of the site hold every file that the pages of the prototype name', t => {
  const copy = fs.mkdtempSync(path.join(os.tmpdir(), 'offline-')); t.after(() => fs.rmSync(copy, { recursive: true, force: true }));
  for (const name of ['index.html', 'assets', 'issues/1', 'issues/12', 'issues/132', 'content', 'diagnostics/rd13/reader-cache-loader.js', 'diagnostics/rd17']) fs.cpSync(path.join(root, name), path.join(copy, name), { recursive: true });
  execFileSync('python3', [path.join(root, 'scripts/offline/build_offline.py'), copy]);
  const folder = path.join(copy, Core.FOLDER), list = JSON.parse(fs.readFileSync(folder + 'index.json')), names = new Set();
  for (const p of list.packs) { const b = fs.readFileSync(folder + p.file), n = Number(b.subarray(0, 10)); for (const [file] of Object.entries(JSON.parse(b.subarray(10, 10 + n)))) { assert.equal(Core.packOf(file), p.name, file); names.add(file); } }
  assert.equal(list.fonts.length, 4);
  for (const page of ['index.html', ...Core.ISSUES.map(n => `issues/${n}/index.html`)]) for (const [, link] of fs.readFileSync(path.join(root, page), 'utf8').matchAll(/<(?:script|link)[^>]*?(?:src|href)="([^"]+)"/g)) { const file = Core.fileOf(new URL(link, BASE + page).href, BASE); assert.ok(names.has(file), `${page}: ${file}`); }
});
