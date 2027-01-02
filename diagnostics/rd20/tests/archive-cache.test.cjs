'use strict';
// The real RD-13 engine, fed by the neutral archive, on a small in-memory store.
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), os = require('node:os'), path = require('node:path'), vm = require('node:vm');
const root = path.resolve(__dirname, '../../..'), Engine = require(path.join(root, 'assets/js/media-cache/engine.js')), Storage = require(path.join(root, 'assets/js/media-cache/storage.js'));
const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'rd20-cache-'));
test.after(() => fs.rmSync(folder, { recursive: true, force: true }));
const built = import('../../rd17/build-neutral-files.mjs').then(m => { m.build(folder); const file = path.join(folder, 'index.json'), index = { ...JSON.parse(fs.readFileSync(file)), private: true }; fs.writeFileSync(file, JSON.stringify(index)); return index.groups; });
const code = fs.readFileSync(path.join(root, 'diagnostics/rd20/archive-cache.js'), 'utf8'), Precache = require('../precache.js'), Core = require('../precache-core.js');

function memory() {
  const assets = new Map(); let generation = 0;
  const progress = async () => ({ completed: assets.size, bytes: [...assets.values()].reduce((n, r) => n + r.size, 0) });
  return { assets, progress, generation: async () => generation, get: async url => assets.get(url) || null, present: async urls => new Set(urls.filter(u => assets.has(u))),
    commit: async (item, blob) => { assets.set(item.url, { ...item, blob, complete: true }); return true; }, remove: async urls => { urls.forEach(u => assets.delete(u)); return { urls, bytes: 0 }; },
    evict: async () => 0, forget() {}, clear: async () => { assets.clear(); generation++; }, lease: () => ({ acquire: async () => true, renew: async () => true, release: async () => true, heldElsewhere: async () => false }) };
}
async function setup({ prefs = {}, break: broken, timer = setTimeout, channel = MessageChannel } = {}) {
  const groups = await built, known = new Map(groups.flatMap(g => g.files.map(f => [f.url, { ...f, group: g }]))), store = memory(), values = new Map(Object.entries(prefs)), packs = [], memoryPacks = new Map(), flags = new Map(), state = { folder: false };
  const w = { setTimeout, MessageChannel: channel, Response, DOMException, Promise, Map, Set, CinefexMediaCacheEngine: Engine, CinefexMediaCacheStorage: Storage, addEventListener() {}, URL, navigator: {}, document: { currentScript: { src: 'https://x.test/rd20/archive-cache.js' } }, CinefexMediaCacheConfig: { version: '1' }, CinefexRD20PrecacheCore: Core, CinefexRD20VideoStore: { open: async () => { throw Error('none here'); } }, CinefexRD20Videos: require('../video-cache.js'), console: { warn() {} },
    CinefexRD20Precache: { ...Precache, browser: () => ({ supported: false }) }, localStorage: { getItem: k => flags.get(k) ?? null },
    CinefexRD20: { cache: { enabledKey: 'flag' }, files: async () => known, known: () => known, groups: () => groups, folder: () => state.folder,
      async part(file, { fresh } = {}) {
        if (fresh || !memoryPacks.has(file.group.page)) { packs.push(file.group.page); if (broken?.(file.group.page)) throw Object.assign(Error('HTTP 404'), { code: 'HTTP', status: 404 }); memoryPacks.clear(); memoryPacks.set(file.group.page, fs.readFileSync(path.join(folder, file.group.page))); }
        return memoryPacks.get(file.group.page).subarray(file.inside, file.inside + file.size);
      } } };
  w.window = w; vm.runInNewContext(code, w);
  const engine = w.CinefexMediaCacheEngine.createEngine({ store, owner: 'a', folderStatus: () => ({ connected: state.folder }), prefs: { get: k => values.get(k) ?? null, set: (k, v) => values.set(k, v) },
    setLookup: on => on ? flags.set('flag', '1') : flags.delete('flag'), idle: () => {}, estimate: async () => null, setTimeout: timer });
  await engine.start();
  const settle = async () => { for (let i = 0; i < 400; i++) { await new Promise(r => setTimeout(r, 5)); if (!engine.snapshot().active && i > 10) { await engine.settled(); if (!Object.values(engine.snapshot().queued).some(Boolean)) return; } } throw Error('not settled: ' + JSON.stringify(engine.snapshot().queued)); };
  const real = n => { const x = {}; vm.runInNewContext(fs.readFileSync(path.join(root, `issues/${n}/data.js`), 'utf8'), { window: x }); return x.ISSUE.localAssets; };
  return { w, engine, store, packs, values, state, settle, real, groups, known };
}

