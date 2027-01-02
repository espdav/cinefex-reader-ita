'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), zlib = require('node:zlib');
const Store = require('../video-store.js'), { create, linker } = require('../video-cache.js'), Core = require('../precache-core.js');
const tick = (ms = 0) => new Promise(r => setTimeout(r, ms));

// The few parts of IndexedDB that the store uses: transactions one after another, undone if they are aborted.
function database() {
  const data = { videos: new Map(), parts: new Map() }; let queue = Promise.resolve();
  const inside = (key, r) => Array.isArray(r) ? key[0] === r[0][0] && key[1] >= r[0][1] && key[1] <= r[1][1] : key === r;
  return { data, transaction(names) {
    const tx = { error: null }, before = {}, waiting = []; let ended = false;
    const ask = work => { const r = {}; waiting.push(() => { r.result = work(); r.onsuccess?.(); }); return r; };
    tx.abort = () => { ended = true; for (const n of names) data[n] = before[n]; queueMicrotask(() => tx.onabort?.()); };
    tx.objectStore = n => ({ get: k => ask(() => structuredClone(data[n].get(JSON.stringify(k))?.value)), put: v => ask(() => { const k = n === 'videos' ? v.url : [v.url, v.n]; data[n].set(JSON.stringify(k), { k, value: v }); }),
      delete: r => ask(() => { for (const [id, e] of [...data[n]]) if (inside(e.k, r)) data[n].delete(id); }), clear: () => ask(() => data[n].clear()), getAll: r => ask(() => [...data[n].values()].filter(e => !r || inside(e.k, r)).map(e => e.value)) });
    queue = queue.then(async () => { for (const n of names) before[n] = new Map(data[n]); await null; while (waiting.length && !ended) { waiting.shift()(); await null; } if (!ended) tx.oncomplete?.(); });
    return tx;
  } };
}
const content = (size, seed) => Uint8Array.from({ length: size }, (_, i) => (i * 7 + seed) & 255);
const video = (issue, name, size, seed) => { const body = content(size, seed); return { issue, name, file: name, url: 'https://archive.org/' + name, size, crc32: zlib.crc32(body) >>> 0, body }; };
const stream = (body, step = 10, after) => new ReadableStream({ async pull(c) { this.at ??= 0; if (this.at >= body.length) return c.close(); await after?.(this.at); c.enqueue(body.slice(this.at, this.at += step)); } });
const A = video(132, 'a.mp4', 100, 1), B = video(132, 'b.mp4', 70, 2), C = video(12, 'c.mp4', 50, 3);

async function setup({ limitless = true, estimate } = {}) {
  const db = database(), store = Store.create(db, { part: 32, range: (a, b) => [a, b], clock: () => 5 });
  const s = { db, store, issue: 132, busy: false, playing: false, elsewhere: false, background: [], calls: [], released: 0, clock: 1e6, use: {}, answer: {}, timers: new Map(), linkError: null, count: {} };
  s.fetch = async (url, options) => {
    const v = [A, B, C].find(x => url.endsWith(x.file)), from = Number(/bytes=(\d+)-/.exec(options.headers.Range || '')?.[1] || 0); s.calls.push(v.file + (from ? '@' + from : ''));
    const how = s.answer[v.file]; if (how === 'cors') throw TypeError('Failed to fetch'); if (typeof how === 'number') return new Response('', { status: how });
    const body = how === 'bad' ? new Uint8Array(v.size) : how === 'short' ? v.body.slice(0, 40) : how === 'whole' ? v.body : v.body.slice(from);
    return new Response(stream(body, 10, async at => { if (options.signal.aborted) throw new DOMException('x', 'AbortError'); await s.during?.(v, at + from); if (options.signal.aborted) throw new DOMException('x', 'AbortError'); }), { status: from && how !== 'whole' ? 206 : 200 });
  };
  s.v = create({ store, videos: [A, B, C], wanted: () => s.issue, catalogue: () => !!s.all, calm: () => !s.images, from: () => s.from || 1, quiet: () => !s.busy, playing: () => s.playing, background: v => s.background.includes(v.file), use: () => s.use, released: () => { s.released++; }, estimate: async () => estimate ? { quota: estimate.quota, usage: estimate.usage + [...db.data.parts.values()].reduce((n, p) => n + p.value.blob.size, 0) } : null,
    link: async v => { if (s.linkError) throw s.linkError; return 'https://s3.x/' + v.file; }, fetch: s.fetch, clock: () => s.clock, count: (event, n = 1) => { s.count[event] = (s.count[event] || 0) + n; }, lock: work => work(!s.elsewhere),
    setTimeout: (f, ms) => { if (ms <= 300) return setTimeout(f, 0); const id = {}; s.timers.set(id, f); return id; }, clearTimeout: id => { s.timers.delete(id); if (id && !(id.constructor === Object)) clearTimeout(id); } });
  s.idle = async () => { for (let i = 0; i < 12; i++) { await tick(1); await s.v.settled(); } };
  s.wait = async ms => { s.clock += ms; const list = [...s.timers.values()]; s.timers.clear(); list.forEach(f => f()); await s.idle(); };
  s.go = async () => { s.v.check(); await s.idle(); };
  s.whole = async v => { const file = await store.blob(v); return !!file && Buffer.compare(Buffer.from(await file.arrayBuffer()), Buffer.from(v.body)) === 0; };
  return s;
}

