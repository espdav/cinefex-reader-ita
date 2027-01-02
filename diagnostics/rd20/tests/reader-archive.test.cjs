'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), os = require('node:os'), path = require('node:path'), vm = require('node:vm');
const root = path.resolve(__dirname, '../../..'), code = fs.readFileSync(path.join(root, 'diagnostics/rd20/reader-archive.js'), 'utf8');
const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'rd20-reader-'));
test.after(() => fs.rmSync(folder, { recursive: true, force: true }));
const built = import('../../rd17/build-neutral-files.mjs').then(m => { m.build(folder); const file = path.join(folder, 'index.json'), index = { ...JSON.parse(fs.readFileSync(file)), private: true }; fs.writeFileSync(file, JSON.stringify(index)); return index.groups; });
const wait = (ms = 25) => new Promise(r => setTimeout(r, ms));

async function page({ extra = {}, search = '?rd20-prototype=1', status = { connected: false, needsPermission: false }, answer, stored = {} } = {}) {
  const groups = await built, calls = [], shown = [], released = [], blobs = new Map(), listeners = {}, clicks = [], frame = { isConnected: true, contentWindow: { replies: [], postMessage(m) { this.replies.push(m); } } }, images = [];
  const fetch = async (url, options) => {
    const name = url.replace('https://cinefex-reader-db.pages.dev/', ''); calls.push(name);
    const custom = await answer?.(name, options); if (custom) return custom;
    return new Response(fs.readFileSync(path.join(folder, name)));
  };
  const element = () => Object.assign(new EventTarget(), { dataset: {}, style: {}, setAttribute() {}, textContent: '' });
  const context = { prototype: false, database: 'd', enabledKey: 'k' };
  const w = {
    navigator: {}, Response, ...extra, localStorage: { getItem: k => stored[k] ?? null, setItem() {} }, DOMException, Promise,
    location: new URL('https://x.test/cinefex/issues/1/index.html' + search), fetch, performance, setTimeout, clearTimeout, AbortController, URLSearchParams, Blob, Uint8Array, Uint32Array, Error, Date,
    URL: Object.assign(function (...a) { return new URL(...a); }, { createObjectURL: b => { const u = 'blob:' + blobs.size; blobs.set(u, b); return u; }, revokeObjectURL: u => released.push(u) }),
    addEventListener: (type, fn, options) => (listeners[type] ??= []).push({ fn, options }), CinefexRD13Context: context,
    CinefexSources: { ready: Promise.resolve(), status: () => status, image: async (im, url) => { shown.push(url); im.src = 'original'; }, releaseImage() {}, resolve: async () => 'from-folder' },
    document: { readyState: 'complete', body: { append(b) { w.badge = b; } }, createElement: element, addEventListener: (t, fn) => clicks.push(fn), querySelector: () => null, currentScript: { src: 'https://x.test/cinefex/diagnostics/rd20/reader-archive.js' }, head: { append(s) { (w.loaded ??= []).push(s.src || s.href); } }, querySelectorAll: s => s.startsWith('#paper') ? [frame] : images },
  };
  w.window = w; w.parent = w; vm.runInNewContext(code, w);
  const image = async url => { const im = element(); images.push(im); await w.CinefexSources.image(im, url); return im; };
  const ask = async url => { let stopped = false; await listeners.message[0].fn({ data: { cinefexResolveMedia: 'i', urls: [url] }, source: frame.contentWindow, stopImmediatePropagation() { stopped = true; } }); return { stopped, blob: frame.contentWindow.replies.at(-1)?.entries[0].blob }; };
  return { w, groups, calls, shown, blobs, released, listeners, clicks, image, ask, context, status };
}