test('with every option off nothing is downloaded or stored', async () => {
  const s = await setup(), url = s.groups[1].files[0].url;
  s.engine.setIssue(1, s.real(1)); s.engine.setPage([url]); s.w.CinefexRD20Cache.seen(url, s.known.get(url)); await s.settle();
  assert.deepEqual([s.packs.length, s.store.assets.size], [0, 0]);
});
test('prefetch stores the archive files of the issue, one request per page, starting from the page being read', async () => {
  const s = await setup(); s.engine.setPrefetch(true); s.engine.setIssue(1, s.real(1));
  s.engine.setPage(s.groups.find(g => g.id === '1-13').files.map(f => f.url)); await s.settle();
  assert.deepEqual(s.packs, ['page/1-13.bin', 'page/1-14.bin', 'page/1-9.bin', 'page/1-6.bin', 'page/home.bin'].filter(p => s.packs.includes(p)));
  assert.ok(['1-6', '1-9', '1-13', '1-14'].every(id => s.groups.find(g => g.id === id).files.every(f => s.store.assets.has(f.url))));
  assert.ok([...s.store.assets.keys()].every(url => s.known.has(url)), 'nothing from Archive.org');
  assert.equal(s.engine.snapshot().error, null);
});
test('the global download takes everything with one request per pack, and stored copies are then used', async () => {
  const s = await setup(); s.engine.setGlobal(true); await s.settle();
  assert.deepEqual([s.store.assets.size, s.packs.length, new Set(s.packs).size, s.engine.snapshot().globalState], [55, 13, 13, 'completed']);
  assert.equal(await s.engine.total(), 55);
  const [url, file] = [...s.known][20]; assert.equal((await s.w.CinefexRD20Cache.lookup(url, file)).size, file.size);
  assert.equal(await s.w.CinefexRD20Cache.lookup(url, { ...file, crc32: 1 }), null);
});
test('covers only stores the covers', async () => {
  const s = await setup(); s.engine.setCovers(true); await s.settle();
  assert.deepEqual([s.packs, s.store.assets.size], [['page/home.bin'], 12]);
});
test('with one option on, whichever it is, an image just shown is stored', async () => {
  const s = await setup(), group = s.groups.find(g => g.files.length > 1 && !g.id.startsWith('home')); s.engine.setCovers(true); await s.settle();
  for (const f of group.files) s.w.CinefexRD20Cache.seen(f.url, s.known.get(f.url)); await s.settle();
  assert.ok(group.files.every(f => s.store.assets.has(f.url))); assert.equal(s.packs.filter(p => p === group.page).length, 1);
});
test('with the local folder in use the cache rests and is kept', async () => {
  const s = await setup(); s.engine.setCovers(true); await s.settle();
  s.state.folder = true; s.engine.folderChanged(false); s.engine.setPrefetch(true); s.engine.setIssue(1, s.real(1)); await s.settle();
  const [url, file] = [...s.known][0];
  assert.deepEqual([s.packs.length, s.store.assets.size, await s.w.CinefexRD20Cache.lookup(url, file)], [1, 12, null]);
  s.state.folder = false; s.engine.folderChanged(false); await s.settle();
  assert.ok(s.packs.length > 1); assert.ok(await s.w.CinefexRD20Cache.lookup(url, file));
});
test('a missing pack is skipped without stopping the rest', async () => {
  const s = await setup({ break: p => p === 'page/12-19.bin' }); s.engine.setGlobal(true); await s.settle();
  assert.deepEqual([s.store.assets.size, s.engine.snapshot().skipped], [52, 3]);
});
test('a missing pack with many images is one error and does not stop the global download', async () => {
  const s = await setup({ break: p => p === 'page/132-19.bin' }); s.engine.setGlobal(true); await s.settle();
  assert.deepEqual([s.store.assets.size, s.engine.snapshot().skipped, s.engine.snapshot().globalState, s.engine.snapshot().error], [48, 7, 'completed', null]);
});
test('an archive that answers badly still stops the global download after five packs', async () => {
  const s = await setup({ break: () => true }); s.engine.setGlobal(true);
  for (let i = 0; i < 300 && s.engine.snapshot().globalState === 'running'; i++) await new Promise(r => setTimeout(r, 5));
  assert.deepEqual([s.engine.snapshot().globalState, s.engine.snapshot().error?.code], ['paused', 'HTTP']);
});
test('preferences never mix with those of the normal Reader', async () => {
  const s = await setup({ prefs: { 'cinefex-media-cache-global': '1', 'cinefex-media-cache-globalState': 'running' } });
  assert.equal(s.engine.snapshot().global, false); s.engine.setPrefetch(true);
  assert.equal(s.values.get('cinefex-rd20-cache-prefetch'), '1'); assert.equal(s.values.has('cinefex-media-cache-prefetch'), false);
  s.values.set('cinefex-rd20-cache-prefetch', '0'); s.engine.sync('cinefex-rd20-cache-prefetch'); s.engine.sync(null);
  assert.equal(s.engine.snapshot().prefetch, false);
});
test('in a tab not selected, where timers wait a second, the files still follow one another without pauses', async () => {
  const slow = (work, ms) => setTimeout(work, Math.max(1000, ms)), s = await setup({ timer: slow }), since = Date.now();
  s.engine.setGlobal(true); while (s.engine.snapshot().globalState !== 'completed' && Date.now() - since < 5000) await new Promise(r => setTimeout(r, 10));
  assert.deepEqual([s.store.assets.size, s.packs.length, s.engine.snapshot().globalState], [55, 13, 'completed']);
});
test('a browser without MessageChannel goes on with timers', async () => {
  const s = await setup({ channel: undefined }); s.engine.setGlobal(true); await s.settle(); assert.equal(s.store.assets.size, 55);
});
test('paused: only the page being read is stored, and the rest goes on with «Riprendi»', async () => {
  const s = await setup(), page = s.groups.find(g => g.id === '1-13').files.map(f => f.url); s.engine.simple.hold(true);
  s.engine.setCovers(true); s.engine.setPrefetch(true); s.engine.setIssue(1, s.real(1)); s.engine.setPage(page); await new Promise(r => setTimeout(r, 300));
  assert.deepEqual(s.packs, ['page/1-13.bin']); assert.equal(s.values.get('cinefex-rd20-cache-held'), '1');
  s.engine.simple.hold(false); await s.settle(); assert.ok(s.packs.length > 2);
});
test('mobile data: the catalogue waits for Wi-Fi or for the person, the open issue does not', async () => {
  const s = await setup(); s.w.navigator.connection = { type: 'cellular' }; s.engine.setPrefetch(true); s.engine.setGlobal(true); s.engine.setIssue(1, s.real(1)); await new Promise(r => setTimeout(r, 400));
  assert.ok(s.packs.length > 0 && s.packs.length < 13); assert.equal(s.engine.simple.metered(), true);
  s.engine.simple.allow(); await s.settle(); assert.deepEqual([s.packs.length, s.engine.snapshot().globalState], [13, 'completed']);
});
