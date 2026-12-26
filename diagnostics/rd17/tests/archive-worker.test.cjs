'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const worker = import('../archive-worker.mjs').then(m => m.default), CODE = 'abcd-efgh-jkmn-pqrs-tuvw-xyz2', SITE = 'https://cinefex-reader-db.pages.dev/';
const asked = [];
const ASSETS = { fetch: async request => { asked.push(request.url); const p = new URL(request.url).pathname; return p === '/index.json' ? new Response('{}', { headers: { 'content-type': 'application/json' } }) : p === '/page/1-6.bin' ? new Response('pack', { headers: { 'content-type': 'application/octet-stream' } }) : new Response('<!doctype html>', { headers: { 'content-type': 'text/html' } }); } };
const get = async (address, { code = CODE, ...options } = {}) => (await worker).fetch(new Request(SITE + address, options), { READER_CODE: code, ASSETS });

test('without the code, with a wrong one, or if the site has none, no file leaves the archive', async () => {
  asked.length = 0;
  for (const [address, options] of [['index.json'], ['page/1-6.bin?k='], ['page/1-6.bin?k=abcd-efgh-jkmn-pqrs-tuvw-xyz3'], ['?k=undefined', { code: undefined }], ['index.json', { code: '' }], ['index.json?k=short', { code: 'short' }], ['index.json?K=' + CODE]]) {
    const r = await get(address, options?.code === undefined && options ? { code: null } : options); assert.equal(r.status, 403, address); assert.equal(r.headers.get('cache-control'), 'no-store'); assert.equal(r.headers.get('access-control-allow-origin'), '*');
  }
  assert.equal(asked.length, 0);
});
test('with the code the files arrive, and the code goes no further', async () => {
  asked.length = 0; const r = await get('page/1-6.bin?k=ABCDEFGHJKMNPQRSTUVWXYZ2');
  assert.deepEqual([r.status, await r.text(), r.headers.get('cache-control')], [200, 'pack', 'private, max-age=31536000, immutable']); assert.deepEqual(asked, [SITE + 'page/1-6.bin']);
  assert.equal((await get('index.json?k=' + CODE)).headers.get('cache-control'), 'private, no-cache');
});
test('missing files are 404, other methods are refused', async () => {
  assert.equal((await get('page/none.bin?k=' + CODE)).status, 404); assert.equal((await get('index.json?k=' + CODE, { method: 'POST' })).status, 405); assert.equal((await get('index.json', { method: 'OPTIONS' })).status, 204);
});
test('the page creates a long code, stores it here only and says what the archive answers', async () => {
  const nodes = {}, stored = {}, calls = [], node = id => nodes[id] ??= { id, type: 'password', value: '', select() {} };
  const w = { document: { getElementById: node }, localStorage: { getItem: k => stored[k] ?? null, setItem: (k, v) => { stored[k] = v; }, removeItem: k => { delete stored[k]; } }, crypto, Uint8Array, encodeURIComponent, fetch: async url => { calls.push(url); return get(url.replace(SITE, ''), { code: w.secret }); } };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../archive-code.js'), 'utf8'), w); const wait = () => new Promise(r => setTimeout(r, 20));
  await wait(); assert.match(nodes.archive.textContent, /privato\. Inserisci/);
  nodes.make.onclick(); const code = nodes.code.value; assert.match(code, /^([a-z2-9]{4}-){5}[a-z2-9]{4}$/); assert.deepEqual(stored, {});
  nodes.save.onclick(); await wait(); assert.match(nodes.archive.textContent, /non è accettato/); w.secret = code; nodes.save.onclick(); await wait(); assert.match(nodes.archive.textContent, /codice è corretto/);
  assert.ok(calls.every(u => u.startsWith(SITE))); nodes.forget.onclick(); assert.deepEqual(stored, {});
  nodes.code.value = 'short'; nodes.save.onclick(); assert.deepEqual(stored, {});
});
