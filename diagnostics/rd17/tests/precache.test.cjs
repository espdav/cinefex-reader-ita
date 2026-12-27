'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), path = require('node:path');
const root = path.resolve(__dirname, '../../..'), { crc32 } = require(path.join(root, 'assets/js/media-cache/engine.js')), Core = require('../precache-core.js'), { create } = require('../precache.js');
const tick = () => new Promise(r => setTimeout(r, 2));

// A small archive, a browser that downloads when told to, and the Service Worker code that stores the files.
async function setup({ issues = [1, 1, 12, 132], size = 1000, budget = 1e9, estimate = { quota: 1e12, usage: 0 }, from = 1 } = {}) {
  const groups = [], bodies = new Map(), counts = {};
  for (const [i, n] of [0, ...issues].entries()) {
    counts[n] = (counts[n] || 0) + 1;
    const parts = [0, 1].map(k => new Uint8Array(size).fill(i * 2 + k + 1)), page = `page/${n || 'home'}-${counts[n]}.bin`;
    groups.push({ id: n ? `${n}-${counts[n]}` : 'home', page, files: await Promise.all(parts.map(async (b, k) => ({ url: `https://archive.org/${i}-${k}.jpg`, size, crc32: await crc32(new Blob([b])), inside: k * size }))) });
    bodies.set(page, new Blob(parts));
  }
  const s = { groups, bodies, meta: new Map(), assets: new Map(), log: [], generation: 0, clock: 1e6, budget, wanted: true, want: {}, blocked: false, on: true, estimate, timers: new Set(), fetches: [], live: null, hold: false };
  const records = { get: async k => structuredClone(s.meta.get(k)) || null, put: async r => { s.meta.set(r.key, structuredClone(r)); }, remove: async k => { s.meta.delete(k); },
    edit: async (k, at, change) => { const r = s.meta.get(k); if (r?.at !== at) return; const next = change(r); next ? s.meta.set(k, next) : s.meta.delete(k); return true; } };
  const store = { generation: async () => s.generation, present: async urls => new Set(urls.filter(u => s.assets.has(u))), progress: async () => ({ bytes: [...s.assets.values()].reduce((n, b) => n + b.size, 0) }),
    commit: async (item, blob, generation) => { if (generation !== s.generation) throw Object.assign(Error('stale'), { code: 'STALE' }); s.beforeCommit?.(); s.assets.set(item.url, blob); } };
  s.finish = async (result, answer = () => 200) => {
    const job = s.live; s.live = null; job.result = result;
    if (s.hold) return;
    return Core.settle({ result, records, store, crc32, clock: () => s.clock, registration: { matchAll: async () => job.urls.map(url => {
      const code = answer(url.replace('https://a/', '')), body = bodies.get(url.replace('https://a/', ''));
      return { request: { url }, get responseReady() { return code === 0 ? Promise.reject(Error('aborted')) : Promise.resolve(code === 'bad' ? new Response(new Blob([new Uint8Array(body.size)])) : new Response(code === 200 ? body : '', { status: code })); } };
    }) } });
  };
  const manager = { get: async () => s.live || undefined, fetch: async (id, urls) => {
    if (s.refuse) throw s.refuse; if (s.live) throw new TypeError('exists');
    s.fetches.push(urls.map(u => u.slice(10))); s.live = { result: '', downloaded: 0, urls, abort: async () => { s.log.push('abort'); await s.finish('aborted', s.arrived || (() => 0)); return true; } }; return s.live; } };
  const make = () => create({ online: () => s.online ? s.online() : true, records, store, groups: () => groups, address: page => 'https://a/' + page, option: { get: () => s.on, set: v => { s.on = v; } }, wanted: () => s.on ? { ...s.want, global: s.wanted } : {}, blocked: () => s.blocked, budget: () => s.budget, from: () => from,
    estimate: async () => s.estimate, manager: async make => make || s.fetches.length ? manager : null, remove: async () => s.log.push('unregister'), pause: () => { s.wanted = false; s.log.push('pause'); s.p.check(); }, released: () => s.log.push('released'), clock: () => s.clock,
    setTimeout: fn => { s.timers.add(fn); return fn; }, clearTimeout: fn => s.timers.delete(fn) });
  s.p = make(); s.reopen = () => { s.timers.clear(); s.p = make(); };
  s.idle = async () => { for (let i = 0; i < 5; i++) { await s.p.settled(); await tick(); } };
  s.wait = async ms => { s.clock += ms; const list = [...s.timers]; s.timers.clear(); list.forEach(f => f()); await s.idle(); };
  s.records = records;
  return s;
}
const all = s => s.groups.flatMap(g => g.files.map(f => f.url));