test('the videos of the open issue are stored in parts and read again identical, one at a time', async () => {
  const s = await setup(); await s.go();
  assert.deepEqual(s.calls, ['a.mp4', 'b.mp4']); assert.ok(await s.whole(A) && await s.whole(B)); assert.equal(await s.store.blob(C), undefined);
  assert.ok([...s.db.data.parts.values()].every(p => p.value.blob.size <= 32)); assert.deepEqual([s.v.status().state, s.v.status().done, s.v.status().bytes, s.v.turn(), s.released], ['done', 2, 170, false, 1]);
  await s.go(); assert.equal(s.calls.length, 2);
});
test('off, or without an issue, nothing is asked for', async () => { const s = await setup(); s.issue = 0; await s.go(); assert.deepEqual([s.calls.length, s.v.status().state, s.v.turn()], [0, 'idle', false]); });
test('the images come first: it waits, and gives way in the middle of a video keeping what has arrived', async () => {
  const s = await setup(); s.busy = true; await s.go(); assert.deepEqual([s.calls.length, s.v.status().state, s.v.turn()], [0, 'waiting', true]);
  s.during = (v, at) => { if (at === 70) { s.busy = true; s.v.check(); } }; s.busy = false; await s.go();
  assert.deepEqual([(await s.store.get(A.url)).received, s.v.status().state], [64, 'waiting']); assert.equal(await s.store.blob(A), undefined, 'a partial video is never played');
  s.during = null; s.busy = false; await s.go(); assert.deepEqual(s.calls, ['a.mp4', 'a.mp4@64', 'b.mp4']); assert.ok(await s.whole(A));
});
test('while a video is being watched, or the browser downloads them, nothing starts', async () => {
  const s = await setup(); s.playing = true; await s.go(); assert.deepEqual([s.calls.length, s.v.status().state, s.v.turn()], [0, 'playing', false]);
  s.playing = false; s.background = ['a.mp4', 'b.mp4']; await s.go(); assert.deepEqual([s.calls.length, s.v.status().state], [0, 'background']);
  s.background = []; s.elsewhere = true; await s.go(); assert.deepEqual([s.calls.length, s.v.status().state], [0, 'elsewhere']);
});
test('another issue is opened: the download stops and the new issue starts', async () => {
  const s = await setup(); s.during = v => { if (v === A && s.issue === 132) { s.issue = 12; s.v.check(); } }; await s.go(); assert.deepEqual(s.calls, ['a.mp4', 'c.mp4']); assert.ok(await s.whole(C));
});
test('a server that ignores the request for the rest sends the whole file again', async () => {
  const s = await setup(); s.issue = 12; s.answer['c.mp4'] = 'short'; await s.go(); assert.deepEqual([(await s.store.get(C.url)).received, s.v.status().state], [40, 'network']);
  s.answer['c.mp4'] = 'whole'; await s.wait(60000); assert.deepEqual(s.calls, ['c.mp4', 'c.mp4@40']); assert.ok(await s.whole(C));
});
test('a damaged video is thrown away and not asked for again; the others go on', async () => {
  const s = await setup(); s.answer['a.mp4'] = 'bad'; await s.go(); assert.deepEqual([s.calls, s.v.status().state, s.v.status().done], [['a.mp4', 'b.mp4'], 'damaged', 1]); assert.equal(await s.store.get(A.url), null);
  s.answer = {}; s.v.retry(); await s.idle(); assert.ok(await s.whole(A));
});
test('refusals are told apart and retried slowly, without holding up the catalogue', async () => {
  const s = await setup(); s.answer['a.mp4'] = 'cors'; await s.go(); assert.deepEqual([s.v.status().state, s.v.turn(), s.calls.length], ['refused', false, 1]);
  await s.go(); assert.equal(s.calls.length, 1); s.answer = {}; s.linkError = Store.fail('x', 'OLD'); await s.wait(60000); assert.equal(s.v.status().state, 'old'); s.linkError = null; await s.wait(60000); assert.equal(s.v.status().state, 'old', 'the second wait is longer'); await s.wait(60000); assert.ok(await s.whole(A));
});
test('space: the videos of the issues opened longest ago go first, the open issue and everything else stay', async () => {
  const s = await setup({ estimate: { quota: 256 * 1048576 + 1000, usage: 860 } }); s.issue = 12; await s.go(); assert.ok(await s.whole(C)); s.use = { 12: 1, 132: 2 }; s.issue = 132; await s.go();
  assert.equal(await s.store.get(C.url), null, 'needs 100 bytes, 90 are free'); assert.ok(await s.whole(A)); assert.deepEqual([s.v.status().state, await s.store.blob(B)], ['full', undefined]);
  const f = await setup({ estimate: { quota: 256 * 1048576, usage: 0 } }); await f.go(); assert.deepEqual([f.calls.length, f.v.status().state], [0, 'full']);
  assert.equal(await s.v.free(132), Store.LIMIT - A.size);
});
test('cleared during a download: nothing is left behind, then it starts again', async () => {
  const s = await setup(); let once = true; s.during = async (v, at) => { if (once && at === 50) { once = false; await s.v.clear(); s.issue = 0; } }; await s.go(); assert.deepEqual([s.db.data.videos.size, s.db.data.parts.size], [0, 0]);
  s.issue = 132; await s.go(); assert.ok(await s.whole(A));
});
test('the address of a video comes from the archive; an earlier version of it is recognised', async () => {
  const ask = answer => linker(p => 'https://a.test/' + p + '?k=c', async (url, o) => { assert.equal(url, 'https://a.test/video/a.mp4?k=c&link=1'); assert.equal(o.redirect, 'manual'); return answer; })(A);
  assert.equal(await ask(new Response('https://s3.eu-central-003.backblazeb2.com/b/a.mp4?X')), 'https://s3.eu-central-003.backblazeb2.com/b/a.mp4?X');
  for (const [answer, code] of [[{ type: 'opaqueredirect', status: 0 }, 'OLD'], [new Response('<html>'), 'OLD'], [new Response('', { status: 403 }), 'DENIED'], [new Response('', { status: 503 }), 'SETUP'], [new Response('', { status: 500 }), 'NETWORK']]) await assert.rejects(ask(answer), e => e.code === code);
});

