'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const root = path.resolve(__dirname, '../../..'), read = file => fs.readFileSync(path.join(root, file), 'utf8');
const Storage = require(path.join(root, 'assets/js/media-cache/storage.js')), Engine = require(path.join(root, 'assets/js/media-cache/engine.js'));
const { openDatabase } = require('./helpers/mini-idb.cjs');

const url = name => `https://archive.org/download/x/${name}`;
const bodyOf = name => Buffer.from(name.repeat(20));
const crcOf = body => Engine.crc32(new Blob([body]));
const asset = async (name, issues = []) => { const b = bodyOf(name); return { url: url(name), type: /otf$/.test(name) ? 'font' : 'image', size: b.length, crc32: await crcOf(b), issues }; };
const local = async (...names) => Object.fromEntries(await Promise.all(names.map(async n => { const a = await asset(n); return [a.url, { size: a.size, crc: a.crc32 }]; })));

// One simulated browser: shared database and preferences, any number of tabs, a scripted Archive.org.
async function browser(options = {}) {
  const db = await openDatabase(Storage), saved = new Map(Object.entries(options.prefs || {}).map(([k, v]) => [Engine.PREFIX + k, String(v)]));
  const parts = {
    'manifest-index.json': { schemaVersion: 1, uniqueAssetCount: 8, sharedAssets: 'fonts.json', covers: 'covers.json', extras: [{ ...await asset('extra.jpg'), issues: [5] }], shards: [{ path: 'a.json' }, { path: 'b.json' }] },
    'fonts.json': { schemaVersion: 1, assets: [await asset('f.otf')] },
    'covers.json': { schemaVersion: 1, count: 2, assets: [await asset('c1.jpg'), await asset('c2.jpg')] },
    'a.json': { schemaVersion: 1, assets: [await asset('c1.jpg'), await asset('a1.jpg'), await asset('a2.png')] },
    'b.json': { schemaVersion: 1, assets: [await asset('b1.jpg'), await asset('c2.jpg'), await asset('extra.jpg')] },
  };
  const world = { db, saved, parts, requests: [], loaded: [], active: 0, peak: 0, hold: null, reply: {}, folder: {}, lookup: null, tabs: [] };
  world.names = () => world.requests.map(u => u.split('/').pop());
  world.tab = async (tabOptions = {}) => {
    const store = Storage.create(db, tabOptions);
    const engine = Engine.createEngine({
      store, owner: tabOptions.owner || 'tab-' + world.tabs.length,
      prefs: { get: k => saved.get(k) ?? null, set: (k, v) => { saved.set(k, v); for (const t of world.tabs) if (t !== engine) t.sync(k); } },
      folderStatus: () => tabOptions.folder || world.folder,
      setLookup: v => { world.lookup = v; },
      loadJSON: async f => { world.loaded.push(f); if (!parts[f]) throw Storage.fail('missing', 'CATALOGUE'); return parts[f]; },
      estimate: async () => world.space || null,
      setTimeout: (f, ms) => setTimeout(f, ms > 1000 && ms !== 60000 ? ms / 600 : ms),
      fetch: async (u, { signal, cache }) => {
        const name = u.split('/').pop();
        (world.modes ||= []).push(cache);
        world.requests.push(u); world.active++; world.peak = Math.max(world.peak, world.active);
        try {
          if (world.hold?.(name)) await new Promise((_, no) => signal.addEventListener('abort', () => no(Object.assign(Error('x'), { name: 'AbortError' }))));
          const custom = world.reply[name]?.();
          if (custom instanceof Error) throw custom;
          return custom || new Response(bodyOf(name), { headers: { 'content-type': /png$/.test(name) ? 'image/png' : /otf$/.test(name) ? 'text/html' : 'image/jpeg' } });
        } finally { world.active--; }
      },
    });
    world.tabs.push(engine);
    await engine.start({ resumed: !!tabOptions.resumed });
    return engine;
  };
  world.stored = async () => { const s = Storage.create(db), all = ['f.otf', 'c1.jpg', 'c2.jpg', 'a1.jpg', 'a2.png', 'b1.jpg', 'extra.jpg', 'p1.jpg', 'p2.jpg', 'q1.jpg'].map(url); return [...await s.present(all)].map(u => u.split('/').pop()).sort(); };
  return world;
}
async function until(check, message) { for (let i = 0; i < 400; i++) { if (await check()) return; await new Promise(r => setTimeout(r, 5)); } assert.fail(message || 'condition not reached: ' + check); }

test('with every option off nothing is requested, stored or looked up', async () => {
  const w = await browser(), e = await w.tab();
  e.setIssue(5, await local('p1.jpg')); e.setPage([url('p1.jpg')]);
  await new Promise(r => setTimeout(r, 40));
  assert.deepEqual([w.requests, w.loaded, w.lookup], [[], [], false]);
});

test('prefetch stores the visited issue, its ReadingView extras and fonts, page images first, one at a time', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab();
  e.setIssue(5, await local('p1.jpg', 'p2.jpg', 'q1.jpg', 'f.otf')); e.setPage([url('q1.jpg'), 'https://elsewhere.test/x.jpg']);
  await until(async () => (await w.stored()).length === 5);
  assert.equal(w.names()[0], 'q1.jpg');
  assert.deepEqual(await w.stored(), ['extra.jpg', 'f.otf', 'p1.jpg', 'p2.jpg', 'q1.jpg']);
  assert.equal(w.peak, 1);
  assert.equal(w.requests.length, 5);
  assert.equal(w.lookup, true);
  assert.equal(e.snapshot().speed.remote.files, 5);
  assert.deepEqual({ ...e.snapshot().page }, { total: 2, tracked: 1, verified: 1, queued: 0, active: false });
  assert.ok(!w.loaded.includes('a.json'), 'a visited issue needs no catalogue part');
});

