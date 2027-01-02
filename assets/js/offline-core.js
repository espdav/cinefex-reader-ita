/* RD-15, «Modalità offline»: what the page and its Service Worker share. No DOM.
   The Reader is stored in packs made by scripts/offline/build_offline.py, apart from images and videos. The first time, each
   pack can be used as soon as it arrives; afterwards a new version replaces the old one only when it is complete. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.CinefexOfflineCore = factory();
})(typeof globalThis === 'undefined' ? this : globalThis, () => {
  'use strict';
  // Three offline modes, each with its own choice and its own list: the Reader and the prototypes RD-17 and RD-20, which
  // hold their pages only. The packs are stored once and stay until the person turns the mode off; those that another
  // mode needs stay for it.
  const PAGES = ['shell', 'data', 'issue-1', 'issue-12', 'issue-132'], OWNERS = { '': null, rd17: PAGES, rd20: PAGES };
  const ownerOf = url => { try { const q = new URL(url).searchParams; return ['rd17', 'rd20'].find(name => q.get(name + '-prototype') === '1') || ''; } catch { return ''; } };
  const CACHE = 'cinefex-offline-v1', FOLDER = 'offline/', READY = owner => `${FOLDER}ready${owner ? '-' + owner : ''}.json`, DAY = 86400000;
  const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json', webmanifest: 'application/manifest+json', png: 'image/png' };
  const fail = (message, code) => Object.assign(Error(message), { code });
  const table = Uint32Array.from({ length: 256 }, (_, n) => { for (let i = 0; i < 8; i++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc32 = bytes => { let c = 0xffffffff; for (const b of bytes) c = table[(c ^ b) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };

  // The file of the site behind an address, without the version after «?». Null outside the site.
  function fileOf(url, base) {
    const u = new URL(url), site = new URL(base);
    if (u.origin !== site.origin || !u.pathname.startsWith(site.pathname)) return null;
    const path = decodeURIComponent(u.pathname.slice(site.pathname.length));
    return !path || path.endsWith('/') ? path + 'index.html' : path;
  }
  function groupOf(file) {
    const issue = /^(?:issues|content\/it\/issues|assets\/data\/search\/text)\/(\d+)\b/.exec(file)?.[1];
    if (issue) return 'issue-' + issue;
    if (file.startsWith('assets/data/search/')) return file.startsWith('assets/data/search/it/') ? 'search-it' : 'search';
    return file.startsWith('assets/data/') && file !== 'assets/data/catalog.js' ? 'data' : 'shell';
  }
  // A large group is divided into more packs, in order: the file is in the last one that starts before it.
  const packOf = (packs, file) => { const group = groupOf(file); return packs.filter(p => p.group === group && p.first <= file).pop(); };
  const ready = async (cache, base, owner = '') => (await cache.match(base + READY(owner)))?.json() || null;
  // Removes what no list names: old versions, and the packs of a mode just turned off. True while another mode is on.
  async function tidy(cache, base) {
    const all = (await Promise.all(Object.keys(OWNERS).map(owner => ready(cache, base, owner)))).filter(Boolean), keep = new Set(all.flatMap(list => list.packs.map(p => base + FOLDER + p.file)));
    for (const { url } of await cache.keys()) if (url.startsWith(base + FOLDER) && url.endsWith('.txt') && !keep.has(url)) await cache.delete(url);
    return all.length > 0;
  }
  const leave = async (cache, base, owner = '') => { await cache.delete(base + READY(owner)); return tidy(cache, base); };

  const lists = new Map(); // Of the packs already read: the address of a pack changes with its content.
  async function read(cache, base, file, owner = '') {
    const pack = packOf((await ready(cache, base, owner))?.packs || [], file), blob = pack && await (await cache.match(base + FOLDER + pack.file))?.blob();
    if (!blob) return null;
    if (!lists.has(pack.file)) {
      const length = Number(await blob.slice(0, 10).text());
      lists.set(pack.file, { start: 10 + length, files: JSON.parse(await blob.slice(10, 10 + length).text()) });
    }
    const { start, files } = lists.get(pack.file), place = Object.hasOwn(files, file) && files[file];
    if (!place) return null;
    const type = TYPES[file.split('.').pop()] || 'application/octet-stream';
    return new Response(blob.slice(start + place[0], start + place[0] + place[1], type), { headers: { 'content-type': type } });
  }

  // Downloads what is missing, one pack at a time. `font(item)`: its bytes from another source, or null.
  async function prepare({ cache, base, fetch, digest, font = async () => null, signal, progress = () => {}, now = Date.now, owner = '' }) {
    const get = async (url, options) => {
      let response;
      try { response = await fetch(url, { signal, priority: 'low', ...options }); } catch (error) { throw signal?.aborted ? fail('Stopped', 'STOPPED') : fail(error.message, 'NETWORK'); }
      if (!response.ok) throw fail('HTTP ' + response.status, 'UNAVAILABLE');
      return response;
    };
    const go = () => { if (signal?.aborted) throw fail('Stopped', 'STOPPED'); };
    const declare = (packs, more) => { go(); return cache.put(base + READY(owner), new Response(JSON.stringify({ packs, ...more }), { headers: { 'content-type': 'application/json' } })); };
    const wanted = await (await get(base + FOLDER + 'index.json', { cache: 'no-cache' })).json();
    if (wanted.schemaVersion !== 2 || !wanted.packs?.length) throw fail('Invalid list', 'UNAVAILABLE');
    if (OWNERS[owner]) wanted.packs = wanted.packs.filter(p => OWNERS[owner].includes(p.group));
    const total = wanted.packs.reduce((n, p) => n + p.size, 0), have = new Set((await cache.keys()).map(r => r.url));
    const before = await ready(cache, base, owner), update = !!before?.complete, usable = [];
    let done = 0;
    for (const pack of wanted.packs) {
      progress({ done, total });
      const url = base + FOLDER + pack.file;
      if (!have.has(url)) {
        const bytes = await (await get(url)).arrayBuffer().catch(error => { throw signal?.aborted ? fail('Stopped', 'STOPPED') : fail(error.message, 'NETWORK'); });
        if (bytes.byteLength !== pack.size || await digest(bytes) !== pack.sha256) throw fail('Different file', 'UNAVAILABLE');
        go();
        await cache.put(url, new Response(bytes, { headers: { 'content-type': 'text/plain' } }));
      }
      done += pack.size; usable.push(pack);
      if (!update) await declare(usable);
    }
    await declare(wanted.packs, { complete: true, at: now() });
    await tidy(cache, base);
    progress({ done, total });
    for (const item of wanted.fonts || []) {
      if (have.has(item.url)) continue;
      let bytes = await font(item).catch(() => null);
      bytes ||= new Uint8Array(await (await get(item.url, { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer' })).arrayBuffer().catch(error => { throw fail(error.message, 'NETWORK'); }));
      if (bytes.length !== item.size || crc32(bytes) !== item.crc32) throw fail('Different font', 'UNAVAILABLE');
      go();
      await cache.put(item.url, new Response(bytes, { headers: { 'content-type': 'font/otf', 'access-control-allow-origin': '*' } }));
    }
    await declare(wanted.packs, { complete: true, at: now(), fonts: true });
  }
  // The pages come from the network while there is one: the copy on the device is renewed once a day.
  const recent = (state, now = Date.now()) => !!state?.fonts && now - state.at >= 0 && now - state.at < DAY;

  // Which requests the Service Worker looks after: the files of the site and the fonts, never images and videos of the magazine.
  function mine({ url, method, mode, range }, base) {
    if (method !== 'GET' || range) return false;
    if (/^https:\/\/archive\.org\/.*\.otf$/i.test(url)) return 'font';
    const file = fileOf(url, base);
    return file === null || file.startsWith(FOLDER) ? false : mode === 'navigate' ? 'page' : 'file';
  }
  // The article and its fonts never wait for the network when they are on this device: null. For everything else the network
  // comes first, to have the last version, but for this long at most: then the copy answers.
  const TEXT = /^(?:issues\/\d+\/assets\/.+\.html|content\/it\/issues\/.+\.json|assets\/data\/search\/text\/.+\.js)$/;
  const patience = (kind, file) => kind === 'font' || TEXT.test(file) ? null : file === 'content/it/manifest.json' ? 500 : 2500;
  return { CACHE, OWNERS, ownerOf, leave, FOLDER, READY, fileOf, groupOf, packOf, ready, recent, read, prepare, mine, patience, crc32 };
});