test('the group follows the order of the global download and is stored with the Reader closed', async () => {
  const s = await setup({ from: 12 }); s.p.check(); await s.idle();
  assert.deepEqual(s.fetches, [['page/home-1.bin', 'page/12-1.bin', 'page/132-1.bin', 'page/1-1.bin', 'page/1-2.bin']]);
  assert.equal(s.p.status().state, 'running');
  s.timers.clear(); await s.finish('success'); // Nobody is listening.
  assert.deepEqual([...s.assets.keys()].sort(), all(s).sort()); assert.equal(s.meta.has(Core.PLAN), false);
  s.reopen(); s.p.check(); await s.idle(); assert.deepEqual([s.fetches.length, s.p.status().state], [1, 'foreground']);
});
test('alone it downloads nothing, and off it leaves nothing behind', async () => {
  const s = await setup(); s.wanted = false; s.p.check(); await s.idle(); assert.deepEqual([s.fetches.length, s.p.status().state], [0, 'idle']);
  s.on = false; s.p.check(); s.p.set(false); await s.idle(); assert.ok(s.log.includes('unregister'));
});
test('while the browser works the global download waits, the page being read does not', async () => {
  const s = await setup(); s.p.check(); await s.idle(); const page = s.fetches[0][0];
  assert.deepEqual(['global', 'prefetch', 'covers', 'reader', 'seen'].map(l => s.p.deferred(page, l)), [true, true, true, false, false]);
  assert.deepEqual([s.p.deferred('page/other.bin', 'global'), s.p.deferred('page/other.bin', 'prefetch')], [true, false]);
  await s.finish('success'); await s.wait(2000); assert.equal(s.p.deferred(page, 'global'), false); assert.ok(s.log.includes('released'));
});
test('pause stops it and keeps what has arrived; resume asks only for the rest', async () => {
  const s = await setup(); s.p.check(); await s.idle(); s.arrived = p => /1-1|home/.test(p) ? 200 : 0;
  s.wanted = false; s.p.check(); await s.idle(); await s.wait(2000);
  assert.deepEqual([s.assets.size, s.p.status().state, s.meta.has(Core.PLAN), s.log.includes('pause')], [4 + 0, 'idle', false, false].map((v, i) => i ? v : s.groups.filter(g => /1-1|home/.test(g.page)).length * 2));
  s.wanted = true; s.p.check(); await s.idle(); assert.equal(s.fetches.length, 2); assert.ok(!s.fetches[1].some(p => /1-1|home/.test(p)));
});
test('cancelled from the browser: the option goes off, the global download pauses, nothing starts again by itself', async () => {
  const s = await setup(); s.p.check(); await s.idle(); await s.finish('aborted', () => 0); await s.wait(2000);
  assert.deepEqual([s.p.status().state, s.on, s.wanted, s.fetches.length], ['cancelled', false, false, 1]);
  await s.wait(1e7); assert.equal(s.fetches.length, 1);
  s.wanted = true; s.p.check(); await s.idle(); assert.equal(s.fetches.length, 1); s.p.set(true); await s.idle(); assert.deepEqual([s.fetches.length, s.p.status().state], [2, 'running']);
});
test('local folder: stopped at once, nothing more is stored', async () => {
  const s = await setup(); s.p.check(); await s.idle(); s.arrived = () => 200; s.blocked = true; s.p.check(); await s.idle();
  assert.deepEqual([s.assets.size, s.p.status().state, s.log.includes('abort')], [0, 'blocked', true]);
  s.blocked = false; s.wanted = false; s.p.check(); await s.idle(); assert.equal(s.fetches.length, 1);
});
test('folder chosen, or cache cleared, while the files are being stored', async () => {
  let s = await setup(); s.p.check(); await s.idle(); let n = 0; s.beforeCommit = () => { if (++n === 3) s.meta.delete(Core.PLAN); };
  assert.equal(await s.finish('success'), null); assert.deepEqual([s.assets.size, s.meta.has(Core.STATE)], [3, false]);
  s = await setup(); s.p.check(); await s.idle(); s.generation++; assert.equal(await s.finish('success'), null); assert.equal(s.assets.size, 0);
});
test('the space limit holds before the download and at every file, even if it is lowered meanwhile', async () => {
  let s = await setup({ budget: 5000 }); s.p.check(); await s.idle(); assert.equal(s.fetches[0].length, 2);
  s.budget = 2500; await s.p.setBudget(); const out = await s.finish('success'); assert.deepEqual([out.full, s.assets.size], [true, 2]);
  s = await setup({ estimate: { quota: 32 * 1048576 + 8000, usage: 0 } }); s.p.check(); await s.idle(); assert.equal(s.fetches[0].length, 2, 'twice the size must fit');
  s = await setup({ budget: 100 }); s.p.check(); await s.idle(); assert.deepEqual([s.fetches.length, s.p.status().state], [0, 'foreground']);
});
test('missing or damaged packs are left to the global download, without asking again', async () => {
  const s = await setup(); s.p.check(); await s.idle(); await s.finish('failed', p => p === 'page/12-1.bin' ? 404 : p === 'page/1-1.bin' ? 'bad' : 200);
  assert.equal(s.assets.size, 6); await s.wait(2000); assert.equal(s.p.status().state, 'waiting'); assert.equal(s.p.deferred('page/12-1.bin', 'global'), false);
  for (let i = 0; i < 5; i++) await s.wait(60000); assert.deepEqual([s.fetches.length, s.p.status().state], [1, 'foreground']);
});
test('network failure: waits longer each time and asks again for what is missing', async () => {
  const s = await setup(); s.p.check(); await s.idle(); await s.finish('failed', p => p === 'page/1-1.bin' ? 200 : 503); await s.wait(2000); assert.equal(s.fetches.length, 1);
  await s.wait(60000); assert.deepEqual([s.fetches.length, s.fetches[1].length], [2, 4]);
  await s.finish('failed', () => 0); await s.wait(2000); await s.wait(60000); assert.equal(s.fetches.length, 2); await s.wait(60000); assert.equal(s.fetches.length, 3);
});
test('reopened while it is working: goes on without starting twice', async () => {
  const s = await setup(); s.p.check(); await s.idle(); s.reopen(); s.p.check(); await s.idle();
  assert.deepEqual([s.fetches.length, s.p.status().state, s.p.deferred(s.fetches[0][0], 'global')], [1, 'running', true]);
});
test('two tabs share one download', async () => {
  const s = await setup(); s.p.check(); await s.idle(); const first = s.p; s.reopen(); s.p.check(); await s.idle(); await first.apply(); assert.equal(s.fetches.length, 1);
});
test('browser closed badly: the lost plan is dropped after a minute and made again', async () => {
  const s = await setup(); s.p.check(); await s.idle(); s.live = null; s.reopen(); s.p.check(); await s.idle(); assert.equal(s.fetches.length, 1);
  await s.wait(30000); assert.equal(s.fetches.length, 1); await s.wait(31000); assert.equal(s.fetches.length, 2);
});
test('refused by the browser: the global download goes on by itself', async () => {
  const s = await setup(); s.refuse = Object.assign(Error('no'), { name: 'NotAllowedError' }); s.p.check(); await s.idle();
  assert.deepEqual([s.p.status().state, s.p.deferred('x', 'global'), s.meta.has(Core.PLAN)], ['waiting', false, false]);
});
test('cleared: withdrawn first, then it starts again from the beginning', async () => {
  const s = await setup(); s.p.check(); await s.idle(); s.arrived = () => 200; await s.p.withdraw(); s.generation++; assert.equal(s.assets.size, 0);
  await s.p.apply(); assert.deepEqual([s.fetches.length, s.fetches[1].length], [2, 5]);
});
test('groups are limited', () => {
  const groups = Array.from({ length: 4000 }, (_, i) => ({ id: `${1 + (i >> 5)}-${i}`, page: 'p' + i, files: [{ url: 'u' + i, size: 1e6 }] }));
  const next = Core.choose({ groups, from: 1, stored: new Set(), free: Infinity }); assert.deepEqual([next.packs.length, next.full], [500, false]);
});
const pages = (s, i) => s.fetches[i].map(p => p.slice(5, -4));
test('with the covers only, or with the open issue only, it takes just their files', async () => {
  let s = await setup(); s.wanted = false; s.want = { covers: true }; s.p.check(); await s.idle(); assert.deepEqual(pages(s, 0), ['home-1']);
  await s.finish('success'); for (let i = 0; i < 3; i++) await s.wait(60000); assert.deepEqual([s.fetches.length, s.p.status().state], [1, 'foreground']);
  s = await setup(); s.wanted = false; s.want = { prefetch: true, issue: 1 }; s.p.check(); await s.idle(); assert.deepEqual(pages(s, 0), ['1-1', '1-2']);
  s = await setup(); s.wanted = false; s.want = { prefetch: true, issue: 0 }; s.p.check(); await s.idle(); assert.equal(s.fetches.length, 0, 'no issue opened yet');
});
test('pause stops only the catalogue: covers and open issue go on', async () => {
  const s = await setup({ from: 12 }); s.want = { covers: true, prefetch: true, issue: 12 }; s.p.check(); await s.idle(); assert.equal(s.fetches[0].length, 5);
  s.arrived = p => /home/.test(p) ? 200 : 0; s.wanted = false; s.p.check(); await s.idle(); assert.equal(s.p.status().state, 'stopping'); await s.wait(2000);
  assert.deepEqual([pages(s, 1), s.assets.size, s.p.status().state], [['12-1'], 2, 'running']);
});
test('opening another issue does not stop the one in progress, which is followed by the new one', async () => {
  const s = await setup(); s.wanted = false; s.want = { prefetch: true, issue: 1 }; s.p.check(); await s.idle(); s.want.issue = 12; s.p.check(); await s.idle();
  assert.deepEqual([s.fetches.length, s.log.includes('abort'), s.p.deferred('page/12-1.bin', 'prefetch'), s.p.deferred('page/1-1.bin', 'prefetch')], [1, false, false, true]);
  await s.finish('success'); await s.wait(2000); assert.deepEqual(pages(s, 1), ['12-1']);
});
test('an option turned off is stopped, one turned on is added when the group has finished', async () => {
  const s = await setup(); s.wanted = false; s.want = { covers: true }; s.p.check(); await s.idle(); s.want.prefetch = true; s.want.issue = 132; s.p.check(); await s.idle(); assert.equal(s.fetches.length, 1);
  await s.finish('success'); await s.wait(2000); assert.deepEqual(pages(s, 1), ['132-1']);
  s.want = {}; s.p.check(); await s.idle(); await s.wait(2000); assert.deepEqual([s.p.status().state, s.meta.has(Core.PLAN), s.fetches.length], ['idle', false, 2]);
});
test('changing source stops everything, also with covers and open issue on', async () => {
  const s = await setup(); s.wanted = false; s.want = { covers: true, prefetch: true, issue: 1 }; s.p.check(); await s.idle(); await s.p.hold(); await s.idle(); await s.wait(60000);
  assert.deepEqual([s.fetches.length, s.live, s.meta.has(Core.PLAN)], [1, null, false]);
});
test('cancelled with the Reader closed and only the covers on: it stays off after reopening', async () => {
  const s = await setup(); s.wanted = false; s.want = { covers: true }; s.p.check(); await s.idle(); await s.finish('aborted', () => 0); s.reopen(); s.p.check(); await s.idle(); await s.wait(1e7);
  assert.deepEqual([s.on, s.fetches.length, s.p.status().state], [false, 1, 'cancelled']);
});