test('global download crosses every catalogue part and completes only at the end, covers included', async () => {
  const w = await browser(), e = await w.tab();
  const states = []; e.subscribe(() => { const s = e.snapshot(); states.push([s.globalState, s.completed]); });
  e.setGlobal(true);
  await until(() => e.snapshot().globalState === 'completed'); await e.settled();
  assert.deepEqual(await w.stored(), ['a1.jpg', 'a2.png', 'b1.jpg', 'c1.jpg', 'c2.jpg', 'extra.jpg', 'f.otf']);
  assert.ok(states.filter(s => s[0] === 'completed').every(s => s[1] === 7));
  assert.equal(w.lookup, true, 'a completed catalogue keeps being served');
  e.setCovers(true);
  await until(() => e.snapshot().coversDone === 2); await e.settled();
  assert.equal(w.requests.length, 7, 'covers already stored are not downloaded again');
  assert.equal(new Set(w.requests).size, w.requests.length);
});

test('a new page preempts the global transfer, which resumes later without a partial record', async () => {
  const w = await browser(), e = await w.tab();
  w.hold = n => n === 'a1.jpg' && w.names().filter(x => x === n).length === 1;
  e.setGlobal(true);
  await until(() => w.names().includes('a1.jpg'));
  e.setIssue(9, await local('p1.jpg')); e.setPage([url('p1.jpg')]);
  await until(() => e.snapshot().globalState === 'completed');
  const names = w.names(), first = names.indexOf('a1.jpg');
  assert.deepEqual(names.slice(first, first + 3), ['a1.jpg', 'p1.jpg', 'a1.jpg']);
  assert.equal(w.peak, 1);
  assert.equal(e.snapshot().metrics.global.aborted, 1);
});

test('a transfer already running for a lower lane is shared with the page, not repeated', async () => {
  const w = await browser(), e = await w.tab();
  let release; const gate = new Promise(r => { release = r; });
  const body = bodyOf('a1.jpg');
  w.reply['a1.jpg'] = () => ({ ok: true, type: 'cors', status: 200, headers: new Headers({ 'content-type': 'image/jpeg' }), body: { getReader: () => { let sent = false; return { cancel() {}, read: async () => { await gate; if (sent) return { done: true }; sent = true; return { done: false, value: new Uint8Array(body) }; } }; } } });
  e.setGlobal(true);
  await until(() => w.names().includes('a1.jpg'));
  e.setIssue(9, await local('a1.jpg')); e.setPage([url('a1.jpg')]);
  await until(() => e.snapshot().metrics.reader.shared === 1);
  release();
  await until(() => e.snapshot().globalState === 'completed');
  assert.equal(w.names().filter(n => n === 'a1.jpg').length, 1);
});

test('changing issue drops the old prefetch', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab();
  w.hold = n => n === 'p1.jpg';
  e.setIssue(1, await local('p1.jpg', 'p2.jpg'));
  await until(() => w.names().includes('p1.jpg'));
  e.setIssue(2, await local('q1.jpg'));
  await until(async () => (await w.stored()).includes('q1.jpg')); await e.settled();
  assert.deepEqual(await w.stored(), ['q1.jpg']);
});

test('pause, stop and restart: paused alone means the plain Archive.org path, resume continues from the checkpoint', async () => {
  const w = await browser(), e = await w.tab();
  w.hold = n => n === 'b1.jpg';
  e.setGlobal(true);
  await until(() => w.names().includes('b1.jpg'));
  e.setGlobal(false); await e.settled();
  assert.equal(e.snapshot().globalState, 'stopped'); assert.equal(w.lookup, false);
  w.hold = null; e.setGlobal(true);
  await until(() => e.snapshot().globalState === 'completed');
  assert.equal(w.names().filter(n => n === 'a1.jpg').length, 1, 'stored files are not downloaded again');
  const w2 = await browser(), e2 = await w2.tab();
  e2.setGlobal(true); e2.pause(); await e2.settled();
  assert.equal(e2.snapshot().globalState, 'paused'); assert.equal(w2.lookup, false);
  e2.resume(); await until(() => e2.snapshot().globalState === 'completed');
});

test('reopening waits for an explicit resume; navigation in the same tab does not', async () => {
  const prefs = { global: 1, globalState: 'running' };
  const closed = await browser({ prefs }), a = await closed.tab();
  await new Promise(r => setTimeout(r, 30));
  assert.equal(a.snapshot().globalState, 'paused'); assert.equal(closed.requests.length, 0);
  const moved = await browser({ prefs }), b = await moved.tab({ resumed: true });
  await until(() => b.snapshot().globalState === 'completed');
});

test('a local folder stops everything before commit and removal restores only on-demand work', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab();
  w.hold = n => n === 'p2.jpg';
  e.setIssue(3, await local('p1.jpg', 'p2.jpg')); e.setGlobal(true);
  await until(() => w.names().includes('p2.jpg'));
  e.folderChanged(true); await e.settled();
  assert.deepEqual([w.lookup, e.snapshot().globalState, await w.stored()], [false, 'paused', ['p1.jpg']]);
  w.folder = { connected: true }; e.folderChanged(false);
  const before = w.requests.length;
  e.setPage([url('p2.jpg')]); e.resume(); await new Promise(r => setTimeout(r, 30));
  assert.equal(w.requests.length, before);
  w.folder = {}; w.hold = null; e.folderChanged(false);
  await until(async () => (await w.stored()).includes('p2.jpg')); await e.settled();
  assert.equal(e.snapshot().globalState, 'paused');
  w.folder = { needsPermission: true }; e.folderChanged(false);
  assert.equal(w.lookup, false);
});

test('a folder chosen in one tab also stops the others', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), a = await w.tab(), b = await w.tab({ folder: { connected: true } });
  b.folderChanged(false);
  a.setIssue(3, await local('p1.jpg')); await new Promise(r => setTimeout(r, 30));
  assert.equal(w.requests.length, 0);
});

