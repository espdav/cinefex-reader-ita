/* RD-17 prototype: the real Reader with images from the external test archive.
   Runs only with ?rd17-prototype=1, on the home page and issues 1, 12 and 132. It changes no shared file: it wraps
   the public image functions of this page. Order: local folder, test archive, Archive.org. Nothing is stored. */
(() => {
  'use strict';
  if (new URLSearchParams(location.search).get('rd17-prototype') !== '1') return;
  const sources = window.CinefexSources;
  if (!sources) return;
  const BASE = 'https://cinefex-reader-db.pages.dev/', TIMEOUT = 12000, PAUSE = 60000, KEEP = 2, LIMIT = 25 * 1048576;
  // The RD-13 production cache does not start on this page. Its settings and files are not touched.
  window.CinefexRD13Context = Object.freeze({ ...window.CinefexRD13Context, prototype: true });

  const original = { image: sources.image, release: sources.releaseImage };
  const table = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xedb88320 : n >>> 1; return n >>> 0; });
  const crc32 = bytes => { let c = 0xffffffff; for (const b of bytes) c = table[(c ^ b) & 255] ^ c >>> 8; return (c ^ 0xffffffff) >>> 0; };
  const folder = () => { const s = sources.status(); return s.connected || s.needsPermission; };
  const stats = { archive: new Set(), external: new Set(), errors: 0, times: [] };

  async function get(url, options, read) {
    const control = new AbortController(), timer = setTimeout(() => control.abort(), TIMEOUT);
    try {
      const response = await fetch(url, { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer', signal: control.signal, ...options });
      if (response.status !== 200) throw Error('HTTP ' + response.status);
      return await read(response);
    } finally { clearTimeout(timer); }
  }

  let index = null, indexRetry = 0;
  const files = () => {
    if (index || Date.now() < indexRetry) return index || Promise.resolve(new Map());
    return index = get(BASE + 'index.json', { cache: 'no-cache' }, r => r.json()).then(data => {
      if (data.schemaVersion !== 1 || !data.neutral) throw Error('INDEX');
      return new Map(data.groups.flatMap(group => group.files.map(file => [file.url, { ...file, group }])));
    }).catch(() => { index = null; indexRetry = Date.now() + PAUSE; stats.errors++; return new Map(); });
  };

  const packs = new Map(), retry = new Map(); // Only the last packs stay in memory; the browser keeps its own copy.
  function pack(group) {
    let job = packs.get(group.page);
    if (job) { packs.delete(group.page); packs.set(group.page, job); return job; }
    if (Date.now() < (retry.get(group.page) || 0)) return Promise.resolve(null);
    const size = group.files.reduce((n, f) => n + f.size, 0), start = performance.now();
    job = get(BASE + group.page, {}, async response => {
      const declared = Number(response.headers.get('content-length')) || 0;
      if (declared > LIMIT || size > LIMIT) throw Error('SIZE');
      const bytes = new Uint8Array(await response.arrayBuffer());
      if (bytes.length !== size) throw Error('SIZE');
      stats.times.push(performance.now() - start);
      if (stats.times.length > 50) stats.times.shift();
      return bytes;
    }).catch(() => { packs.delete(group.page); retry.set(group.page, Date.now() + PAUSE); stats.errors++; return null; });
    packs.set(group.page, job);
    while (packs.size > KEEP) packs.delete(packs.keys().next().value);
    return job;
  }
  async function external(url) {
    const file = (await files()).get(url), bytes = file && await pack(file.group);
    if (!bytes) return null;
    const part = bytes.subarray(file.inside, file.inside + file.size);
    if (crc32(part) !== file.crc32) { stats.errors++; return null; }
    return new Blob([part], { type: part[0] === 0x89 ? 'image/png' : 'image/jpeg' });
  }
  const count = (url, found) => { stats[found ? 'external' : 'archive'].add(url); if (found) stats.archive.delete(url); show(); };

  // Images of the Reader interface and of Reading Mode.
  const tokens = new WeakMap(), addresses = new WeakMap();
  function drop(image) {
    tokens.delete(image);
    const address = addresses.get(image);
    if (address) { URL.revokeObjectURL(address); addresses.delete(image); }
  }
  async function image(target, url) {
    if (!/^https:/i.test(url)) return original.image(target, url);
    drop(target); original.release(target);
    target.dataset.readerSrc = url;
    const token = {};
    tokens.set(target, token);
    await sources.ready;
    if (tokens.get(target) !== token) return;
    if (folder()) { show(); return original.image(target, url); }
    const blob = await external(url);
    if (tokens.get(target) !== token) return;
    count(url, !!blob);
    if (!blob) { target.src = url; return; }
    const address = URL.createObjectURL(blob);
    addresses.set(target, address);
    const end = event => {
      target.removeEventListener('load', end); target.removeEventListener('error', end);
      if (addresses.get(target) !== address) return;
      URL.revokeObjectURL(address); addresses.delete(target);
      if (event.type === 'error') { stats.errors++; stats.external.delete(url); count(url, false); target.src = url; }
    };
    target.addEventListener('load', end); target.addEventListener('error', end);
    target.src = address;
  }
  sources.image = image;
  sources.releaseImage = target => { drop(target); return original.release(target); };
  // The folder was connected or removed: the original code has just updated every image through its own path.
  addEventListener('cinefexsourcechange', () => {
    show();
    if (!folder()) for (const target of document.querySelectorAll('img[data-reader-src]')) image(target, target.dataset.readerSrc);
  });

  // Images and fonts requested by the original pages. Capture: answers before the original listener.
  addEventListener('message', async event => {
    const id = event.data?.cinefexResolveMedia, url = event.data?.urls?.[0];
    if (!id || typeof url !== 'string') return;
    const frame = [...document.querySelectorAll('#paper iframe')].find(item => item.contentWindow === event.source);
    if (!frame) return;
    event.stopImmediatePropagation();
    let blob = null;
    try {
      await sources.ready;
      if (folder()) blob = await sources.resolve(url, (window.ISSUE?.localAssets || window.BROWSE_SOURCES)?.[url]);
      else if (/^https:/i.test(url)) { blob = await external(url); if (/\.(png|jpe?g)$/i.test(url)) count(url, !!blob); }
    } catch {}
    if (frame.isConnected) event.source.postMessage({ cinefexResolvedMedia: id, entries: [{ url, blob }] }, '*');
  }, true);

  // Stay in the prototype while moving between its pages.
  const site = location.pathname.replace(/(?:issues\/\d+\/)?[^/]*$/, '');
  const pages = ['', 'index.html', ...[1, 12, 132].map(n => `issues/${n}/index.html`)].map(page => site + page);
  document.addEventListener('click', event => {
    const link = event.target.closest?.('a[href]');
    if (!link) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || !pages.includes(url.pathname) || url.searchParams.has('rd17-prototype')) return;
    url.searchParams.set('rd17-prototype', '1');
    link.href = url.href;
  }, true);

  let badge = null;
  function show() {
    if (!document.body) return;
    if (!badge) {
      badge = document.createElement('div');
      badge.id = 'rd17Badge'; badge.setAttribute('role', 'status');
      badge.style.cssText = 'position:fixed;left:8px;bottom:8px;z-index:99998;padding:5px 10px;border-radius:8px;background:#15233bdd;color:#fff;font:12px/1.4 system-ui;pointer-events:none';
      document.body.append(badge);
    }
    const sorted = [...stats.times].sort((a, b) => a - b), middle = sorted[sorted.length >> 1];
    badge.textContent = folder() ? 'Prova archivio: sospesa, è collegata la cartella locale'
      : `Prova archivio · Cloudflare: ${stats.external.size}${middle === undefined ? '' : ` (${(middle / 1000).toLocaleString('it-IT', { maximumFractionDigits: 2 })} s)`} · Archive.org: ${stats.archive.size} · Errori: ${stats.errors}`;
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', show, { once: true }); else show();
  files();
})();