test('without the parameter nothing happens', async () => {
  const p = await page({ search: '?a=1' });
  assert.deepEqual([p.calls.length, Object.keys(p.listeners).length, p.w.CinefexRD13Context, p.w.loaded], [0, 0, p.context, undefined]);
});
test('one request serves every image of a page, with the exact bytes, away from the production cache', async () => {
  const p = await page(), group = p.groups[1], ims = await Promise.all(group.files.map(f => p.image(f.url)));
  assert.deepEqual(p.calls, ['index.json', group.page]); assert.deepEqual([p.w.CinefexRD13Context.prototype, p.w.CinefexRD13Context.database, p.w.CinefexRD13Context.enabledKey], [true, 'cinefex-rd20-private-v1', 'cinefex-rd20-cache-enabled']);
  for (const [i, f] of group.files.entries()) assert.deepEqual(Buffer.from(await p.blobs.get(ims[i].src).arrayBuffer()), fs.readFileSync(path.join(folder, f.name)));
  ims[0].dispatchEvent(new Event('load')); assert.equal(p.released.length, 1);
  assert.equal(p.shown.length, 0); assert.match(p.w.CinefexRD20.summary(), /Cloudflare: 2 .*Archive\.org: 0 · Errori: 0/);
});
test('original pages receive the images before the original listener', async () => {
  const p = await page(), file = p.groups[2].files[1];
  assert.equal(p.listeners.message[0].options, true);
  const covered = await p.ask(file.url); assert.equal(covered.stopped, true); assert.equal(covered.blob.size, file.size);
  assert.equal((await p.ask('https://archive.org/other.jpg')).blob, null);
  assert.match(p.w.CinefexRD20.summary(), /Archive\.org: 1/);
});
test('missing, damaged or unreachable archive: Archive.org, without insisting', async () => {
  for (const answer of [n => n.endsWith('.bin') && new Response('', { status: 404 }), n => { if (n.endsWith('.bin')) { const b = fs.readFileSync(path.join(folder, n)); b.fill(0, 100, 200); return new Response(b); } }, () => { throw new TypeError('offline'); }, n => n.endsWith('.bin') && new Response('short')]) {
    const p = await page({ answer }), url = p.groups[1].files[0].url;
    assert.equal((await p.image(url)).src, url); assert.equal((await p.image(url)).src, url);
    assert.ok(p.calls.length <= 2, p.calls.join());
  }
});
test('a picture that cannot be shown falls back once', async () => {
  const p = await page(), url = p.groups[1].files[0].url, im = await p.image(url);
  im.dispatchEvent(new Event('error')); assert.equal(im.src, url);
  assert.match(p.w.CinefexRD20.summary(), /Cloudflare: 0 .*Archive\.org: 1 · Errori: 1/);
});
test('the local folder always comes first', async () => {
  for (const status of [{ connected: true }, { needsPermission: true }]) {
    const p = await page({ status }), url = p.groups[1].files[0].url;
    assert.equal((await p.image(url)).src, 'original'); assert.equal((await p.ask(url)).blob, 'from-folder');
    assert.deepEqual(p.calls, ['index.json']);
  }
  const p = await page({ status: { connected: true } }), url = p.groups[1].files[0].url, im = await p.image(url);
  p.status.connected = false; p.listeners.cinefexsourcechange[0].fn(); await wait();
  assert.match(im.src, /^blob:/);
});
test('an image reused for another picture never shows the old one; two packs at most stay in memory', async () => {
  const p = await page(), [a, b] = [p.groups[1].files[0].url, p.groups[2].files[0].url];
  const target = Object.assign(new EventTarget(), { dataset: {} });
  await Promise.all([p.w.CinefexSources.image(target, a), p.w.CinefexSources.image(target, b)]);
  assert.equal(p.blobs.get(target.src).size, p.groups[2].files[0].size); assert.equal(target.dataset.readerSrc, b);
  const gone = Object.assign(new EventTarget(), { dataset: {} }), job = p.w.CinefexSources.image(gone, a);
  p.w.CinefexSources.releaseImage(gone); await job; assert.equal(gone.src, undefined);
  for (const g of p.groups.slice(1, 5)) await p.image(g.files[0].url);
  const before = p.calls.length; await p.image(p.groups[4].files[1].url); assert.equal(p.calls.length, before);
  await p.image(p.groups[1].files[1].url); assert.equal(p.calls.length, before + 1);
});
test('links keep the prototype on its own pages only', async () => {
  const p = await page(), go = href => { const link = { href }; p.clicks[0]({ target: { closest: () => link } }); return link.href; };
  assert.equal(go('https://x.test/cinefex/issues/12/index.html#page=3'), 'https://x.test/cinefex/issues/12/?rd20-prototype=1#page=3');
  assert.match(go('https://x.test/cinefex/index.html'), /rd20/);
  for (const h of ['https://x.test/cinefex/issues/13/index.html', 'https://x.test/cinefex/titles.html', 'https://archive.org/index.html']) assert.equal(go(h), h);
});
test('the Reader loads the prototype only behind its parameter, before the production cache', () => {
  for (const f of ['index.html', 'issues/1/index.html', 'issues/12/index.html', 'issues/132/index.html']) {
    const html = fs.readFileSync(path.join(root, f), 'utf8'), at = html.indexOf('rd20');
    assert.equal(html.split('rd20/reader-archive.js').length, 2);
    assert.match(html.slice(at - 40, at + 60), /<script>if\(.*rd20-prototype=1/);
    assert.ok(html.indexOf('local-source.js') < at && at < html.indexOf('media-cache/loader.js'), f);
  }
  for (const f of ['titles.html', 'search.html', 'session.html', 'issues/13/index.html']) assert.ok(!fs.readFileSync(path.join(root, f), 'utf8').includes('rd20'), f);
});
test('with Archive.org chosen every file comes from there, one at a time, and the production cache stays off', async () => {
  const groups = await built, [a, b] = groups[1].files, name = url => groups[1].files.find(f => f.url === url)?.name;
  const p = await page({ stored: { 'cinefex-rd20-source': 'archive' }, answer: url => name(url) && new Response(fs.readFileSync(path.join(folder, name(url)))) });
  const first = await p.image(a.url); await p.image(b.url); assert.match(first.src, /^blob:/); assert.deepEqual(Buffer.from(await p.blobs.get(first.src).arrayBuffer()), fs.readFileSync(path.join(folder, a.name)));
  assert.deepEqual(p.calls, ['index.json', a.url, b.url]); assert.equal(p.w.CinefexRD13Context.prototype, true); assert.equal(p.w.CinefexMediaCacheConfig.source, 'Archive.org');
  assert.ok(p.w.loaded.some(u => u.includes('simple-panel.js')));
});
test('nothing is shared with the prototype RD-17, apart from the code; with both parameters it stays off', async () => {
  const p = await page({ search: '?rd17-prototype=1&rd20-prototype=1' }); assert.equal(p.calls.length, 0);
  for (const f of fs.readdirSync(path.join(root, 'diagnostics/rd20')).filter(f => f.endsWith('.js'))) assert.deepEqual([...fs.readFileSync(path.join(root, 'diagnostics/rd20', f), 'utf8').matchAll(/(?:cinefex-rd17|CinefexRD17|rd17Source)[\w-]*/g)].map(m => m[0]).filter(n => n !== 'cinefex-rd17-code'), [], f);
});
test('a download given up by the cache stops, unless an image on screen needs it', async () => {
  const signals = [], p = await page({ answer: (n, o) => n.endsWith('.bin') && new Promise((ok, no) => { signals.push(o.signal); o.signal.addEventListener('abort', () => no(new DOMException('x', 'AbortError'))); setTimeout(() => ok(new Response(fs.readFileSync(path.join(folder, n)))), 40); }) });
  const file = (await p.w.CinefexRD20.files()).get(p.groups[1].files[0].url), a = new AbortController(), b = new AbortController();
  const alone = p.w.CinefexRD20.part(file, { signal: a.signal }); a.abort(); await assert.rejects(alone, { name: 'AbortError' }); assert.equal(signals[0].aborted, true);
  const shown = p.image(file.url); await wait(5); const shared = p.w.CinefexRD20.part(file, { signal: b.signal }); b.abort(); await assert.rejects(shared); await shown;
  assert.deepEqual([signals.length, signals[1].aborted], [2, false]); assert.match(p.w.CinefexRD20.summary(), /Errori: 0/);
});
test('private archive: the code goes only in the addresses of the archive', async () => {
  const p = await page({ stored: { 'cinefex-rd17-code': 'secret' }, answer: name => name.endsWith('?k=secret') ? new Response(fs.readFileSync(path.join(folder, name.split('?')[0]))) : new Response('', { status: 403 }) });
  const group = p.groups[1]; await p.image(group.files[0].url); assert.deepEqual(p.calls, ['index.json?k=secret', group.page + '?k=secret']); assert.match(p.w.CinefexRD20.summary(), /Cloudflare: 1/);
  await p.image('https://archive.org/other.jpg'); assert.ok(p.shown.every(u => !u.includes('secret')));
});
test('private archive without the code: Archive.org, and the reason is shown', async () => {
  const p = await page({ answer: () => new Response('', { status: 403 }) }), url = p.groups[1].files[0].url;
  assert.equal((await p.image(url)).src, url); assert.deepEqual(p.calls, ['index.json']); assert.match(p.w.CinefexRD20.summary(), /codice mancante o errato/);
  const old = await page({ answer: name => name === 'index.json' ? Response.json({ schemaVersion: 1, neutral: true, groups: [] }) : null });
  assert.equal((await old.image(url)).src, url); assert.match(old.w.CinefexRD20.summary(), /Archivio da aggiornare/); assert.deepEqual([old.w.CinefexRD20.outdated(), old.w.CinefexRD20.denied()], [true, false]);
});

const FLAG = 'cinefex-rd20-cache-enabled';
test('a stored image waits for the storage to open instead of being downloaded again', async () => {
  const p = await page({ stored: { [FLAG]: '1' } }), url = p.groups[1].files[0].url, shown = p.image(url);
  await wait(60); assert.deepEqual(p.calls, ['index.json']);
  p.w.CinefexRD20Cache = { lookup: async () => new Blob(['x']), seen() {} }; p.w.CinefexRD20.opened();
  assert.match((await shown).src, /^blob:/); assert.deepEqual(p.calls, ['index.json']);
});
test('everything received is offered to the cache once it has started, the image on screen first', async () => {
  const p = await page(), group = p.groups[1], seen = [];
  await p.image(group.files[1].url); await wait(); assert.equal(seen.length, 0);
  p.w.CinefexRD20Cache = { lookup: async () => null, seen: (url, f) => seen.push([url, f.size]) }; p.w.CinefexRD20.started(); await wait();
  assert.deepEqual(seen, [group.files[1], ...group.files.filter((f, i) => i !== 1)].map(f => [f.url, f.size]));
});
test('a network that does not answer: the copy of the index on this device is used, then the new one', async () => {
  const text = fs.readFileSync(path.join(folder, 'index.json'), 'utf8'), caches = { has: async () => true, open: async () => ({ match: async () => new Response(text), put: async () => {} }) };
  let answer; const p = await page({ extra: { caches, navigator: { onLine: false } }, answer: n => n === 'index.json' && new Promise(done => { answer = done; }) });
  const files = await p.w.CinefexRD20.files(); assert.equal(files.size, p.groups.flatMap(g => g.files).length);
  answer(new Response(text)); await wait(); assert.notEqual(await p.w.CinefexRD20.files(), files); assert.deepEqual(p.calls, ['index.json']);
});
test('without a network every image waits for the copy of the index, also those asked while it is being read', async () => {
  const text = fs.readFileSync(path.join(folder, 'index.json'), 'utf8'), caches = { has: async () => { await wait(40); return true; }, open: async () => ({ match: async () => new Response(text), put: async () => {} }) };
  const p = await page({ extra: { caches }, answer: () => { throw new TypeError('offline'); } }); await wait(10);
  assert.equal((await p.w.CinefexRD20.files()).size, p.groups.flatMap(g => g.files).length);
});
test('a page just received is not given to the background download, only while the cache is on', async () => {
  const stored = { [FLAG]: '1' }, p = await page({ stored }), [a, b] = [p.groups[1].files[0].url, p.groups[2].files[0].url];
  p.w.CinefexRD20.opened(); await p.image(a);
  assert.deepEqual([p.w.CinefexRD20.arriving(a), p.w.CinefexRD20.arriving(b)], [true, false]);
  delete stored[FLAG]; assert.equal(p.w.CinefexRD20.arriving(a), false);
});