test('damaged, mistyped and missing files are never stored; the global download skips them and goes on', async () => {
  for (const [name, reply, code] of [
    ['a1.jpg', () => new Response(bodyOf('a1.jpX'), { headers: { 'content-type': 'image/jpeg' } }), 'CRC'],
    ['a1.jpg', () => new Response('short', { headers: { 'content-type': 'image/jpeg' } }), 'SIZE'],
    ['a1.jpg', () => new Response(Buffer.alloc(5000), { headers: { 'content-type': 'image/jpeg' } }), 'SIZE'],
    ['a1.jpg', () => new Response(bodyOf('a1.jpg'), { headers: { 'content-type': 'text/html' } }), 'MIME'],
    ['a1.jpg', () => new Response('', { status: 404 }), 'HTTP'],
  ]) {
    const w = await browser(), e = await w.tab();
    w.reply[name] = reply; e.setGlobal(true);
    await until(() => e.snapshot().globalState === 'completed', code); await e.settled();
    assert.deepEqual([(await w.stored()).length, (await w.stored()).includes(name), e.snapshot().skipped, e.snapshot().error], [6, false, 1, null]);
    // Reading goes on being saved, and turning the option on again tries the file once more.
    e.setIssue(4, await local('p1.jpg')); e.setPage([url('p1.jpg')]);
    await until(async () => (await w.stored()).includes('p1.jpg'));
    delete w.reply[name]; e.setGlobal(false); e.setGlobal(true);
    await until(async () => (await w.stored()).includes(name)); await e.settled();
    assert.equal(e.snapshot().skipped, 0);
  }
});

test('many damaged answers in a row stop the global download instead of skipping the catalogue', async () => {
  const w = await browser(), e = await w.tab();
  for (const n of ['f.otf', 'c1.jpg', 'c2.jpg', 'a1.jpg', 'a2.png', 'b1.jpg', 'extra.jpg']) w.reply[n] = () => new Response('', { status: 403 });
  e.setGlobal(true); await until(() => e.snapshot().globalState === 'paused'); await e.settled();
  assert.equal(e.snapshot().error.code, 'HTTP'); assert.equal(new Set(w.names()).size, 5);
  w.reply = {}; e.resume(); await until(() => e.snapshot().globalState === 'completed'); await e.settled();
  assert.deepEqual([(await w.stored()).length, e.snapshot().error], [7, null]);
});

test('network errors and 5xx retry by themselves without pausing or blocking other files', async () => {
  const w = await browser(), e = await w.tab();
  let left = 2;
  w.reply['a1.jpg'] = () => left-- > 0 ? (left ? Error('offline') : new Response('', { status: 503 })) : null;
  e.setGlobal(true);
  await until(() => e.snapshot().globalState === 'completed');
  assert.equal((await w.stored()).length, 7);
  assert.ok(w.names().lastIndexOf('a1.jpg') > w.names().indexOf('a2.png'));
});

test('an aborted write leaves neither the file nor its accounting', async () => {
  const db = await openDatabase(Storage), s = Storage.create(db), item = await asset('p1.jpg'), blob = new Blob([bodyOf('p1.jpg')]);
  await assert.rejects(s.commit(item, blob, 0, () => false), { code: 'STALE' });
  await assert.rejects(s.commit(item, blob, 7), { code: 'STALE' });
  assert.deepEqual([await s.get(item.url), await s.progress()], [null, { completed: 0, bytes: 0 }]);
  await s.commit(item, blob, 0); await s.commit(item, blob, 0);
  assert.deepEqual(await s.progress(), { completed: 1, bytes: item.size });
});

test('eviction order: never opened, then least recently opened, then covers; accounting stays exact', async () => {
  let now = 0; const db = await openDatabase(Storage), s = Storage.create(db, { clock: () => now });
  const names = { 'a1.jpg': 1, 'a2.jpg': 2, 'p1.jpg': 3, 'p2.jpg': 4, 'c1.jpg': 5 };
  for (const [n, issue] of Object.entries(names)) { now += 1000; await s.commit({ ...await asset(n), issues: [issue] }, new Blob([bodyOf(n)]), 0); }
  const use = { 1: 900, 2: 100 };
  const rank = ({ url: u, issues }) => u === url('c1.jpg') ? [2, 0] : use[issues[0]] ? [1, use[issues[0]]] : [0, 0];
  const left = async () => [...await s.present(Object.keys(names).map(url))].map(u => u.split('/').pop()).sort();
  assert.equal(await s.evict(1, new Set([url('p1.jpg')]), rank), 120);
  assert.deepEqual(await left(), ['a1.jpg', 'a2.jpg', 'c1.jpg', 'p1.jpg'], 'never opened first, protected kept');
  use[2] = 1000; // Opened again after the scan.
  await s.evict(1, new Set([url('p1.jpg')]), rank);
  assert.deepEqual(await left(), ['a2.jpg', 'c1.jpg', 'p1.jpg']);
  await s.evict(1, new Set([url('p1.jpg')]), rank);
  assert.deepEqual(await left(), ['c1.jpg', 'p1.jpg']);
  assert.deepEqual(await s.progress(), { completed: 2, bytes: 240 });
  assert.equal(await s.evict(1000, new Set(Object.keys(names).map(url)), rank), 0);
});

// Fills the cache up to the limit with one large file of an issue never opened.
const fill = (w, free, issues = [99]) => Storage.create(w.db, { clock: () => 1 }).commit({ url: url('old.jpg'), type: 'image', size: 1e9, crc32: 1, issues }, { size: 1e9 - free }, 0);
const hasOld = async w => (await Storage.create(w.db).present([url('old.jpg')])).size === 1;

for (const option of ['global', 'prefetch']) test(`at the limit, reading saves the page, then the whole issue, by replacing old files (${option} only)`, async () => {
  const w = await browser({ prefs: { budget: 1, [option]: 1, ...(option === 'global' ? { globalState: 'paused', limit: 'budget' } : {}) } }), e = await w.tab();
  await fill(w, 0);
  e.setIssue(4, await local('p1.jpg', 'p2.jpg', 'q1.jpg')); e.setPage([url('q1.jpg'), url('p2.jpg')]);
  await until(async () => (await w.stored()).length === 3); await e.settled();
  assert.deepEqual(w.names(), ['q1.jpg', 'p2.jpg', 'p1.jpg']);
  assert.equal(await hasOld(w), false);
  assert.equal(w.lookup, true); assert.equal(e.snapshot().error, null);
});

