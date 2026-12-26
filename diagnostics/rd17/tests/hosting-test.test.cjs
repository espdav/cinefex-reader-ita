'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), os = require('node:os'), path = require('node:path'), http = require('node:http');
const root = path.resolve(__dirname, '../../..'), RD17 = require('../hosting-test-core.js');

const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'rd17-'));
test.after(() => fs.rmSync(folder, { recursive: true, force: true }));
const built = import('../build-neutral-files.mjs').then(m => ({ info: m.build(folder), ...m }));

// The neutral files behind a real server; Archive.org is a second address of the same server.
async function site(options = {}) {
  await built;
  const index = JSON.parse(fs.readFileSync(path.join(folder, 'index.json'))), archive = new Map(index.groups.flatMap(g => g.files.map(f => [f.url, f.name])));
  const log = [];
  const server = http.createServer((q, r) => {
    const name = decodeURIComponent(q.url.slice(1)), range = /bytes=(\d+)-(\d+)/.exec(q.headers.range || '');
    log.push(name + (range ? '#' : ''));
    if (options.fail?.(name)) { r.writeHead(503); return r.end(); }
    let body = fs.readFileSync(path.join(folder, name));
    if (options.damage?.(name)) { body = Buffer.from(body); body[body.length - 20] ^= 1; }
    const answer = () => { if (range && options.range !== false) { r.writeHead(206); r.end(body.subarray(+range[1], +range[2] + 1)); } else { r.writeHead(200); r.end(body); } };
    options.slow?.(q) ? setTimeout(answer, 40) : answer();
  });
  await new Promise(done => server.listen(0, '127.0.0.1', done));
  test.after(() => { server.closeAllConnections(); server.close(); });
  const base = `http://127.0.0.1:${server.address().port}/`;
  const engine = RD17.create({ base, decode: async b => { assert.equal(b[0], 0x89); }, fetch: (u, o) => archive.has(u) ? fetch(base + archive.get(u), { ...o, headers: { 'x-archive': '1' } }) : fetch(u, o) });
  return { engine, log, index };
}

test('the files are neutral, sized like the real ones and within the free limits', async () => {
  const { info, sample } = await built, index = JSON.parse(fs.readFileSync(path.join(folder, 'index.json')));
  assert.deepEqual([info.groups, index.neutral, index.groups[0].files.length], [13, true, 12]);
  const real = sample();
  index.groups.forEach((g, i) => g.files.forEach((f, k) => {
    const bytes = fs.readFileSync(path.join(folder, f.name));
    assert.equal(bytes.length, real[i].files[k].size); assert.equal(RD17.crc32(bytes), f.crc32);
  }));
  const files = fs.readdirSync(folder, { recursive: true }).filter(f => fs.statSync(path.join(folder, f)).isFile());
  assert.ok(files.length < 1000 && files.every(f => fs.statSync(path.join(folder, f)).size <= 25 * 1048576));
});
test('all four methods load every page and are compared page by page', async () => {
  const { engine } = await site({ slow: q => q.headers['x-archive'] }), data = await engine.run({ rounds: 2 }), s = RD17.summary(data);
  assert.equal(data.results.length, 13 * 4 * 2);
  for (const m of RD17.METHODS) assert.deepEqual([s[m].pages, s[m].errors, s[m].supported], [26, 0, true], m);
  assert.deepEqual([s.page.pairs, s.page.wins], [26, 26]); assert.ok(s.page.speedup > 1);
});
test('a site without partial reads is reported once, never downloading the whole pack again', async () => {
  const { engine, log } = await site({ range: false }), data = await engine.run({ rounds: 2 }), s = RD17.summary(data);
  assert.equal(s.range.supported, false); assert.equal(s.single.pages, 26);
  const first = log.filter(n => n === 'pack.bin#').length;
  assert.ok(first <= 12, 'only the first page may ask: ' + first);
});
test('damaged and missing files count as errors, not as fast pages', async () => {
  const { engine } = await site({ damage: n => n === 'page/1-9.bin', fail: n => n === 'page/home.bin' }), s = RD17.summary(await engine.run({ rounds: 1 }));
  assert.deepEqual([s.page.pages, s.page.errors, [...s.page.codes].sort()], [11, 2, ['CRC', 'HTTP 503']]);
  assert.equal(s.page.pairs, 11);
});
test('the test can be stopped, and only accepts test addresses', async () => {
  const { engine } = await site(); let n = 0;
  const data = await engine.run({ stopped: () => ++n > 5 });
  assert.deepEqual([data.stopped, data.results.length], [true, 5]);
  assert.equal(RD17.address(' prova.pages.dev/x '), 'https://prova.pages.dev/');
  for (const bad of ['', 'http://a.pages.dev', 'https://pages.dev.example.com', 'javascript:alert(1)', 'https://example.com']) assert.equal(RD17.address(bad), null, bad);
});
test('the Reader does not load anything of this test', () => {
  for (const f of ['index.html', 'titles.html', 'search.html', 'session.html', 'issues/1/index.html', 'issues/12/index.html', 'issues/132/index.html']) assert.ok(!fs.readFileSync(path.join(root, f), 'utf8').includes('rd17'), f);
});
