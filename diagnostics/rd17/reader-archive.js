/* RD-17 prototype: the real Reader with images from the external test archive.
   Runs only with ?rd17-prototype=1, on the home page and issues 1, 12 and 132. It changes no shared file: it wraps
   the public image functions of this page. The button beside «Scegli cartella» chooses the source:
   Cloudflare (local folder, stored copies, test archive, then Archive.org) or Archive.org alone. */
(() => {
  'use strict';
  if (new URLSearchParams(location.search).get('rd17-prototype') !== '1') return;
  const sources = window.CinefexSources;
  if (!sources) return;
  // The shared session shell belongs to the normal Reader: the prototype always runs in its own page. Addresses
  // without «index.html» are not sent to the shell.
  const direct = href => href.replace(/\/index\.html(?=[?#]|$)/, '/');
  if (parent !== window) { parent.location.replace(direct(location.href)); return; }
  const BASE = 'https://cinefex-reader-db.pages.dev/', SOURCE = 'cinefex-rd17-source', VERSION = 'rd17-2', TIMEOUT = 15000, PAUSE = 60000, KEEP = 2, LIMIT = 25 * 1048576;
  // The RD-13 production cache does not start on this page. Its settings and files are not touched.
  const cache = { database: 'cinefex-rd17-prototype-v1', enabledKey: 'cinefex-rd17-cache-enabled' };
  window.CinefexRD13Context = Object.freeze({ ...cache, prototype: true });

  const original = { image: sources.image, release: sources.releaseImage };
  const table = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xedb88320 : n >>> 1; return n >>> 0; });
  const crc32 = bytes => { let c = 0xffffffff; for (const b of bytes) c = table[(c ^ b) & 255] ^ c >>> 8; return (c ^ 0xffffffff) >>> 0; };
  const folder = () => { const s = sources.status(); return s.connected || s.needsPermission; };
  const italian = () => { try { return localStorage.getItem('cinefex-language') === 'it'; } catch { return false; } };
  let source = 'cloudflare';
  try { if (localStorage.getItem(SOURCE) === 'archive') source = 'archive'; } catch {}
  const cloudflare = () => source === 'cloudflare';
  const fail = (message, code) => Object.assign(Error(message), { code });
  const stats = { archive: new Set(), external: new Set(), stored: new Set(), errors: 0, times: [] };

  // The limit is on silence, not on the whole download: a slow line may take longer.
  async function get(url, options, read) {
    const control = new AbortController();
    let timer;
    const alive = () => { clearTimeout(timer); timer = setTimeout(() => control.abort(), TIMEOUT); };
    try {
      alive();
      const response = await fetch(url, { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer', signal: control.signal, ...options });
      if (response.status !== 200) throw Object.assign(fail('HTTP ' + response.status, response.status >= 500 || response.status === 429 ? 'NETWORK' : 'HTTP'), { status: response.status });
      return await read(response, alive);
    } catch (error) { throw error.code && typeof error.code === 'string' ? error : fail(error.message, 'NETWORK'); } finally { clearTimeout(timer); }
  }
  async function body(response, size, alive) {
    const reader = response.body.getReader(), bytes = new Uint8Array(size);
    let at = 0;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      alive();
      if (at + value.length > size) { reader.cancel().catch(() => {}); throw fail('More bytes than declared', 'SIZE'); }
      bytes.set(value, at); at += value.length;
    }
    if (at !== size) throw fail('Incomplete pack', 'SIZE');
    return bytes;
  }

  let index = null, indexRetry = 0, known = new Map(), groups = [];
  const files = () => {
    if (index || Date.now() < indexRetry) return index || Promise.resolve(new Map());
    return index = get(BASE + 'index.json', { cache: 'no-cache' }, r => r.json()).then(data => {
      if (data.schemaVersion !== 1 || !data.neutral) throw Error('INDEX');
      groups = data.groups;
      return known = new Map(groups.flatMap(group => group.files.map(file => [file.url, { ...file, group }])));
    }).catch(() => { index = null; indexRetry = Date.now() + PAUSE; stats.errors++; return new Map(); });
  };

  const packs = new Map(), retry = new Map(); // Only the last packs stay in memory; the browser keeps its own copy.
  function pack(group, fresh) {
    let job = !fresh && packs.get(group.page);
    if (job) { packs.delete(group.page); packs.set(group.page, job); return job; }
    const waiting = !fresh && retry.get(group.page);
    if (waiting && Date.now() < waiting.until) return Promise.reject(waiting.error);
    const size = group.files.reduce((n, f) => n + f.size, 0), start = performance.now();
    if (size > LIMIT) return Promise.reject(fail('Pack too large', 'SIZE'));
    job = get(BASE + group.page, fresh ? { cache: 'reload' } : {}, (response, alive) => body(response, size, alive)).then(bytes => {
      stats.times.push(performance.now() - start);
      if (stats.times.length > 50) stats.times.shift();
      retry.delete(group.page);
      return bytes;
    });
    packs.set(group.page, job);
    job.catch(error => { if (packs.get(group.page) === job) packs.delete(group.page); retry.set(group.page, { until: Date.now() + PAUSE, error }); stats.errors++; });
    while (packs.size > KEEP) packs.delete(packs.keys().next().value);
    return job;
  }
  const part = async (file, fresh) => (await pack(file.group, fresh)).subarray(file.inside, file.inside + file.size);
  // Where an image comes from while Cloudflare is chosen: the stored copy, then the pack of its page.
  async function find(url) {
    const file = (await files()).get(url);
    if (!file) return null;
    const stored = await window.CinefexRD17Cache?.lookup(url, file);
    if (stored) return { blob: stored, from: 'stored' };
    try {
      const bytes = await part(file);
      if (crc32(bytes) !== file.crc32) { stats.errors++; return null; }
      return { blob: new Blob([bytes], { type: bytes[0] === 0x89 ? 'image/png' : 'image/jpeg' }), from: 'external' };
    } catch { return null; }
  }
  function count(url, from) {
    for (const name of ['archive', 'external', 'stored']) stats[name][name === from ? 'add' : 'delete'](url);
    show();
    if (from === 'external') window.CinefexRD17Cache?.seen(url, known.get(url));
  }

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
    const found = cloudflare() ? await find(url) : null;
    if (tokens.get(target) !== token) return;
    count(url, found?.from || 'archive');
    if (!found) { target.src = url; return; }
    const address = URL.createObjectURL(found.blob);
    addresses.set(target, address);
    const end = event => {
      target.removeEventListener('load', end); target.removeEventListener('error', end);
      if (addresses.get(target) !== address) return;
      URL.revokeObjectURL(address); addresses.delete(target);
      if (event.type === 'error') {
        stats.errors++; count(url, 'archive'); target.src = url;
        if (found.from === 'stored') window.CinefexRD17Cache?.recheck(url);
      }
    };
    target.addEventListener('load', end); target.addEventListener('error', end);
    target.src = address;
  }
  sources.image = image;
  sources.releaseImage = target => { drop(target); return original.release(target); };
  // Folder or source changed: the original code has just updated every image through its own path.
  addEventListener('cinefexsourcechange', () => {
    if (leaving && !folder()) choose('archive'); // «Usa archive.org» does what it says.
    leaving = false;
    controls(); show();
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
      else if (/^https:/i.test(url)) {
        const found = cloudflare() ? await find(url) : null;
        blob = found?.blob || null;
        if (/\.(png|jpe?g)$/i.test(url)) count(url, found?.from || 'archive');
      }
    } catch {}
    if (frame.isConnected) event.source.postMessage({ cinefexResolvedMedia: id, entries: [{ url, blob }] }, '*');
  }, true);

  // Stay in the prototype while moving between its pages.
  const site = location.pathname.replace(/(?:issues\/\d+\/)?[^/]*$/, '');
  const pages = ['', 'index.html', ...[1, 12, 132].flatMap(n => [`issues/${n}/`, `issues/${n}/index.html`])].map(page => site + page);
  document.addEventListener('click', event => {
    const link = event.target.closest?.('a[href]');
    if (!link) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || !pages.includes(url.pathname) || url.searchParams.has('rd17-prototype')) return;
    url.searchParams.set('rd17-prototype', '1');
    link.href = direct(url.href);
  }, true);

  // «File locali»: one new button after the existing ones, which keep their look, words and behaviour.
  // The line above the buttons names the source in use.
  let button = null, line = null, leaving = false;
  function choose(next) {
    source = next;
    try { localStorage.setItem(SOURCE, source); } catch {}
    for (const name of ['archive', 'external', 'stored']) stats[name].clear();
    stats.errors = 0; retry.clear(); indexRetry = 0;
  }
  function controls() {
    const forget = document.querySelector('#readerInfo #forgetLocalFolder');
    if (!forget) return;
    if (!button) {
      button = document.createElement('button');
      button.type = 'button'; button.id = 'rd17Source';
      button.onclick = async () => {
        if (forget.disabled) return; // The folder is being checked.
        if (folder()) { choose('cloudflare'); await sources.forget(); return; } // Like «Usa archive.org», then Cloudflare.
        choose(cloudflare() ? 'archive' : 'cloudflare');
        dispatchEvent(new Event('cinefexsourcechange')); // The Reader's own way to show everything again.
      };
      forget.after(button);
      forget.addEventListener('click', () => { leaving = true; }, { capture: true }); // Only observed.
      line = document.querySelector('#readerInfo .folder-status');
      new MutationObserver(controls).observe(line, { childList: true, characterData: true, subtree: true });
      new MutationObserver(controls).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    }
    const local = folder(), set = (element, value) => { if (element.textContent !== value) element.textContent = value; };
    set(button, local ? (italian() ? 'Usa Cloudflare' : 'Use Cloudflare') : (italian() ? 'Utilizza ' : 'Use ') + (cloudflare() ? 'Archive.org' : 'Cloudflare'));
    if (!local && /^(Using|Utilizzo di) /.test(line.textContent)) set(line, (italian() ? 'Utilizzo di ' : 'Using ') + (cloudflare() ? 'Cloudflare' : 'Archive.org'));
    const panel = document.querySelector('#readerInfo .media-cache');
    if (panel) panel.hidden = !local && !cloudflare(); // The cache works with Cloudflare only.
  }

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
      : !cloudflare() ? `Prova archivio: in uso Archive.org (${stats.archive.size} immagini)`
      : `Prova archivio · Cloudflare: ${stats.external.size}${middle === undefined ? '' : ` (${(middle / 1000).toLocaleString('it-IT', { maximumFractionDigits: 2 })} s)`} · Cache: ${stats.stored.size} · Archive.org: ${stats.archive.size} · Errori: ${stats.errors}`;
  }
  const start = () => { show(); setTimeout(controls, 0); }; // The dialog is created on DOMContentLoaded.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true }); else start();
  files();

  // The production cache engine and its panel, unchanged, with their own database and preferences.
  window.CinefexRD17 = { cache, files, known: () => known, groups: () => groups, part, folder, cloudflare, controls };
  const here = new URL('.', document.currentScript.src), engine = new URL('../../assets/js/media-cache/', here);
  window.CinefexMediaCacheConfig = Object.freeze({ embedded: false, version: VERSION, catalogue: here.href, source: 'Cloudflare' });
  const style = document.createElement('link');
  style.rel = 'stylesheet'; style.href = new URL('../../assets/css/media-cache.css?v=' + VERSION, here).href;
  document.head.append(style);
  const scripts = [new URL('storage.js', engine), new URL('engine.js', engine), new URL('archive-cache.js', here), new URL('ui.js', engine)];
  if (/\/issues\/\d+\//.test(location.pathname)) scripts.push(new URL('page-bridge.js', engine));
  for (const url of scripts) {
    const script = document.createElement('script');
    script.async = false; script.src = url.href + '?v=' + VERSION;
    document.head.append(script);
  }
})();