// «Pre-caching» together with «Includi video».
const groups = [{ id: 'home', page: 'page/home.bin', files: [{ url: 'h', size: 10 }] }, { id: '132-1', page: 'page/132-1.bin', files: [{ url: 'i', size: 3e8 }] }, { id: '132-2', page: 'page/132-2.bin', files: [{ url: 'j', size: 3e8 }] }, { id: '140-1', page: 'page/140-1.bin', files: [{ url: 'k', size: 10 }] },
  ...[A, B, C].map(v => ({ id: v.issue + '-video', page: 'video/' + v.file, video: v, files: [v] }))];
const choose = (want, more) => Core.choose({ groups, want, from: 132, stored: new Set(), free: 1e12, room: 1e12, videoFree: 1e12, ...more }).packs.map(p => p.name || p.page.slice(5));
test('with the Reader closed the last issue is completed: images, then its videos; the catalogue follows without videos', () => {
  assert.deepEqual(choose({ prefetch: true, videos: true, issue: 132 }), ['132-1.bin', '132-2.bin', 'a.mp4', 'b.mp4']);
  assert.deepEqual(choose({ prefetch: true, issue: 132 }), ['132-1.bin', '132-2.bin']); assert.deepEqual(choose({ global: true }, { groups: groups.filter(g => g.id !== '132-2') }), ['home.bin', '132-1.bin', '140-1.bin']);
  assert.deepEqual(choose({ prefetch: true, videos: true, issue: 132 }, { videoFree: 80 }), ['132-1.bin', '132-2.bin', 'b.mp4']);
  assert.equal(Core.keeps({ issue: 132, for: ['videos'], video: A }, { prefetch: true, issue: 132 }), false); assert.equal(Core.keeps({ issue: 132, for: ['videos'], video: A }, { videos: true, issue: 1 }), true);
});
test('the global download asks for every video: those of the open issue first, a group at a time; the images never do', () => {
  assert.deepEqual(choose({ catalogue: true }), ['a.mp4', 'b.mp4', 'c.mp4']); assert.deepEqual(choose({ catalogue: true, videos: true, issue: 12 }), ['c.mp4', 'a.mp4', 'b.mp4']);
  assert.deepEqual(choose({ catalogue: true }, { videoFree: 120 }), ['a.mp4']); assert.deepEqual(choose({ global: true }).filter(n => /mp4/.test(n)), []);
  const big = [1, 2, 3].map(n => ({ id: n + '-video', page: 'video/' + n, video: { file: n + '.mp4', issue: n }, files: [{ url: 'v' + n, size: 3e8 }] })); assert.deepEqual([choose({ catalogue: true }, { groups: big }).length, choose({ videos: true, issue: 1 }, { groups: big }).length], [1, 1]);
  const pack = { issue: 12, for: ['catalogue'], video: C }; assert.deepEqual([Core.keeps(pack, { videos: true, issue: 132 }), Core.keeps(pack, { catalogue: true })], [false, true], 'paused: only the videos of the catalogue stop');
});
test('with the global download: after its images, all the issues; paused, only the open issue goes on', async () => {
  let s = await setup(); s.issue = 0; s.all = true; s.images = true; await s.go(); assert.deepEqual([s.calls, s.v.status().state, s.v.turn()], [[], 'waiting', false], 'the images are not held back');
  s.images = false; await s.go(); assert.deepEqual([s.calls, s.v.status().state, s.v.status().total], [['c.mp4', 'a.mp4', 'b.mp4'], 'done', 3]);
  s = await setup(); s.issue = 132; s.all = true; s.images = true; await s.go(); assert.deepEqual([s.calls, s.v.status().state], [['a.mp4', 'b.mp4'], 'waiting']);
  s = await setup(); s.issue = 0; s.all = true; s.during = (v, at) => { if (at === 40) { s.all = false; s.v.check(); } }; await s.go(); assert.deepEqual([s.calls, s.v.status().state, (await s.store.get(C.url)).received], [['c.mp4'], 'idle', 32]);
  s.during = null; s.all = true; await s.go(); assert.equal(s.calls[1], 'c.mp4@32'); assert.ok(await s.whole(C));
});
test('the catalogue starts from the issue opened last and never deletes a stored video', async () => {
  let s = await setup(); s.issue = 0; s.all = true; s.from = 100; await s.go(); assert.deepEqual(s.calls, ['a.mp4', 'b.mp4', 'c.mp4']);
  s = await setup({ estimate: { quota: 256 * 1048576 + 1000, usage: 860 } }); s.issue = 0; s.all = true; await s.go();
  assert.ok(await s.whole(C)); assert.deepEqual([s.v.status().state, s.v.status().done], ['full', 1]); const n = s.calls.length; await s.go(); assert.equal(s.calls.length, n);
  assert.equal(await s.v.free(0), Store.LIMIT - C.size);
});
test('the Service Worker stores the videos in parts and stops if the plan is withdrawn', async () => {
  const go = async (answer, during) => {
    const s = await setup(), meta = new Map([[Core.PLAN, { key: Core.PLAN, at: 1, budget: 1e9, packs: [A, B].map(v => ({ page: 'video/' + v.file, name: v.file, issue: v.issue, for: ['videos'], size: v.size, files: [], video: v })) }]]);
    const records = { get: async k => meta.get(k) || null, put: async r => { meta.set(r.key, r); }, edit: async (k, at, f) => { const r = meta.get(k); if (r?.at !== at) return; const n = f(r); n ? meta.set(k, n) : meta.delete(k); return true; } };
    const out = await Core.settle({ result: 'success', records, store: { progress: async () => ({ bytes: 0 }) }, videos: s.store, videoLimit: 1e9, crc32: null, registration: { matchAll: async () => [A, B].map(v => ({ request: { url: 'https://s3.x/bucket/' + v.file + '?X=1' }, responseReady: Promise.resolve(answer?.(v) || new Response(stream(v.body, 10, at => during?.(meta, at)))) })) } });
    return { s, out, meta };
  };
  let r = await go(); assert.deepEqual([r.out.saved, r.out.failed, r.meta.has(Core.PLAN)], [2, [], false]); assert.ok(await r.s.whole(A) && await r.s.whole(B));
  r = await go(v => v === A && new Response(stream(new Uint8Array(100)))); assert.deepEqual([r.out.saved, r.out.failed], [1, ['video/a.mp4']]);
  r = await go(v => v === A && new Response('', { status: 403 })); assert.deepEqual([r.out.saved, r.out.failed], [1, []], 'an address that has expired is asked for again');
  r = await go(null, (meta, at) => { if (at === 50) meta.delete(Core.PLAN); }); assert.deepEqual([r.out, r.meta.size, await r.s.store.blob(A)], [null, 0, undefined]);
});

test('the diagnostics count the videos: started, checked, interrupted, wrong, already stored', async () => {
  const s = await setup(); s.answer['b.mp4'] = 'bad'; s.during = (v, at) => { if (v === A && at === 70 && !s.busy) { s.busy = true; s.v.check(); } }; await s.go(); assert.deepEqual(s.count, { transfers: 1, aborted: 1 });
  s.during = null; s.busy = false; await s.go(); assert.deepEqual(s.count, { transfers: 3, aborted: 1, completed: 1, bytes: 100, failed: 1 });
  s.issue = 12; await s.go(); s.issue = 132; await s.go(); assert.equal(s.count.cached, 1);
});
