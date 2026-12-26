/* RD-15 in the RD-17 prototype, «Modalità offline»: what the page and its Service Worker share. No DOM.
   The Reader is stored in a few packs made by scripts/offline/build_offline.py, apart from images and videos. A new
   version replaces the old one only when it is complete. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.CinefexOfflineCore = factory();
})(typeof globalThis === 'undefined' ? this : globalThis, () => {
  'use strict';
  const CACHE = 'cinefex-rd17-offline-v1', FOLDER = 'diagnostics/rd17/offline/', READY = FOLDER + 'ready.json', ISSUES = [1, 12, 132];
  const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json', webmanifest: 'application/manifest+json', png: 'image/png' };
  const fail = (message, code) => Object.assign(Error(message), { code });
  const table = Uint32Array.from({ length: 256 }, (_, n) => { for (let i = 0; i < 8; i++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc32 = bytes => { let c = 0xffffffff; for (const b of bytes) c = table[(c ^ b) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const prototype = url => { try { return new URL(url).searchParams.get('rd17-prototype') === '1'; } catch { return false; } };

  // The file of the site behind an address, without the version after «?». Null outside the site.
  function fileOf(url, base) {
    const u = new URL(url), site = new URL(base);
    if (u.origin !== site.origin || !u.pathname.startsWith(site.pathname)) return null;
    const path = decodeURIComponent(u.pathname.slice(site.pathname.length));
    return !path || path.endsWith('/') ? path + 'index.html' : path;
  }
  const packOf = file => { const n = /^(?:issues|content\/it\/issues|assets\/data\/search\/text)\/(\d+)\b/.exec(file)?.[1]; return n ? 'issue-' + n : 'shell'; };
  const ready = async (cache, base) => (await cache.match(base + READY))?.json() || null;

  const lists = new Map(); // Of the packs already read: the address of a pack changes with its content.
  async function read(cache, base, file) {
    const pack = (await ready(cache, base))?.packs.find(p => p.name === packOf(file)), blob = pack && await (await cache.match(base + FOLDER + pack.file))?.blob();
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

  // Downloads what is missing, one pack at a time. `font(item)`: its bytes from the private archive, or null.
  async function prepare({ cache, base, fetch, digest, font = async () => null, signal, progress = () => {} }) {
    const get = async (url, options) => {
      let response;
      try { response = await fetch(url, { signal, ...options }); } catch (error) { throw signal?.aborted ? fail('Stopped', 'STOPPED') : fail(error.message, 'NETWORK'); }
      if (!response.ok) throw fail('HTTP ' + response.status, 'UNAVAILABLE');
      return response;
    };
    const go = () => { if (signal?.aborted) throw fail('Stopped', 'STOPPED'); };
    const wanted = await (await get(base + FOLDER + 'index.json', { cache: 'no-cache' })).json();
    if (wanted.schemaVersion !== 1 || !wanted.packs?.length) throw fail('Invalid list', 'UNAVAILABLE');
    const total = wanted.packs.reduce((n, p) => n + p.size, 0), have = new Set((await cache.keys()).map(r => r.url));
    let done = 0;
    for (const pack of wanted.packs) {
      progress({ done, total });
      const url = base + FOLDER + pack.file;
      if (!have.has(url)) {
        const bytes = await (await get(url)).arrayBuffer().catch(error => { throw fail(error.message, 'NETWORK'); });
        if (bytes.byteLength !== pack.size || await digest(bytes) !== pack.sha256) throw fail('Different file', 'UNAVAILABLE');
        go();
        await cache.put(url, new Response(bytes, { headers: { 'content-type': 'text/plain' } }));
      }
      done += pack.size;
    }
    go();
    await cache.put(base + READY, new Response(JSON.stringify(wanted), { headers: { 'content-type': 'application/json' } }));
    const keep = new Set(wanted.packs.map(p => base + FOLDER + p.file).concat(base + READY));
    for (const url of have) if (url.startsWith(base + FOLDER) && !keep.has(url)) await cache.delete(url);
    progress({ done, total });
    for (const item of wanted.fonts || []) {
      if (have.has(item.url)) continue;
      let bytes = await font(item).catch(() => null);
      bytes ||= new Uint8Array(await (await get(item.url, { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer' })).arrayBuffer().catch(error => { throw fail(error.message, 'NETWORK'); }));
      if (bytes.length !== item.size || crc32(bytes) !== item.crc32) throw fail('Different font', 'UNAVAILABLE');
      go();
      await cache.put(item.url, new Response(bytes, { headers: { 'content-type': 'font/otf', 'access-control-allow-origin': '*' } }));
    }
    return wanted;
  }

  // Which requests of the site the Service Worker looks after. The normal Reader is left alone.
  function mine({ url, method, mode, referrer, range }, base) {
    if (method !== 'GET' || range) return false;
    if (/^https:\/\/archive\.org\/.*\.otf$/i.test(url)) return 'font';
    const file = fileOf(url, base);
    if (file === null) return false;
    if (prototype(url) || prototype(referrer)) return mode === 'navigate' ? 'page' : 'file';
    const from = referrer && fileOf(referrer, base);
    // Files asked for by a page of the magazine, shown inside the Reader, or by a style sheet: its own address says nothing.
    return from && (/^issues\/\d+\/(pages|assets)\//.test(from) || /\.css$/.test(from)) ? 'inside' : false;
  }
  return { CACHE, FOLDER, READY, ISSUES, fileOf, packOf, ready, read, prepare, mine, prototype, crc32 };
});
