'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), os = require('node:os'), { execFileSync } = require('node:child_process'), { createHash } = require('node:crypto');
const root = path.resolve(__dirname, '../../..'), Core = require(path.join(root, 'assets/js/offline-core.js')), BASE = 'https://site.test/reader/';
const digest = async b => createHash('sha256').update(Buffer.from(b)).digest('hex');
function storage() { const map = new Map(); return { map, match: async url => map.get(url)?.clone(), put: async (url, r) => { map.set(url, r); }, delete: async url => map.delete(url), keys: async () => [...map.keys()].map(url => ({ url })) }; }
const packed = files => { const index = {}, bodies = []; let at = 0; for (const [name, text] of Object.entries(files)) { const b = Buffer.from(text); index[name] = [at, b.length]; at += b.length; bodies.push(b); } const head = Buffer.from(JSON.stringify(index)); return Buffer.concat([Buffer.from(String(head.length).padStart(10, '0')), head, ...bodies]); };
async function site(packsOf, font = 'font') {
  const net = new Map(), asked = [], packs = [];
  for (const [name, unsorted] of Object.entries(packsOf)) { const files = Object.fromEntries(Object.entries(unsorted).sort()), b = packed(files), sha256 = await digest(b), file = `${name}.${sha256.slice(0, 16)}.txt`; net.set(BASE + Core.FOLDER + file, b); packs.push({ name, group: name.split('.')[0], first: Object.keys(files)[0], file, size: b.length, sha256 }); }
  const url = 'https://archive.org/a%2FF.otf'; net.set(url, Buffer.from(font));
  net.set(BASE + Core.FOLDER + 'index.json', Buffer.from(JSON.stringify({ schemaVersion: 2, packs, fonts: [{ url, size: 4, crc32: Core.crc32(Buffer.from('font')) }] })));
  return { net, asked, packs, url, fetch: async u => { asked.push(u.split('/').pop()); const b = net.get(u); if (b === 'down') throw TypeError('Failed to fetch'); return b ? new Response(b) : new Response('', { status: 404 }); } };
}
const text = async (cache, file) => (await Core.read(cache, BASE, file))?.text(), prepare = (cache, s, more) => Core.prepare({ cache, base: BASE, fetch: s.fetch, digest, ...more });
const FIRST = { 'shell.0': { 'index.html': 'home', 'assets/js/a.js': 'è uno' }, 'issue-1.0': { 'issues/1/index.html': 'uno', 'content/it/issues/1/pages/004.json': '{}' }, 'search.0': { 'assets/data/search/meta.js': 'meta', 'assets/data/search/words/aa.js': 'aa' }, 'search.1': { 'assets/data/search/words/mm.js': 'mm' } };