test('the global download includes the covers when their own option is off, and a finished older session checks again', async () => {
  const w = await browser(), e = await w.tab();
  e.setGlobal(true); await until(() => e.snapshot().globalState === 'completed'); await e.settled();
  assert.deepEqual((await w.stored()).filter(n => /^c/.test(n)), ['c1.jpg', 'c2.jpg']);
  const old = await browser({ prefs: { global: 1, globalState: 'completed', cursor: 3 } }), o = await old.tab();
  assert.equal(o.snapshot().globalState, 'paused');
  o.resume(); await until(() => o.snapshot().globalState === 'completed');
  assert.equal(old.names().length, 7);
});

test('covers on every page are in the preload list and in the global download', async () => {
  const vm = require('node:vm'), os = require('node:os'), path = require('node:path'), fs = require('node:fs');
  const { buildShardedManifest, coverImages } = await import('../build-sharded-manifests.mjs');
  const root = path.join(__dirname, '../../..'), out = fs.mkdtempSync(path.join(os.tmpdir(), 'rd13-'));
  try {
    buildShardedManifest({ root, outputDir: path.relative(root, out) });
    const json = f => JSON.parse(fs.readFileSync(path.join(out, f), 'utf8')), index = json('manifest-index.json');
    const listed = json(index.covers).assets.map(a => a.url), covers = new Set(listed);
    assert.deepEqual(listed, coverImages(root)); assert.equal(covers.size, listed.length);
    const global = new Set(index.shards.flatMap(s => json(s.path).assets.map(a => a.url)));
    assert.ok(listed.every(u => global.has(u)));
    // Side panel of every issue: cover and stories.
    for (let n = 1; n <= 172; n++) {
      const window = {}; vm.runInNewContext(read(`issues/${n}/data.js`), { window });
      for (const u of [window.ISSUE.cover, ...window.ISSUE.stories.map(s => s.image)]) assert.ok(!u || covers.has(u), `issue ${n}: ${u}`);
    }
    // Home, Search and Browse.
    const window = {}; for (const f of ['catalog', 'titles-data', 'browse-media', 'index-extra']) vm.runInNewContext(read(`assets/data/${f}.js`), { window });
    for (const u of [...window.CATALOG.map(x => x.cover), ...window.TITLES.map(x => x.image)]) assert.ok(!u || covers.has(u), u);
    assert.ok(listed.every(u => window.BROWSE_SOURCES[u]), 'every cover can be looked up from Browse');
  } finally { fs.rmSync(out, { recursive: true, force: true }); }
});

const metaOf = async name => { const a = await asset(name); return { size: a.size, crc: a.crc32 }; };
test('an image shown on any page is stored at once with every option; never while off or paused', async () => {
  for (const [prefs, name, expected] of [
    [{ prefetch: 1 }, 'c1.jpg', true], [{ prefetch: 1 }, 'p1.jpg', true],
    [{ global: 1, globalState: 'paused', limit: 'browser' }, 'p1.jpg', true],
    [{ covers: 1 }, 'c2.jpg', true], [{ covers: 1 }, 'p1.jpg', false],
    [{}, 'c1.jpg', false], [{ global: 1, globalState: 'paused' }, 'c1.jpg', false],
  ]) {
    const w = await browser({ prefs }), e = await w.tab();
    await e.seen(url(name), await metaOf(name)); await new Promise(r => setTimeout(r, 30)); await e.settled();
    assert.equal((await w.stored()).includes(name), expected, JSON.stringify([prefs, name]));
  }
  const w = await browser(), e = await w.tab();
  w.hold = n => n === 'f.otf'; e.setGlobal(true); await until(() => w.names().includes('f.otf'));
  await e.seen(url('p1.jpg'), await metaOf('p1.jpg'));
  await until(async () => (await w.stored()).includes('p1.jpg'));
  assert.equal(w.names()[1], 'p1.jpg', 'ahead of the catalogue');
  w.hold = null; e.setGlobal(false); await e.settled();
});

test('shown images are counted under covers or the issue, never in a category of their own', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab();
  w.hold = n => n === 'q1.jpg';
  e.setIssue(4, await local('p1.jpg', 'q1.jpg')); e.setPage([]);
  await e.seen(url('c1.jpg'), await metaOf('c1.jpg')); await e.seen(url('p1.jpg'), await metaOf('p1.jpg'));
  await until(async () => (await w.stored()).length === 2);
  const { metrics } = e.snapshot();
  assert.deepEqual(Object.keys(metrics), ['reader', 'prefetch', 'covers', 'global']);
  assert.deepEqual([metrics.covers.completed, metrics.prefetch.completed, metrics.reader.completed], [1, 1, 0]);
  w.hold = null; e.setPrefetch(false); await e.settled();
});

test('outside the open issue a shown image never deletes other files', async () => {
  const w = await browser({ prefs: { budget: 1, prefetch: 1 } }), e = await w.tab();
  await fill(w, 0);
  await e.seen(url('c1.jpg'), await metaOf('c1.jpg')); await e.settled();
  assert.deepEqual([await hasOld(w), w.requests, e.snapshot().error, e.snapshot().queued.seen], [true, [], null, 0]);
});

test('a damaged browser copy is replaced once from Archive.org before the file is given up', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab();
  let first = true;
  w.reply['p1.jpg'] = () => { if (!first) return null; first = false; return new Response('x', { headers: { 'content-type': 'image/jpeg' } }); };
  e.setIssue(4, await local('p1.jpg')); e.setPage([url('p1.jpg')]);
  await until(async () => (await w.stored()).includes('p1.jpg'));
  assert.deepEqual(w.modes, ['force-cache', 'reload']); assert.equal(e.snapshot().error, null);
});

