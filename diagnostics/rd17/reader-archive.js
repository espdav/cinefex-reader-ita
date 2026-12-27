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
  const BASE = 'https://cinefex-reader-db.pages.dev/', SOURCE = 'cinefex-rd17-source', NAME = 'Cloudflare + Backblaze', VERSION = 'rd17-23', REOPEN = 'cinefex-rd17-reopen', TIMEOUT = 15000, PAUSE = 60000, SLOW = 2000, LIMIT = 25 * 1048576;
  const cache = { database: 'cinefex-rd17-private-v1', old: 'cinefex-rd17-prototype-v1' /* Neutral files. */, enabledKey: 'cinefex-rd17-cache-enabled' };
  const original = { image: sources.image, release: sources.releaseImage };
  const table = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xedb88320 : n >>> 1; return n >>> 0; });
  const crc32 = bytes => { let c = 0xffffffff; for (const b of bytes) c = table[(c ^ b) & 255] ^ c >>> 8; return (c ^ 0xffffffff) >>> 0; };
  const folder = () => { const s = sources.status(); return s.connected || s.needsPermission; };
  const italian = () => { try { return localStorage.getItem('cinefex-language') === 'it'; } catch { return false; } };
  let source = 'cloudflare';
  try { if (localStorage.getItem(SOURCE) === 'archive') source = 'archive'; } catch {}
  const cloudflare = () => source === 'cloudflare';
  // The code of the private archive, typed once on the page of the prototype. It is sent only to the archive, in the
  // address: a header would need a preflight, which background downloads may not support.
  let code = '', denied = false, outdated = false; // Outdated: the archive online still holds the neutral test files.
  try { code = localStorage.getItem('cinefex-rd17-code') || ''; } catch {}
  const address = path => BASE + path + (code ? '?k=' + encodeURIComponent(code) : '');
  // With Cloudflare the RD-13 production cache does not start on this page: its settings and files are not touched.
  // With Archive.org the page is the normal Reader, with its own cache and options.
  if (cloudflare()) window.CinefexRD13Context = Object.freeze({ ...cache, prototype: true });
  const fail = (message, code) => Object.assign(Error(message), { code });
  const stats = { archive: new Set(), external: new Set(), stored: new Set(), errors: 0, times: [] };

  // The limit is on silence, not on the whole download: a slow line may take longer.
  async function get(url, options, read, control = new AbortController()) {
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

  const films = []; // Filled once: who holds it sees the videos when the index arrives.
  // «Modalità offline»: a copy of the index, without the code, so that the images already stored are found without a network.
  const OFFLINE = 'cinefex-rd17-offline-v1', offline = () => { try { return 'caches' in window && localStorage.getItem('cinefex-rd17-offline') !== '0'; } catch { return false; } };
  const remember = data => { if (offline()) caches.open(OFFLINE).then(cache => cache.put(BASE + 'index.json', new Response(JSON.stringify(data)))).catch(() => {}); };
  const remembered = async () => { try { return offline() && await caches.has(OFFLINE) ? await (await (await caches.open(OFFLINE)).match(BASE + 'index.json'))?.json() || null : null; } catch { return null; } };
  // The stored files can be looked up / the cache accepts files. The page never waits more than a few seconds for the first.
  let opened, started;
  const storage = Promise.race([new Promise(done => { opened = done; }), new Promise(done => setTimeout(done, 5000))]), running = new Promise(done => { started = done; });
  const cacheOn = () => { try { return localStorage.getItem(cache.enabledKey) === '1'; } catch { return false; } };
  let index = null, indexRetry = 0, without = new Map(), known = new Map(), groups = [];
  const files = () => {
    if (index || Date.now() < indexRetry) return index || Promise.resolve(without);
    let settled = false;
    const online = get(address('index.json'), { cache: 'no-cache' }, r => r.json()).then(data => {
      settled = true;
      if (data.schemaVersion !== 1 || !data.private) throw fail('INDEX', 'OUTDATED');
      denied = outdated = false; remember(data);
      use(data);
      return index = Promise.resolve(known), known;
    }).catch(async error => { settled = true; denied = error.status === 403; outdated = error.code === 'OUTDATED'; stats.errors++;
      const copy = error.code === 'NETWORK' && await remembered();
      without = copy ? use(copy) : new Map();
      index = null; indexRetry = Date.now() + PAUSE; // Only now: whoever asks in the meantime waits for the copy too.
      return without;
    });
    // A network that is there but does not answer: after a moment the copy on this device is used.
    const copy = new Promise(done => setTimeout(async () => {
      const data = !settled && await remembered();
      if (data && !settled) done(use(data));
    }, navigator.onLine === false ? 0 : SLOW));
    return index = Promise.race([online, copy]);
  };
  function use(data) {
    groups = data.groups; films.splice(0, films.length, ...data.videos || []);
    return known = new Map(groups.flatMap(group => group.files.map(file => [file.url, { ...file, group }])));
  }

  // One request per page. In memory: the packs being downloaded and, for a few seconds, the last one received.
  const packs = new Map(), retry = new Map();
  let last = null, forget = null;
  function keep(page) {
    if (last && last !== page) packs.delete(last);
    last = page;
    clearTimeout(forget);
    forget = setTimeout(() => { packs.delete(last); last = null; }, 5000);
  }
  function pack(group, { fresh, signal } = {}) {
    if (signal?.aborted) return Promise.reject(new DOMException('Cancelled', 'AbortError'));
    let job = !fresh && packs.get(group.page);
    const waiting = !fresh && retry.get(group.page);
    if (!job && waiting && Date.now() < waiting.until) return Promise.reject(waiting.error);
    if (!job) {
      const size = group.files.reduce((n, f) => n + f.size, 0), start = performance.now(), control = new AbortController();
      if (size > LIMIT) return Promise.reject(fail('Pack too large', 'SIZE'));
      job = { users: 0, done: false, control };
      job.promise = get(address(group.page), fresh ? { cache: 'reload' } : {}, (response, alive) => body(response, size, alive), control).then(bytes => {
        job.done = true;
        stats.times.push(performance.now() - start);
        if (stats.times.length > 50) stats.times.shift();
        retry.delete(group.page);
        if (packs.get(group.page) === job) keep(group.page);
        return bytes;
      }, error => {
        if (packs.get(group.page) === job) packs.delete(group.page);
        if (!job.dropped) { retry.set(group.page, { until: Date.now() + PAUSE, error }); stats.errors++; }
        throw error;
      });
      job.promise.catch(() => {});
      packs.set(group.page, job);
    } else if (job.done) keep(group.page);
    // The cache can give a download up; it really stops only if no image on screen is waiting for it.
    job.users++;
    return new Promise((resolve, reject) => {
      const leave = () => { signal?.removeEventListener('abort', cancel); job.users--; };
      const cancel = () => {
        leave();
        if (!job.users && !job.done) { job.dropped = true; if (packs.get(group.page) === job) packs.delete(group.page); job.control.abort(); }
        reject(new DOMException('Cancelled', 'AbortError'));
      };
      signal?.addEventListener('abort', cancel, { once: true });
      job.promise.then(bytes => { if (!signal?.aborted) { leave(); resolve(bytes); } }, error => { if (!signal?.aborted) { leave(); reject(error); } });
    });
  }
  const part = async (file, options) => (await pack(file.group, options)).subarray(file.inside, file.inside + file.size);
  // Where an image comes from while Cloudflare is chosen: the stored copy, then the pack of its page.
  async function find(url) {
    const file = (await files()).get(url);
    if (!file) return null;
    if (cacheOn()) await storage; // Asked too early, a stored file would be downloaded again.
    const stored = await window.CinefexRD17Cache?.lookup(url, file);
    if (stored) return { blob: stored, from: 'stored' };
    try {
      const bytes = await part(file);
      keepAll(file);
      if (crc32(bytes) !== file.crc32) { stats.errors++; return null; }
      return { blob: new Blob([bytes], { type: /\.otf$/i.test(url) ? 'font/otf' : bytes[0] === 0x89 ? 'image/png' : 'image/jpeg' }), from: 'external' };
    } catch { return null; }
  }
  // What has just been downloaded is stored at once, with the rules and the queue of the cache: this file first, then
  // the others received with it.
  // The background download is not asked for pages that are arriving, or that arrived a moment ago and are being stored.
  const received = new Map(), arriving = url => { const group = known.get(url)?.group; return !!group && cacheOn() && (packs.has(group.page) || Date.now() - (received.get(group.page) || 0) < 30000); };
  const keepAll = file => received.set(file.group.page, Date.now()) && running.then(() => { for (const f of [file, ...file.group.files.filter(other => other.url !== file.url)]) window.CinefexRD17Cache?.seen(f.url, f); });
  function count(url, from) {
    for (const name of ['archive', 'external', 'stored']) stats[name][name === from ? 'add' : 'delete'](url);
    show();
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
    const found = await find(url);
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
  if (cloudflare()) {
    sources.image = image;
    sources.releaseImage = target => { drop(target); return original.release(target); };
  }
  // Folder or source changed: the original code has just updated every image through its own path.
  addEventListener('cinefexsourcechange', () => {
    const left = leaving && !folder();
    leaving = false;
    if (left && cloudflare()) { choose('archive'); return; } // «Usa archive.org» does what it says.
    controls(); show();
    if (cloudflare() && !folder()) for (const target of document.querySelectorAll('img[data-reader-src]')) image(target, target.dataset.readerSrc);
  });

  // Images and fonts requested by the original pages. Capture: answers before the original listener.
  if (cloudflare()) addEventListener('message', async event => {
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
        const found = await find(url);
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
  // Each source has its own cache and catalogue: the page starts again with the other one, with this dialog open.
  // Transfers in progress stop; a global download waits for «Riprendi».
  async function choose(next) {
    if (next === source) return;
    await Promise.race([window.CinefexRD17Cache?.leave(), new Promise(done => setTimeout(done, 3000))]).catch(() => {});
    try { localStorage.setItem(SOURCE, next); sessionStorage.setItem(REOPEN, '1'); } catch { return; }
    location.reload();
  }
  function controls() {
    const forgetFolder = document.querySelector('#readerInfo #forgetLocalFolder');
    if (!forgetFolder) return;
    if (!button) {
      button = document.createElement('button');
      button.type = 'button'; button.id = 'rd17Source';
      button.onclick = async () => {
        if (forgetFolder.disabled) return; // The folder is being checked.
        if (folder()) { await sources.forget(); choose('cloudflare'); } else choose(cloudflare() ? 'archive' : 'cloudflare'); // First like «Usa archive.org».
      };
      forgetFolder.after(button);
      forgetFolder.addEventListener('click', () => { leaving = true; }, { capture: true }); // Only observed.
      line = document.querySelector('#readerInfo .folder-status');
      new MutationObserver(controls).observe(line, { childList: true, characterData: true, subtree: true });
      new MutationObserver(controls).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
      try { if (sessionStorage.getItem(REOPEN)) { sessionStorage.removeItem(REOPEN); window.CinefexInfo?.open(); } } catch {}
    }
    const local = folder(), set = (element, value) => { if (element.textContent !== value) element.textContent = value; };
    set(button, local ? (italian() ? 'Usa ' : 'Use ') + NAME : (italian() ? 'Utilizza ' : 'Use ') + (cloudflare() ? 'Archive.org' : NAME));
    if (!local && /^(Using|Utilizzo di) /.test(line.textContent)) set(line, cloudflare() ? (italian() ? 'Utilizzo di ' : 'Using ') + NAME + '.' : italian() ? 'Utilizzo di Archive.org. Pre-caching non disponibile.' : 'Using Archive.org. Pre-caching unavailable.');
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
      : !cloudflare() ? 'Prova archivio: in uso Archive.org'
      : denied ? 'Archivio privato: codice mancante o errato. In uso Archive.org'
      : outdated ? 'Archivio da aggiornare: su Cloudflare ci sono ancora i file di prova. In uso Archive.org'
      : `Prova archivio · Cloudflare: ${stats.external.size}${middle === undefined ? '' : ` (${(middle / 1000).toLocaleString('it-IT', { maximumFractionDigits: 2 })} s)`} · Cache: ${stats.stored.size} · Archive.org: ${stats.archive.size} · Errori: ${stats.errors}`;
  }
  const start = () => { show(); setTimeout(controls, 0); }; // The dialog is created on DOMContentLoaded.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true }); else start();

  // With Cloudflare: the production cache engine and its panel, with their own database and preferences.
  // With Archive.org the page loads them by itself, as in the normal Reader; here only the sub-option is explained.
  const here = new URL('.', document.currentScript.src), scriptAt = (name, from) => new URL(name, from || here);
  const load = urls => { for (const url of urls) { const script = document.createElement('script'); script.async = false; script.src = url.href + '?v=' + VERSION; document.head.append(script); } };
  load([scriptAt('offline-core.js'), scriptAt('offline.js')]);
  if (!cloudflare()) {
    addEventListener('cinefexmediacacheready', () => window.CinefexRD17Precache?.mount({ control: null, supported: false, blocked: folder, italian }), { once: true });
    load([scriptAt('precache-core.js'), scriptAt('precache.js')]);
    return;
  }
  files();
  window.CinefexRD17 = { opened, started, arriving, address, code: () => code, denied: () => denied, outdated: () => outdated, cache, files, known: () => known, groups: () => groups, videos: () => films, part, folder, italian };
  const engine = new URL('../../assets/js/media-cache/', here);
  window.CinefexMediaCacheConfig = Object.freeze({ embedded: false, version: VERSION, catalogue: here.href, source: 'Cloudflare' });
  const style = document.createElement('link');
  style.rel = 'stylesheet'; style.href = new URL('../../assets/css/media-cache.css?v=' + VERSION, here).href;
  document.head.append(style);
  const scripts = [scriptAt('storage.js', engine), scriptAt('engine.js', engine), scriptAt('precache-core.js'), scriptAt('precache.js'), scriptAt('video-store.js'), scriptAt('video-cache.js'), scriptAt('archive-cache.js'), scriptAt('ui.js', engine)];
  if (/\/issues\/\d+\//.test(location.pathname)) scripts.push(scriptAt('page-bridge.js', engine));
  if (/\/issues\/132\//.test(location.pathname)) scripts.push(scriptAt('video-source.js'));
  load(scripts);
})();