test('stored once, read by file, with the right type; the addresses keep working with a version or without index.html', async () => {
  const s = await site(FIRST), cache = storage(), steps = []; await prepare(cache, s, { progress: p => steps.push(p.done) });
  assert.equal(await text(cache, Core.fileOf(BASE + 'assets/js/a.js?v=9', BASE)), 'è uno'); assert.equal(await text(cache, Core.fileOf(BASE + 'issues/1/?rd17-prototype=1', BASE)), 'uno'); assert.equal(await text(cache, Core.fileOf(BASE, BASE)), 'home');
  assert.equal(await text(cache, 'assets/data/search/words/aa.js'), 'aa'); assert.equal(await text(cache, 'assets/data/search/words/mm.js'), 'mm'); assert.equal(await text(cache, 'assets/data/search/words/zz.js'), undefined);
  assert.match((await Core.read(cache, BASE, 'index.html')).headers.get('content-type'), /text\/html/); assert.equal(await text(cache, 'issues/5/index.html'), undefined); assert.equal(await text(cache, 'constructor'), undefined); assert.ok(await cache.match(s.url));
  assert.deepEqual(steps, [...steps].sort((a, b) => a - b)); s.asked.length = 0; await prepare(cache, s); assert.deepEqual(s.asked, ['index.json']);
});
test('the first time, what has arrived can be read at once and the rest goes on from there', async () => {
  const s = await site(FIRST), cache = storage(), last = BASE + Core.FOLDER + s.packs[3].file, body = s.net.get(last); s.net.set(last, 'down');
  await assert.rejects(prepare(cache, s), { code: 'NETWORK' }); assert.equal(await text(cache, 'issues/1/index.html'), 'uno'); assert.equal((await Core.ready(cache, BASE)).complete, undefined);
  s.net.set(last, body); s.asked.length = 0; await prepare(cache, s); assert.deepEqual(s.asked, ['index.json', s.packs[3].file, 'a%2FF.otf']); assert.equal((await Core.ready(cache, BASE)).complete, true);
});
test('a new version replaces the old one only when complete, downloads the changed pack only and keeps other files', async () => {
  const cache = storage(), a = await site(FIRST); await prepare(cache, a); await cache.put('https://x.test/index.json', new Response('mine'));
  const b = await site({ ...FIRST, 'issue-1.0': { 'issues/1/index.html': 'due' } }), changed = BASE + Core.FOLDER + b.packs[1].file, body = b.net.get(changed);
  b.net.set(changed, 'down'); await assert.rejects(prepare(cache, b), { code: 'NETWORK' }); assert.equal(await text(cache, 'issues/1/index.html'), 'uno');
  b.net.set(changed, Buffer.from('damaged')); await assert.rejects(prepare(cache, b), { code: 'UNAVAILABLE' }); assert.equal(await text(cache, 'issues/1/index.html'), 'uno');
  b.net.set(changed, body); b.asked.length = 0; await prepare(cache, b); assert.deepEqual(b.asked, ['index.json', b.packs[1].file]); assert.equal(await text(cache, 'issues/1/index.html'), 'due');
  assert.equal(await cache.match(BASE + Core.FOLDER + a.packs[1].file), undefined); assert.ok(await cache.match('https://x.test/index.json'));
});
test('renewed once a day, and only after the fonts too have arrived', async () => {
  const s = await site(FIRST, 'nope'), cache = storage(), at = 1e12, day = 86400000, state = () => Core.ready(cache, BASE); await assert.rejects(prepare(cache, s, { now: () => at }), { code: 'UNAVAILABLE' });
  assert.equal(await text(cache, 'index.html'), 'home'); assert.equal(Core.recent(await state(), at), false);
  await prepare(cache, s, { now: () => at, font: async () => new Uint8Array(Buffer.from('font')) }); assert.ok(await cache.match(s.url));
  assert.equal(Core.recent(await state(), at + day - 1), true); assert.equal(Core.recent(await state(), at + day), false); assert.equal(Core.recent(await state(), at - 1), false); assert.equal(Core.recent(null), false);
});
test('turned off half way: nothing is declared complete', async () => {
  const s = await site(FIRST), cache = storage(), stop = new AbortController(); await assert.rejects(prepare(cache, s, { signal: stop.signal, fetch: async u => { if (/shell/.test(u)) stop.abort(); return s.fetch(u); } }), { code: 'STOPPED' }); assert.equal(await Core.ready(cache, BASE), null);
});
test('images, videos, other sites, parts of files and the packs themselves are left alone', () => {
  const ask = (url, more = {}) => Core.mine({ url, method: 'GET', mode: 'cors', range: false, ...more }, BASE);
  assert.equal(ask(BASE + 'issues/9/', { mode: 'navigate' }), 'page'); assert.equal(ask(BASE + 'assets/js/a.js'), 'file'); assert.equal(ask('https://archive.org/x/F.otf'), 'font');
  for (const [url, more] of [[BASE, { method: 'POST' }], [BASE + 'a.js', { range: true }], ['https://archive.org/a.jpg'], ['https://archive.org/a.mp4'], ['https://site.test/other/'], [BASE + Core.FOLDER + 'shell.0.txt']]) assert.equal(ask(url, more), false, url);
});
test('every page loads the offline mode once, in the prototype too, and one worker only is registered', () => {
  const read = file => fs.readFileSync(path.join(root, file), 'utf8');
  for (const file of ['index.html', 'titles.html', 'search.html', 'session.html', ...Array.from({ length: 172 }, (_, i) => `issues/${i + 1}/index.html`)]) assert.equal(read(file).split('assets/js/offline.js?v=').length, 2, file);
  assert.ok(!read('diagnostics/rd17/reader-archive.js').includes("'offline.js'")); assert.ok(!fs.existsSync(path.join(root, 'rd17-offline-sw.js')));
  for (const name of ['rd17', 'rd20']) { const code = read(`diagnostics/${name}/reader-archive.js`); assert.ok(code.includes(`'${Core.CACHE}'`)); assert.ok(code.includes(`getItem('cinefex-${name}-offline')`)); } assert.ok(read('assets/js/offline.js').includes(`'${Core.CACHE}'`));
});
test('the packs of the site hold every page and every file that the pages name, each where it is looked for', t => {
  const copy = fs.mkdtempSync(path.join(os.tmpdir(), 'offline-')); t.after(() => fs.rmSync(copy, { recursive: true, force: true }));
  for (const name of ['index.html', 'titles.html', 'search.html', 'session.html', 'assets', 'issues', 'content', 'diagnostics']) fs.symlinkSync(path.join(root, name), path.join(copy, name));
  execFileSync('python3', [path.join(root, 'scripts/offline/build_offline.py'), copy]);
  const folder = path.join(copy, Core.FOLDER), list = JSON.parse(fs.readFileSync(folder + 'index.json')), names = new Set();
  for (const p of list.packs) { const b = fs.readFileSync(folder + p.file), n = Number(b.subarray(0, 10)); assert.ok(b.length < 6e6, p.name); for (const file of Object.keys(JSON.parse(b.subarray(10, 10 + n)))) { assert.equal(Core.packOf(list.packs, file)?.name, p.name, file); names.add(file); } }
  assert.equal(list.fonts.length, 4);
  const pages = ['index.html', 'titles.html', 'search.html', 'session.html', ...Array.from({ length: 172 }, (_, i) => `issues/${i + 1}/index.html`)];
  for (const page of pages) for (const [, link] of fs.readFileSync(path.join(root, page), 'utf8').matchAll(/<(?:script|link)[^>]*?(?:src|href)="([^"]+)"/g)) { const file = Core.fileOf(new URL(link, BASE + page).href, BASE); assert.ok(names.has(file), `${page}: ${file}`); }
});
test('the Reader and the two prototypes are independent, and what they have in common is stored once', async () => {
  const s = await site({ ...FIRST, 'issue-5.0': { 'issues/5/index.html': 'cinque' } }), cache = storage(), packs = () => [...cache.map.keys()].filter(u => u.endsWith('.txt')).length, get = (file, owner) => Core.read(cache, BASE, file, owner).then(r => r?.text());
  await prepare(cache, s, { owner: 'rd20' }); assert.equal(packs(), 2); assert.equal(await get('issues/1/index.html', 'rd20'), 'uno'); assert.equal(await get('issues/1/index.html'), undefined); assert.equal(await get('issues/1/index.html', 'rd17'), undefined);
  s.asked.length = 0; await prepare(cache, s); assert.equal(packs(), 5); assert.equal(s.asked.filter(f => /^(?:shell|issue-1)\./.test(f)).length, 0, 'not downloaded twice'); assert.equal(await get('issues/5/index.html', 'rd20'), undefined);
  s.asked.length = 0; await prepare(cache, s, { owner: 'rd17' }); assert.deepEqual([s.asked, packs()], [['index.json'], 5]);
  assert.equal(await Core.leave(cache, BASE, 'rd20'), true); assert.equal(packs(), 5); assert.equal(await get('issues/1/index.html', 'rd20'), undefined); assert.equal(await get('issues/1/index.html', 'rd17'), 'uno');
  assert.equal(await Core.leave(cache, BASE), true); assert.equal(packs(), 2); assert.equal(await get('issues/1/index.html', 'rd17'), 'uno'); assert.equal(await Core.leave(cache, BASE, 'rd17'), false); assert.equal(packs(), 0);
});
test('each page belongs to one of them', () => {
  for (const [query, owner] of [['?rd20-prototype=1', 'rd20'], ['', ''], ['?rd17-prototype=1', 'rd17'], ['?rd20-prototype=0', '']]) assert.equal(Core.ownerOf(BASE + 'issues/1/' + query), owner, query); assert.equal(Core.ownerOf(''), '');
});
test('the texts of the articles come from this device at once; the rest waits for the network, but not for long', () => {
  for (const file of ['issues/41/assets/1.ReadingView.html', 'content/it/issues/11/pages/004.json', 'assets/data/search/text/11.js']) assert.equal(Core.patience('file', file), null, file);
  assert.equal(Core.patience('font', ''), null);
  for (const file of ['index.html', 'issues/1/index.html', 'assets/js/reader.js', 'content/it/manifest.json', 'assets/data/search/meta.js']) assert.ok(Core.patience('file', file) > 0 && Core.patience('file', file) <= 2500, file);
});