test('images keep loading by themselves; the cache only prepares and reports them while it is on', () => {
  const vm = require('node:vm'), source = read('assets/js/media-cache/loader.js');
  const run = flag => {
    const reports = [], shown = [];
    class Img { constructor() { this.dataset = {}; this.attrs = {}; this.crossOrigin = null; this.on = {}; } hasAttribute(n) { return n === 'src' ? !!this.src : n in this.attrs; } removeAttribute(n) { if (n === 'crossorigin') this.crossOrigin = null; } addEventListener(n, f) { (this.on[n] ||= []).push(f); } fire(n) { const e = { stopped: false, stopImmediatePropagation() { this.stopped = true; } }; for (const f of this.on[n] || []) f(e); return e; } }
    const window = { name: '', CinefexRD13Context: { prototype: false, enabledKey: 'k' }, BROWSE_SOURCES: { 'https://a/x.jpg': { size: 1, crc: 2 } }, CinefexMediaCache: { seen: (...a) => reports.push(a) },
      CinefexSources: { image(im, u) { shown.push(u); im.dataset.readerSrc = u; im.src = u; } } };
    vm.runInNewContext(source, { window, parent: window, URL, location: { pathname: '/' }, localStorage: { getItem: () => flag, removeItem() {} }, document: { currentScript: { src: 'https://s/assets/js/media-cache/loader.js' }, createElement: () => ({}), head: { append() {} } }, WeakSet });
    const im = new Img(); window.CinefexSources.image(im, 'https://a/x.jpg');
    return { im, reports, shown };
  };
  const off = run(null); off.im.fire('load');
  assert.deepEqual([off.im.crossOrigin, off.shown, off.reports.length], [null, ['https://a/x.jpg'], 0]);
  const on = run('1');
  assert.deepEqual([on.im.crossOrigin, on.im.src], ['anonymous', 'https://a/x.jpg'], 'shown directly from Archive.org, not after the cache');
  on.im.fire('load'); assert.equal(JSON.stringify(on.reports), '[["https://a/x.jpg",{"size":1,"crc":2}]]');
  const event = on.im.fire('error'); assert.deepEqual([on.im.crossOrigin, event.stopped], [null, true]);
  assert.equal(on.im.fire('error').stopped, false, 'a second failure reaches the page');
});

test('with only the global download on, a pause restores the default path; Prefetch keeps working on its own', async () => {
  const w = await browser(), e = await w.tab();
  w.hold = n => n === 'a2.png';
  e.setGlobal(true); await until(() => w.names().includes('a1.jpg') && w.names().includes('a2.png'));
  e.pause(); w.hold = null;
  assert.equal(w.lookup, false);
  const before = w.requests.length;
  e.setIssue(4, await local('p1.jpg', 'p2.jpg')); e.setPage([url('p1.jpg')]);
  await new Promise(r => setTimeout(r, 40));
  assert.deepEqual([w.requests.length, w.lookup, e.snapshot().globalState], [before, false, 'paused']);
  e.setPrefetch(true); await until(async () => (await w.stored()).includes('p2.jpg'));
  assert.deepEqual([w.lookup, e.snapshot().globalState], [true, 'paused']);
  e.setPrefetch(false); assert.equal(w.lookup, false);
  e.setPrefetch(true); e.setPrefetch(false); e.resume(); assert.equal(w.lookup, true);
  await until(() => e.snapshot().globalState === 'completed'); assert.equal(w.lookup, true);
});

test('pausing while the page is being saved by the global option stops that transfer too', async () => {
  const w = await browser(), e = await w.tab();
  w.hold = n => n === 'p1.jpg'; e.setGlobal(true);
  e.setIssue(4, await local('p1.jpg')); e.setPage([url('p1.jpg')]);
  await until(() => w.names().includes('p1.jpg'));
  e.pause(); await e.settled();
  assert.deepEqual([(await w.stored()).includes('p1.jpg'), e.snapshot().active, w.lookup], [false, null, false]);
});

test('at the limit bulk downloads stop before downloading anything and never delete', async () => {
  const w = await browser({ prefs: { budget: 1 } }), e = await w.tab();
  await fill(w, 0); e.setGlobal(true); e.setCovers(true);
  await until(() => e.snapshot().limit === 'budget' && e.snapshot().coversLimited); await e.settled();
  assert.deepEqual([e.snapshot().globalState, e.snapshot().error, w.requests, await hasOld(w)], ['paused', null, [], true]);
  e.resume(); await e.settled(); await until(() => e.snapshot().globalState === 'paused');
  assert.deepEqual([w.requests, e.snapshot().limit, await hasOld(w)], [[], 'budget', true]);
  e.setBudget(2); assert.equal(e.snapshot().globalState, 'paused', 'a higher limit does not resume by itself');
  await until(() => e.snapshot().coversDone === 2);
  e.resume(); await until(() => e.snapshot().globalState === 'completed');
});

test('a page reaching the limit while the global download runs is saved completely', async () => {
  const w = await browser({ prefs: { budget: 1 } }), e = await w.tab();
  await fill(w, 150);
  w.hold = n => n === 'f.otf'; e.setGlobal(true);
  await until(() => w.names().includes('f.otf'));
  e.setIssue(4, await local('p1.jpg', 'p2.jpg', 'q1.jpg')); e.setPage([url('p1.jpg'), url('p2.jpg')]);
  await until(async () => (await w.stored()).length === 3); await e.settled();
  assert.deepEqual([e.snapshot().globalState, e.snapshot().limit, w.lookup], ['paused', 'budget', true]);
});

