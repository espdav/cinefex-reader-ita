'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const root = path.resolve(__dirname, '../../..'), Archive = require('../private-archive-core.js'), { crc32 } = require('../hosting-test-core.js');
const read = f => fs.readFileSync(path.join(root, f), 'utf8'), json = f => JSON.parse(read(f)).assets, text = v => new TextEncoder().encode(v), say = b => new TextDecoder().decode(b);
const real = () => ({ manifests: Object.fromEntries(Archive.ISSUES.map(n => [n, json(`diagnostics/rd13/issue-${n}-manifest.json`)])), covers: json('diagnostics/rd13/home-covers-manifest.json'),
  data: Object.fromEntries(Archive.ISSUES.map(n => { const s = read(`issues/${n}/data.js`); return [n, JSON.parse(s.slice(s.indexOf('=') + 1).trim().replace(/;$/, ''))]; })) });
test('the real lists: every file of the pages once, within the limits of the hosting', () => {
  const sources = real(), list = Archive.groups(sources), videos = Archive.videos(sources.data);
  assert.ok(list.length + 4 < 1000); assert.equal(new Set(list.map(g => g.page)).size, list.length); assert.equal(list.filter(g => g.id.startsWith('home-')).length, 172);
  for (const n of Archive.ISSUES) {
    const wanted = Object.keys(sources.data[n].localAssets).filter(u => /^https:/.test(u) && !/\.(mp4|m4v)$/i.test(u)), have = new Set(list.filter(g => g.id.startsWith(n + '-')).flatMap(g => g.files.map(f => f.url)));
    assert.deepEqual(wanted.filter(u => !have.has(u)), [], 'issue ' + n);
  }
  for (const id of Archive.TEST) assert.ok(list.some(g => g.id === id), id);
  assert.equal(videos.length, 26); assert.equal(new Set(videos.map(v => v.file)).size, 26); assert.ok(videos.every(v => /^[\w-][\w.-]*\.mp4$/.test(v.file) && v.size > 0));
});
function small({ fail = () => false, worker = 'READER_CODE' } = {}) {
  const net = {}, asset = (url, body) => { net[url] = text(body); return { url, type: 'image', size: body.length, crc32: crc32(text(body)) }; }, u = n => 'https://a.test/' + n, disk = new Map(), asked = [];
  const cover = asset(u('cover.jpg'), 'cover'); net[u('f.otf')] = text('font'); net[u('v.mp4')] = text('film');
  const sources = { covers: [cover], manifests: { 1: [cover, asset(u('C-1-p3-a.jpg'), 'one'), asset(u('C-1-p3-b.png'), 'two!')], 12: [], 132: [asset(u('C-132-p17.1-a.jpg'), 'three')] },
    data: { 1: {}, 12: {}, 132: { localAssets: { [u('f.otf')]: { size: 4, crc: crc32(text('font')) } }, mediaSources: { 'assets/videos/V.mp4': { url: u('v.mp4'), bytes: 4 } } } } };
  const folder = { read: async p => disk.get(p) || null, write: async (p, b) => { if (fail('write', p)) throw Object.assign(Error('no'), { name: 'NotAllowedError' }); disk.set(p, new Uint8Array(b)); } };
  const run = (more = {}) => Archive.prepare({ sources, worker, folder, wait: async () => {}, fetch: async url => { asked.push(url); return fail('net', url) ? new Response('', { status: 503 }) : new Response(net[url]); }, ...more });
  return { run, disk, asked, net, u };
}
test('packs, videos and index, with the check of the code written before anything else', async () => {
  const s = small(), out = await s.run(), index = JSON.parse(say(s.disk.get('cloudflare/index.json')));
  assert.equal(out.complete, true); assert.equal([...s.disk.keys()][0], 'cloudflare/_worker.js'); assert.equal([...s.disk.keys()].at(-1), 'cloudflare/index.json');
  assert.equal(say(s.disk.get('cloudflare/real/1-3.bin')), 'onetwo!'); assert.equal(say(s.disk.get('cloudflare/real/132-fonts.bin')), 'font'); assert.equal(say(s.disk.get('backblaze/132-V.mp4')), 'film');
  assert.deepEqual(index.videos, [{ issue: 132, name: 'V.mp4', file: '132-V.mp4', url: s.u('v.mp4'), size: 4, crc32: crc32(text('film')) }]); assert.deepEqual([index.private, index.neutral], [true, undefined]);
  const before = s.asked.length; assert.equal((await s.run()).complete, true); assert.equal(s.asked.length, before, 'a second run downloads nothing');
  s.disk.get('cloudflare/real/1-3.bin')[0] ^= 1; await s.run(); assert.equal(s.asked.length, before + 2, 'only the damaged pack'); assert.equal(say(s.disk.get('cloudflare/real/1-3.bin')), 'onetwo!');
});
test('without the check of the code nothing of the magazine is written', async () => {
  for (const s of [small({ worker: 'other' }), small({ fail: (what, p) => what === 'write' && p.endsWith('_worker.js') })]) { await assert.rejects(s.run(), /WORKER/); assert.equal(s.asked.length, 0); assert.equal(s.disk.size, 0); }
});
test('a file missing or different leaves no index, and the next run asks for that one only', async () => {
  let broken = true; const s = small({ fail: (what, url) => broken && what === 'net' && url.endsWith('v.mp4') }), first = await s.run();
  assert.deepEqual([first.complete, first.failed.length, s.disk.has('cloudflare/index.json')], [false, 1, false]); broken = false; s.asked.length = 0; assert.equal((await s.run()).complete, true); assert.deepEqual(s.asked, [s.u('v.mp4')]);
  const t = small(); t.net[t.u('C-1-p3-a.jpg')] = text('ONE'); const out = await t.run(); assert.deepEqual([out.complete, out.failed[0].reason], [false, 'DIFFERENT']); assert.equal(t.disk.has('cloudflare/real/1-3.bin'), false);
});
test('interrupted: it stops without an index', async () => { const s = small(); let n = 0; const out = await s.run({ workers: 1, stopped: () => ++n > 3 }); assert.equal(out.complete, false); assert.equal(s.disk.has('cloudflare/index.json'), false); });
test('a slow file is waited for as long as it moves; a silent one is given up and asked for again', async () => {
  const s = small(), film = s.u('v.mp4'); let asked = 0;
  const drip = (parts, end) => new Response(new ReadableStream({ async start(c) { for (const p of parts) { await new Promise(r => setTimeout(r, 30)); c.enqueue(text(p)); } if (end) c.close(); } }));
  const seen = [], out = await s.run({ stall: 60, onFile: (f, at) => { if (f.url === film) seen.push(at); }, fetch: async url => url !== film ? new Response(s.net[url]) : drip(['f', 'i', 'l', 'm'].slice(0, ++asked === 1 ? 2 : 4), asked > 1) });
  assert.equal(out.complete, true); assert.equal(asked, 2); assert.deepEqual(seen, [1, 2, null, 1, 2, 3, 4, null]); assert.equal(say(s.disk.get('backblaze/132-V.mp4')), 'film');
});
test('«Interrompi» stops also a file that never arrives', async () => {
  const s = small(); let halt = false; setTimeout(() => { halt = true; }, 50);
  const out = await s.run({ stopped: () => halt, fetch: () => new Promise(() => {}) }); assert.equal(out.complete, false); assert.equal(out.failed[0].reason, 'STOPPED');
});