test('the browser stays still: the other options download by themselves, and wait again if it goes on', async () => {
  const s = await setup(); s.p.check(); await s.idle(); const page = s.fetches[0][0], waits = () => [s.p.deferred(page, 'global'), s.p.deferred(page, 'prefetch'), s.p.status().state];
  await s.wait(2000); s.live.downloaded = 500; await s.wait(14000); await s.wait(14000); assert.deepEqual(waits(), [true, true, 'running'], 'still arriving');
  await s.wait(2000); assert.deepEqual(waits(), [false, false, 'slow']); assert.ok(s.log.includes('released') && !s.log.includes('abort')); assert.equal(s.on, true);
  s.live.downloaded = 900; await s.wait(4000); assert.deepEqual(waits(), [true, true, 'running']);
  await s.wait(16000); assert.equal(waits()[2], 'slow'); await s.finish('success'); await s.wait(4000); assert.deepEqual([s.assets.size, s.p.status().state, s.fetches.length], [all(s).length, 'foreground', 1]);
});
test('still for ever: when the Reader has downloaded everything the browser is stopped; the time counts across pages', async () => {
  const s = await setup(); s.p.check(); await s.idle(); await s.wait(2000); s.clock += 20000; s.reopen(); s.p.check(); await s.idle(); assert.equal(s.p.status().state, 'slow');
  for (const url of all(s)) s.assets.set(url, { size: 1000 }); await s.wait(4000); await s.wait(2000); assert.deepEqual([s.log.filter(l => l === 'abort').length, s.fetches.length, s.p.status().state, s.on], [1, 1, 'foreground', true]);
});
test('without a connection the browser is only waiting', async () => {
  const s = await setup(); s.online = () => false; s.p.check(); await s.idle(); for (let i = 0; i < 4; i++) await s.wait(50000); assert.deepEqual([s.fetches.length, s.p.status().state], [1, 'running']);
});

