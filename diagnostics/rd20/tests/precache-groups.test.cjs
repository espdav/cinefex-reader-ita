'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), Core = require('../precache-core.js'), { create, pair } = require('../precache.js');
const tick = () => new Promise(r => setTimeout(r, 2)), file = (url, size) => ({ url, size, crc32: '0', inside: 0 });
const PAGES = [1, 2].map(n => ({ id: `132-${n}`, page: `p/${n}.bin`, files: [file('i' + n, 10)] })), FILMS = ['a', 'b'].map(n => ({ id: '132-video', page: `video/${n}.mp4`, video: { file: n + '.mp4', url: n, issue: 132 }, files: [file(n, 100)] }));

// The same wiring as archive-cache.js, with a browser that holds one download for each name.
function setup({ quota = 1e12 } = {}) {
  const s = { meta: new Map(), have: new Set(), live: new Map(), fetches: [], log: [], on: true, want: { prefetch: true, issue: 132, videos: true }, clock: 1e6, timers: new Set() };
  const records = { get: async k => structuredClone(s.meta.get(k)) || null, put: async r => { s.meta.set(r.key, structuredClone(r)); }, remove: async k => { s.meta.delete(k); },
    edit: async (k, at, change) => { const r = s.meta.get(k); if (r?.at !== at) return; const next = change(r); next ? s.meta.set(k, next) : s.meta.delete(k); return true; } };
  // What the Service Worker does, without the bodies.
  s.end = async (ids, result = 'success') => { const plan = s.meta.get(ids.PLAN); s.live.delete(ids.ID); if (!plan) return; if (result === 'success') for (const p of plan.packs) s.have.add(p.video ? p.video.url : p.files[0].url); s.meta.set(ids.STATE, { key: ids.STATE, at: s.clock, result: plan.stop ? 'stopped' : result, failed: [], tries: 0 }); s.meta.delete(ids.PLAN); };
  const manager = { get: async id => s.live.get(id), fetch: async (id, urls, o) => { const ids = id === Core.ID ? Core.IMAGES : Core.VIDEOS, job = { result: '', downloaded: 0, abort: async () => { s.log.push('abort ' + o.title); await s.end(ids, 'aborted'); } }; s.fetches.push([o.title, ...urls]); s.live.set(id, job); return job; } };
  const make = (ids, more) => { const rest = ids === Core.IMAGES ? Core.VIDEOS : Core.IMAGES; return create({ ids, records, other: () => records.get(rest.PLAN), option: { get: () => s.on, set: v => { s.on = v; } }, wanted: () => s.on ? s.want : {}, blocked: () => !!s.folder, address: p => p, link: async v => 'b2/' + v.file,
    store: { generation: async () => 0, progress: async () => ({ bytes: 0 }), present: async urls => new Set(urls.filter(u => s.have.has(u))) }, budget: () => 1e9, from: () => 1, estimate: async () => ({ quota, usage: 0 }), manager: async () => manager, online: () => true,
    remove: async () => { if (!s.meta.has(rest.PLAN)) s.log.push('unregister'); }, pause: () => { s.log.push('pause'); s.p.check(); }, clock: () => s.clock, setTimeout: f => { s.timers.add(f); return f; }, clearTimeout: f => s.timers.delete(f), ...more }); };
  s.open = () => { s.timers.clear(); const images = make(Core.IMAGES, { title: 'images', groups: () => PAGES, videosReady: () => false });
    s.p = pair(images, make(Core.VIDEOS, { title: 'videos', aside: true, groups: () => FILMS, wanted: () => s.on && s.want.videos ? { videos: true, issue: s.want.issue } : {}, queued: () => images.status().state === 'running', videosReady: () => !s.refused, videoFree: async () => 1e9 })); };
  s.idle = async () => { for (let i = 0; i < 8; i++) { await s.p.settled(); await tick(); } };
  s.wait = async ms => { s.clock += ms; const list = [...s.timers]; s.timers.clear(); list.forEach(f => f()); await s.idle(); };
  s.start = async () => { s.open(); s.p.check(); await s.idle(); return s; };
  return s;
}
const IMG = ['images', 'p/1.bin', 'p/2.bin'], VID = ['videos', 'b2/a.mp4', 'b2/b.mp4'];