test('the whole archive: every file once, within the free plan, with the packs of the first three issues unchanged', () => {
  const every = Array.from({ length: 172 }, (_, i) => i + 1), few = real(), sources = { covers: few.covers, manifests: {}, data: {} };
  for (const n of every) {
    const s = read(`issues/${n}/data.js`), data = sources.data[n] = JSON.parse(s.slice(s.indexOf('=') + 1).trim().replace(/;$/, ''));
    sources.manifests[n] = few.manifests[n] || Object.entries(data.localAssets).filter(([u]) => /^https:/.test(u) && !/\.(mp4|m4v|otf)$/i.test(u)).map(([url, m]) => ({ url, type: 'image', size: m.size, crc32: m.crc }));
  }
  const list = Archive.groups(sources, every), at = new Map(list.map(g => [g.id, g])), videos = Archive.videos(sources.data, every);
  assert.ok(list.length + 4 < 19500, String(list.length)); assert.equal(at.size, list.length);
  for (const n of every) { const have = list.filter(g => g.id.startsWith(n + '-')).flatMap(g => g.files.map(f => f.url)), wanted = sources.manifests[n].map(f => f.url).concat(Object.keys(sources.data[n].localAssets).filter(u => /^https:.*\.otf$/i.test(u))); assert.deepEqual([...new Set(have)].sort(), [...new Set(wanted)].sort(), 'issue ' + n); assert.equal(new Set(have).size, have.length); }
  for (const group of Archive.groups(real())) assert.deepEqual(at.get(group.id), group);
  assert.equal(videos.length, 751); assert.equal(new Set(videos.map(v => v.file)).size, 751);
  const index = JSON.stringify({ groups: list, videos }); console.log('packs', list.length, 'index MB', (index.length / 1e6).toFixed(1), 'gzip', (require('node:zlib').gzipSync(index).length / 1e6).toFixed(1));
});
