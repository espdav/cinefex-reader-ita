/* RD-15: the section «Modalità offline» of the information dialog. On from the first visit, in the whole Reader. It does not
   depend on the local folder, on the source of the images or on the cache of images and videos, which it never touches.
   ENABLED=false is the central switch: it removes the Service Worker and the stored packs from the devices that have them. */
(() => {
  'use strict';
  const ENABLED = true;
  if (parent !== window && window.name === 'cinefex-session') return; // Inside session.html, which has the dialog.
  const script = new URL(document.currentScript.src), base = new URL('../../', script).href, version = script.search;
  // The Reader and the two prototypes have an offline mode each: turning one on or off changes nothing in the others. The
  // packs they have in common are stored once (offline-core.js).
  const query = new URLSearchParams(location.search), OWNER = ['rd17', 'rd20'].find(name => query.get(name + '-prototype') === '1') || '', TRIAL = !!OWNER, NAME = TRIAL ? `cinefex-${OWNER}-offline` : 'cinefex-offline';
  const KEY = NAME, NOW = NAME + '-now', CACHE = 'cinefex-offline-v1', AGAIN = 60000, supported = 'serviceWorker' in navigator && 'caches' in window && !!window.crypto?.subtle;
  const on = () => { try { return ENABLED && localStorage.getItem(KEY) !== '0'; } catch { return ENABLED; } };
  const italian = () => { try { return localStorage.getItem('cinefex-language') === 'it'; } catch { return false; } }, t = (it, en) => italian() ? it : en;
  const digest = async bytes => [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(b => b.toString(16).padStart(2, '0')).join('');
  let Core, state = supported ? 'checking' : 'unsupported', progress = null, control = null, timer = null, work = Promise.resolve(), complete = false, size = 0, draw = () => {};
  const listeners = new Set();
  const show = (next, value = null) => { state = next; progress = value; draw(); for (const listener of listeners) listener(); };
  const own = async () => (await navigator.serviceWorker.getRegistrations()).find(r => r.scope === base);

  const load = () => new Promise((done, failed) => {
    const el = document.createElement('script');
    el.src = new URL('offline-core.js' + version, script).href;
    el.onload = () => done(window.CinefexOfflineCore);
    el.onerror = () => failed(Object.assign(Error('offline-core.js'), { code: 'NETWORK' }));
    document.head.append(el);
  });
  // Mobile data or «data saver»: the first time it is the person who decides. Where the browser does not say, it goes on.
  const metered = () => !TRIAL && (navigator.connection?.type === 'cellular' || !!navigator.connection?.saveData); // The trial is a few MB.
  // «Scarica adesso» holds until the preparation ends, from one page to the next.
  const anyway = () => { try { return localStorage.getItem(NOW) === '1'; } catch { return false; } }, decide = now => { try { if (now) localStorage.setItem(NOW, '1'); else localStorage.removeItem(NOW); } catch {} };
  // In the prototypes, from the private archive when it is in use, otherwise from Archive.org.
  async function font(item) {
    const archive = window.CinefexRD17 || window.CinefexRD20, file = archive && !archive.folder() && (await archive.files()).get(item.url);
    return file ? archive.part(file) : null;
  }
  async function start() {
    clearTimeout(timer);
    if (!on()) return;
    control = new AbortController();
    const { signal } = control;
    try {
      Core ||= await load();
      const stored = await caches.has(CACHE) ? await Core.ready(await caches.open(CACHE), base, OWNER) : null;
      complete = !!stored?.complete; size = (stored?.packs || []).reduce((sum, pack) => sum + pack.size, 0);
      show(complete ? 'ready' : 'preparing');
      await navigator.serviceWorker.register(base + 'offline-sw.js' + version, { scope: base, updateViaCache: 'none' });
      await navigator.serviceWorker.ready;
      if (Core.recent(stored)) return;
      if (metered() && !anyway()) { if (!complete) show('metered'); return; }
      const run = async () => {
        if (signal.aborted || !on()) return;
        const cache = await caches.open(CACHE);
        await Core.prepare({ cache, base, fetch: (...args) => fetch(...args), digest, font, signal, owner: OWNER, progress: value => { size = value.total; if (value.done === value.total) complete = true; show(complete ? 'ready' : 'preparing', value); } });
        decide(false); show('ready');
      };
      await (navigator.locks ? navigator.locks.request('cinefex-offline', { signal }, run) : run()); // One tab at a time.
    } catch (error) {
      if (signal.aborted) return;
      const full = error.name === 'QuotaExceededError';
      // With a complete version on this device the Reader already works: the update waits without a word.
      show(complete ? 'ready' : full ? 'full' : error.code === 'NETWORK' ? 'waiting' : 'failed');
      timer = setTimeout(again, AGAIN);
    }
  }
  const again = () => { work = work.then(start); };
  function stop() {
    clearTimeout(timer); control?.abort(); complete = false; show('off');
    work = work.then(async () => {
      if (on()) return;
      Core ||= await load();
      const remove = async () => {
        // With the central switch off everything goes, otherwise what another mode needs stays.
        if (ENABLED && await caches.has(CACHE) && await Core.leave(await caches.open(CACHE), base, OWNER)) return;
        await caches.delete(CACHE); await (await own())?.unregister();
      };
      await (navigator.locks ? navigator.locks.request('cinefex-offline', remove) : remove());
    }).catch(() => {});
  }
  function set(value) {
    try { localStorage.setItem(KEY, value ? '1' : '0'); } catch { return; }
    if (value) { show('preparing'); again(); } else stop();
  }
  function now() { if (state === 'metered') { decide(true); show('preparing'); again(); } }
  function press() { if (state === 'metered') now(); else set(!on()); }

  function mount() {
    const view = document.querySelector('#readerInfo .view-preference');
    if (!view) return;
    const box = document.createElement('section');
    box.className = 'offline-mode';
    box.innerHTML = '<h3></h3><p class="offline-status" role="status" aria-live="polite"></p><progress hidden></progress><div class="offline-actions"><button type="button"></button></div>';
    // The same look as «File locali», with names of its own: other modules look for the first «folder-…» of the dialog.
    const style = document.createElement('style');
    style.textContent = '#readerInfo .offline-mode{border-top:1px solid var(--line);margin-top:24px;padding-top:22px}#readerInfo .offline-status{font-size:13px;color:var(--muted);overflow-wrap:anywhere;margin:16px 0 12px}#readerInfo .offline-mode progress{display:block;width:100%;height:4px;margin:0 0 18px;accent-color:var(--red,#a6382b)}#readerInfo .offline-actions button{font:13px Arial,sans-serif;padding:10px 13px;border:1px solid var(--line);border-radius:4px;color:var(--ink);background:transparent;cursor:pointer}';
    document.head.append(style);
    view.before(box);
    const [title, text, bar, button] = ['h3', 'p', 'progress', 'button'].map(name => box.querySelector(name)), set = (el, value) => { if (el.textContent !== value) el.textContent = value; };
    const mb = n => (n / 1e6).toLocaleString(italian() ? 'it-IT' : 'en-US', { maximumFractionDigits: 1 });
    draw = () => {
      const running = state === 'preparing' && progress;
      set(title, t('Modalità offline', 'Offline mode'));
      set(text, {
        checking: t('Controllo in corso…', 'Checking…'),
        preparing: running ? t(`Preparazione: ${mb(progress.done)} di ${mb(progress.total)} MB. Puoi continuare a leggere.`, `Preparing: ${mb(progress.done)} of ${mb(progress.total)} MB. You can go on reading.`) : t('Preparazione in corso. Puoi continuare a leggere.', 'Preparing. You can go on reading.'),
        ready: TRIAL ? t('Attiva solo in questa prova: la home e i fascicoli 1, 12 e 132 si aprono anche senza internet. Immagini e video solo se già scaricati.', 'On in this trial only: the home page and issues 1, 12 and 132 open without internet too. Images and videos only if already downloaded.') : t('Attiva. Tutto il Reader si apre anche senza internet: testi, ricerca e fascicoli. Immagini e video solo se già scaricati.', 'On. The whole Reader opens without internet too: texts, search and issues. Images and videos only if already downloaded.'),
        metered: t('In attesa del Wi-Fi: la preparazione scarica circa 55 MB. Puoi avviarla anche adesso.', 'Waiting for Wi-Fi: preparing downloads about 55 MB. You can also start it now.'),
        waiting: t('In attesa della connessione. La preparazione riprende da sola.', 'Waiting for the connection. It goes on by itself.'),
        failed: t('Preparazione non riuscita. Riprova da sola tra un minuto.', 'Preparation failed. It tries again in a minute.'),
        full: t('Spazio insufficiente su questo dispositivo.', 'Not enough space on this device.'),
        off: TRIAL ? t('Disattivata solo in questa prova: il Reader normale non cambia.', 'Off in this trial only: the normal Reader does not change.') : t('Disattivata. Il Reader si apre solo con una connessione a internet. I testi salvati sono stati eliminati.', 'Off. The Reader opens only with an internet connection. The saved texts have been removed.'),
        unsupported: t('Questo browser non supporta la modalità offline.', 'This browser does not support offline mode.'),
      }[state]);
      bar.hidden = !running;
      if (running) { bar.max = progress.total; bar.value = progress.done; bar.setAttribute('aria-label', t('Preparazione della modalità offline', 'Preparing offline mode')); }
      set(button, state === 'metered' ? t('Scarica adesso', 'Download now') : on() ? t('Disattiva modalità offline', 'Turn off offline mode') : t('Attiva modalità offline', 'Turn on offline mode'));
      button.disabled = !supported;
    };
    button.onclick = press;
    new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    new MutationObserver(draw).observe(document.querySelector('#readerInfo'), { attributes: true, attributeFilter: ['open'] });
    draw();
  }
  window.CinefexOffline = { on, set, now, status: () => ({ state, done: progress?.done || 0, total: progress?.total || 0, size }), subscribe: listener => listeners.add(listener), settled: () => work };
  const ready = () => { if (ENABLED) setTimeout(mount, 0); }; // The dialog is created on DOMContentLoaded.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready, { once: true }); else ready();
  if (!supported) return;
  addEventListener('storage', event => { if (event.key === KEY) { if (on()) { show('preparing'); again(); } else stop(); } });
  addEventListener('online', () => { if (state === 'waiting' || state === 'failed') again(); });
  navigator.connection?.addEventListener?.('change', () => { if (state === 'metered' && !metered()) again(); });
  caches.delete('cinefex-rd17-offline-v1').catch(() => {}); // Of the prototype, before this was in the whole Reader.
  if (!on()) { stop(); return; }
  // The page being opened comes first.
  const later = () => setTimeout(again, 2000);
  if (document.readyState === 'complete') later(); else addEventListener('load', later, { once: true });
})();