test('two groups, the images first; they are ready while the videos go on', async () => {
  const s = await setup().start(); assert.deepEqual(s.fetches, [IMG, VID]);
  assert.deepEqual(s.p.status().groups.map(g => [g.kind, g.total]), [['images', 20], ['videos', 200]]);
  s.live.get(Core.ID).result = 'success'; await s.wait(2000); assert.deepEqual(s.p.status().groups.map(g => g.saving), [true, false]);
  await s.end(Core.IMAGES); await s.wait(2000);
  assert.deepEqual([[...s.have], s.p.status().state, s.p.status().groups.map(g => g.kind), s.fetches.length], [['i1', 'i2'], 'running', ['videos'], 2]);
  assert.deepEqual(['global', 'covers'].map(l => s.p.deferred('p/9.bin', l)), [false, false], 'the videos do not hold the images');
  await s.end(Core.VIDEOS); await s.wait(60000); assert.deepEqual([s.have.size, s.fetches.length, s.p.status().state], [4, 2, 'foreground']);
});
test('the videos behind the images are waiting, not still; both still: the Reader downloads', async () => {
  const s = await setup().start(), images = s.live.get(Core.ID);
  for (let i = 1; i < 12; i++) { images.downloaded = i; await s.wait(4000); } assert.deepEqual([s.p.status().state, s.p.deferred('video/a.mp4', 'prefetch')], ['running', true]);
  for (let i = 0; i < 12; i++) await s.wait(4000); assert.deepEqual([s.p.status().state, s.p.deferred('video/a.mp4', 'prefetch'), s.p.deferred('p/1.bin', 'prefetch'), s.log], ['slow', false, false, []]);
});
test('a group made by the earlier version, images and videos together, is kept and not asked for twice', async () => {
  const s = setup(); s.meta.set(Core.PLAN, { key: Core.PLAN, at: 5, bytes: 220, packs: [...PAGES.map(g => ({ page: g.page, issue: 132, for: ['prefetch'], files: g.files })), ...FILMS.map(g => ({ page: g.page, issue: 132, for: ['videos'], files: [], video: g.video }))] });
  s.live.set(Core.ID, { result: '', downloaded: 1, abort: async () => s.log.push('abort') }); await s.start(); assert.deepEqual([s.fetches, s.log], [[], []]);
  await s.end(Core.IMAGES); await s.wait(60000); assert.deepEqual([s.have.size, s.fetches], [4, []]);
});
test('cancelled from the browser, one group stops both; turned on again both start', async () => {
  for (const ids of [Core.IMAGES, Core.VIDEOS]) {
    const s = await setup().start(); await s.end(ids, 'aborted'); await s.wait(2000); await s.wait(2000);
    assert.deepEqual([s.on, s.live.size, s.meta.has(Core.PLAN) || s.meta.has(Core.VIDEOS.PLAN), s.p.status().state, s.log.includes('unregister')], [false, 0, false, 'cancelled', true]);
    await s.p.set(true); await s.idle(); assert.equal(s.live.size, 2);
  }
});
test('«Includi video» off stops the videos only; the local folder, Archive.org and «Cancella cache» stop both', async () => {
  let s = await setup().start(); s.want = { ...s.want, videos: false }; s.p.check(); await s.idle(); await s.wait(2000); assert.deepEqual([s.log, [...s.live.keys()]], [['abort videos'], [Core.ID]]);
  s = await setup().start(); s.folder = true; s.p.check(); await s.idle(); assert.deepEqual([s.live.size, s.p.status().state], [0, 'blocked']);
  s = await setup().start(); await s.p.hold(); await s.idle(); assert.equal(s.live.size, 0);
  s = await setup().start(); await s.p.withdraw(); assert.deepEqual([s.live.size, s.meta.has(Core.PLAN), s.meta.has(Core.VIDEOS.PLAN)], [0, false, false]);
});
test('the space already promised to the images is not promised to the videos; if the archive refuses them the images go on', async () => {
  let s = await setup({ quota: Core.RESERVE + 300 }).start(); assert.deepEqual(s.fetches, [IMG, ['videos', 'b2/a.mp4']]); // 150 - 20 = 130: one video.
  s = setup(); s.refused = true; await s.start(); assert.deepEqual([s.fetches, s.p.status().state], [[IMG], 'running']);
});
test('without video storage the images are the only group', async () => {
  const s = setup(); s.want = { prefetch: true, issue: 132 }; await s.start(); assert.deepEqual([s.fetches, s.p.status().groups.length], [[IMG], 1]);
  const only = pair({ status: () => ({ state: 'idle' }), check() {}, settled: async () => {}, deferred: () => false, set: async () => {} }, null); only.check(); await only.set(true); assert.equal(only.status().state, 'idle');
});