test('with the Reader open the files are stored as they arrive, in any order; the end adds only the rest', async () => {
  const s = await setup(), here = new Set(), read = []; s.p.check(); await s.idle(); const urls = s.live.urls, store = { generation: async () => 0, present: async u => new Set(u.filter(x => s.assets.has(x))), progress: async () => ({ bytes: s.assets.size * 1000 }), commit: async (i, b) => { s.assets.set(i.url, b); } };
  const registration = { matchAll: async () => urls.map(url => ({ request: { url }, get responseReady() { read.push(url); return here.has(url) ? Promise.resolve(new Response(s.bodies.get(url.slice(10)))) : new Promise(() => {}); } })) };
  let told = 0; const job = {}, go = more => Core.gather({ registration, records: s.records, store, crc32, job, late: 5, saved: () => told++, ...more });
  await go(); assert.equal(s.assets.size, 0); here.add(urls[4]).add(urls[2]); await go(); assert.deepEqual([s.assets.size, told, s.meta.has(Core.PLAN)], [4, 2, true]);
  read.length = 0; await go(); assert.deepEqual(read.sort(), [0, 1, 3].map(i => urls[i]).sort(), 'what is stored is not read again');
  here.add(urls[0]); await go({ going: () => false }); assert.equal(s.assets.size, 4);
  s.meta.get(Core.PLAN).stop = true; await go(); assert.equal(s.assets.size, 4); s.meta.get(Core.PLAN).stop = false;
  s.meta.get(Core.PLAN).budget = 4500; await go(); assert.deepEqual([s.assets.size, job.full], [4, true]); s.meta.get(Core.PLAN).budget = 1e9;
  const out = await s.finish('success'); assert.deepEqual([out.saved, s.assets.size, out.full], [6, 10, false]);
});
test('damaged or refused files are left to the end, which reports them; a withdrawn plan stores nothing', async () => {
  const s = await setup(); s.p.check(); await s.idle(); const job = {}, store = { generation: async () => 0, present: async () => new Set(), progress: async () => ({ bytes: 0 }), commit: async i => { s.assets.set(i.url, 1); s.meta.delete(Core.PLAN); } };
  const answer = [() => Promise.reject(Error('x')), () => Promise.resolve(new Response('', { status: 404 })), () => Promise.resolve(new Response('bad')), u => Promise.resolve(new Response(s.bodies.get(u.slice(10)))), () => new Promise(() => {})];
  await assert.rejects(Core.gather({ registration: { matchAll: async () => s.live.urls.map((url, i) => ({ request: { url }, get responseReady() { return answer[i](url); } })) }, records: s.records, store, crc32, job, late: 5 }), { code: 'STALE' });
  assert.deepEqual([s.assets.size, s.meta.has(Core.STATE), job.seen.size], [1, false, 3]);
});