test('when the browser runs out of space first, reading frees it without over-deleting; bulk only pauses', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab(), s = Storage.create(w.db);
  for (let i = 0; i < 6; i++) await s.commit({ url: url(`big${i}.jpg`), type: 'image', size: 1, crc32: i, issues: [90 + i] }, { size: 20e6 }, 0);
  w.space = { quota: 121e6, usage: 120e6 }; // `usage` never moves: the slowest possible browser.
  e.setIssue(4, await local('p1.jpg', 'p2.jpg', 'q1.jpg')); e.setPage([url('p1.jpg')]);
  await until(async () => (await w.stored()).length === 3); await e.settled();
  assert.equal((await s.present([0, 1, 2, 3, 4, 5].map(i => url(`big${i}.jpg`)))).size, 5);
  assert.equal(e.snapshot().error, null);
  const n = w.requests.length; e.setGlobal(true);
  await until(() => e.snapshot().limit === 'browser'); await e.settled();
  assert.deepEqual([e.snapshot().globalState, e.snapshot().error, w.requests.length], ['paused', null, n]);
});

test('with nothing left to free, the quota problem is reported and the open issue is kept', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab();
  e.setIssue(4, await local('p1.jpg', 'p2.jpg')); e.setPage([url('p1.jpg')]);
  await until(async () => (await w.stored()).length === 2); await e.settled();
  w.space = { quota: 1000, usage: 1000 };
  e.setIssue(4, await local('p1.jpg', 'p2.jpg', 'q1.jpg'));
  await until(() => e.snapshot().error?.code === 'QUOTA'); await e.settled();
  assert.deepEqual(await w.stored(), ['p1.jpg', 'p2.jpg']);
});

test('after the page being read come the following ones, then the previous ones, and the order follows the reader', async () => {
  const page = n => `Cinefex-9-p${n}-img01.jpg`;
  const w = await browser({ prefs: { prefetch: 1 } }), e = await w.tab();
  const assets = await local(page(2), page(30), page(11), page(9), page(12), 'AD01.jpg', 'f.otf', page(10));
  e.setIssue(9, assets); e.setPage([url(page(10))]);
  await until(() => w.names().length === 8);
  assert.deepEqual(w.names(), [page(10), 'f.otf', page(11), page(12), page(30), page(9), page(2), 'AD01.jpg']);
});

test('the global download goes on with the issues after the one being read, then starts again from issue 1', async () => {
  const world = async (prefs = {}) => {
    const w = await browser({ prefs });
    const part = async (...list) => ({ schemaVersion: 1, assets: await Promise.all(list.map(([n, p]) => asset(`Cinefex-${n}-p${p}.jpg`, [n]))) });
    w.parts['s1.json'] = await part([2, 5], [1, 9], [1, 3], [2, 1]);
    w.parts['s2.json'] = await part([5, 2], [3, 4], [4, 8], [4, 1], [5, 1], [6, 1]);
    w.parts['s3.json'] = await part([8, 1], [7, 2]);
    w.parts['manifest-index.json'].shards = [['s1', 1, 2], ['s2', 3, 6], ['s3', 7, 8]].map(([n, issueStart, issueEnd]) => ({ path: n + '.json', issueStart, issueEnd }));
    w.order = () => w.names().filter(n => /^Cinefex/.test(n)).map(n => /-(\d+)-p(\d+)/.exec(n).slice(1).join('.'));
    return w;
  };
  const w = await world(), e = await w.tab();
  e.setIssue(5, await local('Cinefex-5-p1.jpg', 'Cinefex-5-p2.jpg')); e.setPage([url('Cinefex-5-p2.jpg')]);
  e.setGlobal(true); await until(() => e.snapshot().globalState === 'completed'); await e.settled();
  assert.deepEqual(w.order(), ['5.2', '5.1', '6.1', '7.2', '8.1', '1.3', '1.9', '2.1', '2.5', '3.4', '4.1', '4.8']);
  // Without an open issue it starts from the last one opened; opening another moves the rest of the download there,
  // after the single file that was interrupted.
  const v = await world({ from: 7 }), f = await v.tab();
  v.hold = n => n === 'Cinefex-8-p1.jpg';
  f.setGlobal(true); await until(() => v.order().includes('8.1'));
  f.setIssue(4, await local('Cinefex-4-p1.jpg', 'Cinefex-4-p8.jpg')); v.hold = null; f.setPage([url('Cinefex-4-p1.jpg')]);
  await until(() => f.snapshot().globalState === 'completed'); await f.settled();
  assert.deepEqual(v.order(), ['7.2', '8.1', '4.1', '4.8', '8.1', '5.1', '5.2', '6.1', '1.3', '1.9', '2.1', '2.5', '3.4']);
  // Pause and resume keep the order and never repeat a stored file.
  const u = await world({ from: 6 }), g = await u.tab();
  g.setGlobal(true); await until(() => u.order().includes('1.3')); g.pause(); await g.settled(); g.resume();
  await until(() => g.snapshot().globalState === 'completed'); await g.settled();
  assert.deepEqual(u.order(), ['6.1', '7.2', '8.1', '1.3', '1.9', '2.1', '2.5', '3.4', '4.1', '4.8', '5.1', '5.2']);
});

test('lowering the limit removes old files outside the Reader too, and is completed after an interruption', async () => {
  const w = await browser({ prefs: { budget: 2 } }), e = await w.tab();
  await fill(w, 0); await Storage.create(w.db).commit({ ...await asset('p1.jpg'), issues: [4] }, new Blob([bodyOf('p1.jpg')]), 0);
  w.saved.set(Engine.PREFIX + 'issueUse', '{"4":5}');
  w.saved.set(Engine.PREFIX + 'budget', '1'); // Closed right after the change.
  e.suspend(); w.tabs.length = 0;
  const next = await w.tab({ owner: 'next' });
  await new Promise(r => setTimeout(r, 40));
  assert.equal(await hasOld(w), true, 'nothing is freed while every option is off');
  next.setIssue(4, {}); next.setPage([url('p1.jpg')]); await new Promise(r => setTimeout(r, 20));
  assert.deepEqual([await hasOld(w), w.lookup, w.requests.length], [true, false, 0]);
  next.setIssue(0); next.setPrefetch(true);
  await until(async () => !await hasOld(w)); await next.settled();
  assert.deepEqual(await w.stored(), ['p1.jpg']); assert.equal(w.requests.length, 0);
});

test('an issue open in another tab is not the one replaced', async () => {
  const w = await browser({ prefs: { budget: 1, prefetch: 1 } }), a = await w.tab(), b = await w.tab();
  b.setIssue(5, await local('p1.jpg')); await until(async () => (await w.stored()).includes('p1.jpg')); await b.settled();
  await fill(w, 120);
  a.setIssue(6, await local('q1.jpg')); await until(async () => (await w.stored()).includes('q1.jpg')); await a.settled();
  assert.ok((await w.stored()).includes('p1.jpg')); assert.equal(await hasOld(w), false);
});

test('a corrupt stored file is detected on its page and replaced', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), s = Storage.create(w.db), item = await asset('p1.jpg');
  await s.commit(item, new Blob([Buffer.alloc(item.size)]), 0);
  const e = await w.tab(); e.setIssue(1, await local('p1.jpg')); e.setPage([url('p1.jpg')]);
  await until(() => w.names().includes('p1.jpg')); await e.settled();
  await until(async () => await Engine.crc32((await s.get(item.url)).blob) === item.crc32);
  assert.equal((await s.progress()).completed, 1);
});

test('two tabs never transfer at the same time and only one downloads each file', async () => {
  const w = await browser(), a = await w.tab(), b = await w.tab();
  a.setGlobal(true); b.setCovers(true);
  await until(async () => (await w.stored()).length === 7);
  assert.equal(w.peak, 1); assert.equal(w.requests.length, 7);
});

test('after «Clear cache» every option that is on starts again at once, from an empty cache', async () => {
  const run = async (prefs, prepare) => {
    const w = await browser({ prefs }), e = await w.tab();
    e.setIssue(1, await local('p1.jpg')); e.setPage([url('p1.jpg')]);
    await prepare?.(e, w); await e.settled();
    let empty = null; const stop = e.subscribe(() => { if (empty === null && w.saved.get(Engine.PREFIX + 'cleared')) empty = e.snapshot().completed; });
    w.requests.length = 0;
    await e.clear(); await new Promise(r => setTimeout(r, 60)); await e.settled(); stop();
    const s = e.snapshot(); assert.equal(s.completed, (await w.stored()).length);
    return [(await w.stored()).join(), s.globalState];
  };
  const done = e => (e.setGlobal(true), until(() => e.snapshot().globalState === 'completed'));
  assert.deepEqual(await run({ covers: 1 }), ['c1.jpg,c2.jpg', 'not_started']);
  assert.deepEqual(await run({ prefetch: 1 }), ['p1.jpg', 'not_started']);
  assert.deepEqual(await run({}, done), ['a1.jpg,a2.png,b1.jpg,c1.jpg,c2.jpg,extra.jpg,f.otf,p1.jpg', 'completed']);
  assert.deepEqual(await run({}), ['', 'not_started'], 'everything off: nothing is downloaded');
  assert.deepEqual(await run({ global: 1, globalState: 'paused' }), ['', 'paused'], 'a pause by the user is kept');
  const [stored, state] = await run({ global: 1, globalState: 'paused', limit: 'budget' });
  assert.deepEqual([stored.split(',').length, state], [8, 'completed'], 'stopped for space: there is room again');
});

test('a sound file is never written twice; a changed one is replaced with exact accounting', async () => {
  let now = 1; const s = Storage.create(await openDatabase(Storage), { clock: () => now }), item = await asset('p1.jpg'), blob = new Blob([bodyOf('p1.jpg')]);
  await s.commit(item, blob, 0); now = 99; await s.commit(item, blob, 0);
  assert.equal((await s.get(item.url)).verifiedAt, 1); assert.deepEqual(await s.progress(), { completed: 1, bytes: 120 });
  await s.commit({ ...item, crc32: 7 }, blob, 0);
  assert.equal((await s.get(item.url)).crc32, 7); assert.deepEqual(await s.progress(), { completed: 1, bytes: 120 });
});

test('«Clear cache» stops the other tabs, nothing old is written, then every tab goes on', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), a = await w.tab(), b = await w.tab();
  w.hold = n => n === 'p2.jpg';
  b.setIssue(5, await local('p1.jpg', 'p2.jpg')); b.setPage([url('p1.jpg'), url('p2.jpg')]);
  await until(() => w.names().includes('p2.jpg'));
  const started = Date.now(); await a.clear();
  assert.ok(Date.now() - started < 2000, 'does not wait for the other tab to finish'); assert.equal(a.snapshot().error, null);
  w.hold = null;
  await until(async () => (await w.stored()).includes('p2.jpg')); await b.settled(); await a.settled();
  await a.refresh(); assert.equal(a.snapshot().completed, (await w.stored()).length);
  assert.equal(w.peak, 1);
});

test('closing the site while clearing leaves the global option ready to resume', async () => {
  const w = await browser({ prefs: { global: 1, globalState: 'running' } }), e = await w.tab({ resumed: true });
  const clearing = e.clear(); e.suspend(); await clearing; w.tabs.length = 0;
  const next = await w.tab({ owner: 'next' });
  assert.equal(next.snapshot().globalState, 'paused');
  next.resume(); await until(() => next.snapshot().globalState === 'completed');
});

test('a file that keeps failing never holds up the others, in any lane', async () => {
  const w = await browser({ prefs: { prefetch: 1, covers: 1 } }), e = await w.tab();
  w.reply['p1.jpg'] = () => new Response('', { status: 503 });
  e.setIssue(4, await local('p1.jpg', 'p2.jpg', 'q1.jpg')); e.setPage([url('p1.jpg')]);
  await until(async () => (await w.stored()).length === 4);
  delete w.reply['p1.jpg'];
  await until(async () => (await w.stored()).includes('p1.jpg'), 'it is retried later');
});

test('a damaged stored copy that cannot be shown is removed; a sound one is kept', async () => {
  const w = await browser({ prefs: { prefetch: 1 } }), s = Storage.create(w.db);
  await s.commit(await asset('c1.jpg'), new Blob([Buffer.alloc(120, 88)]), 0);
  await s.commit(await asset('c2.jpg'), new Blob([bodyOf('c2.jpg')]), 0);
  const e = await w.tab(); await e.recheck(url('c1.jpg')); await e.recheck(url('c2.jpg'));
  assert.deepEqual(await w.stored(), ['c2.jpg']); assert.equal(e.snapshot().completed, 1);
});

test('stress: two tabs, random failures, clears and pauses keep every stored file sound and the accounting exact', async () => {
  let seed = 7; const random = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff, nap = ms => new Promise(r => setTimeout(r, ms));
  const jpeg = { headers: { 'content-type': 'image/jpeg' } };
  for (let round = 0; round < 10; round++) {
    const w = await browser({ prefs: { prefetch: 1, covers: 1, global: 1, globalState: 'running' } });
    const tabs = [await w.tab({ resumed: true }), await w.tab({ resumed: true })];
    for (const n of ['a1.jpg', 'c1.jpg', 'p1.jpg', 'q1.jpg', 'b1.jpg']) w.reply[n] = () => { const r = random(); return r < .15 ? new Response('x', jpeg) : r < .3 ? new Response(Buffer.alloc(120, 65), jpeg) : r < .4 ? Error('net') : null; };
    for (let i = 0; i < 25; i++) {
      const e = tabs[Math.floor(random() * 2)], r = random();
      if (r < .2) e.setIssue(4, await local('p1.jpg', 'p2.jpg', 'q1.jpg')); else if (r < .4) e.setPage([url(random() < .5 ? 'p1.jpg' : 'q1.jpg')]);
      else if (r < .5) e.pause(); else if (r < .6) e.resume(); else if (r < .7) e.clear(); else if (r < .8) e.setCovers(random() < .5);
      else if (r < .9) e.setPrefetch(random() < .5); else await e.seen(url('c2.jpg'), await metaOf('c2.jpg'));
      await nap(random() * 4);
    }
    for (const e of tabs) { e.setPrefetch(false); e.setCovers(false); e.setGlobal(false); }
    await nap(30); for (const e of tabs) await Promise.race([e.settled(), nap(2000)]);
    const s = Storage.create(w.db), names = await w.stored(); let bytes = 0;
    for (const n of names) { const record = await s.get(url(n)); bytes += record.size; assert.equal(await Engine.crc32(record.blob), (await asset(n)).crc32, n); }
    assert.deepEqual(await s.progress(), { completed: names.length, bytes }); assert.equal(w.peak, 1);
    for (const e of tabs) e.suspend();
  }
});

test('covers stopped by an older «Clear cache» start again when the site opens', async () => {
  const w = await browser({ prefs: { covers: 1, coversSuppressed: 1 } }), e = await w.tab();
  await until(() => e.snapshot().coversDone === 2);
});

test('clearing during a transfer rejects the late write', async () => {
  const w = await browser(), e = await w.tab();
  w.hold = n => n === 'a1.jpg'; e.setGlobal(true);
  await until(() => w.names().includes('a1.jpg'));
  await e.clear(); assert.equal((await w.stored()).includes('a1.jpg'), false);
  w.hold = null; e.setGlobal(false); await e.settled();
});

test('all 172 issues, home, Browse, Search and the session shell load the production cache; the prototype stays separate', () => {
  const pages = ['index.html', 'titles.html', 'search.html', 'session.html', ...Array.from({ length: 172 }, (_, i) => `issues/${i + 1}/index.html`)];
  for (const file of pages) {
    const html = read(file), source = html.indexOf('local-source.js?v=rd13-1'), loader = html.indexOf('media-cache/loader.js?v=10');
    assert.ok(source > 0 && loader > source, file);
    assert.equal(html.split('media-cache/loader.js').length, 2, file);
  }
  const loader = read('assets/js/media-cache/loader.js');
  assert.match(loader, /if \(!context \|\| context\.prototype\) return/);
  assert.match(loader, /if \(!ENABLED\) \{ try \{ localStorage\.removeItem\(context\.enabledKey\)/);
  const code = ['loader.js', 'storage.js', 'engine.js', 'ui.js', 'page-bridge.js'].map(f => read('assets/js/media-cache/' + f)).join('\n');
  assert.doesNotMatch(code, /rd13-reader-prototype|showDirectoryPicker|cinefex-local-folder|serviceWorker/);
  for (const n of [1, 12, 132]) assert.ok(read(`issues/${n}/index.html`).includes('diagnostics/rd13/reader-cache-loader.js'));
});

test('issue data yields only Archive.org images and fonts within the size limit', () => {
  const data = read('issues/130/data.js'), issue = JSON.parse(data.slice(data.indexOf('=') + 1).trim().replace(/;$/, ''));
  const items = [...Engine.issueItems(issue.localAssets).values()];
  assert.equal(items.filter(i => i.type === 'font').length, 4);
  assert.ok(items.length > 800 && items.every(i => i.url.startsWith('https://archive.org/') && i.size <= Engine.MAX_ASSET && !/\.(mp4|m4v)/i.test(i.url)));
});

test('no video or video poster can enter the cache, in any issue or catalogue source', () => {
  const video = /\.(mp4|m4v|mov|webm)|^local-media:/i;
  let skipped = 0;
  for (let n = 1; n <= 172; n++) {
    const data = read(`issues/${n}/data.js`), { localAssets } = JSON.parse(data.slice(data.indexOf('=') + 1).trim().replace(/;$/, ''));
    skipped += Object.keys(localAssets).filter(u => video.test(u)).length;
    assert.ok([...Engine.issueItems(localAssets).keys()].every(u => !video.test(u)), `issue ${n}`);
  }
  assert.ok(skipped > 1000);
  assert.equal(Engine.makeItem('https://archive.org/download/x/clip.mp4', 10, 1), null);
});

test('embedded magazine fonts are requested one per message, as the resolver answers', () => {
  const source = read('assets/js/font-source.js');
  assert.match(source, /urls:\[url\]/); assert.match(source, /urls\.map\(requestOne\)/);
});
