/* RD-15 in the RD-17 prototype: the section «Modalità offline» of the information dialog. On from the first visit. It does
   not depend on the local folder, on the source of the images or on the cache of images and videos, which it never touches. */
(() => {
  'use strict';
  const Core = window.CinefexOfflineCore, here = new URL('.', document.currentScript.src), base = new URL('../../', here).href, version = new URL(document.currentScript.src).search;
  const KEY = 'cinefex-rd17-offline', AGAIN = 60000, supported = 'serviceWorker' in navigator && 'caches' in window && !!window.crypto?.subtle;
  const on = () => { try { return localStorage.getItem(KEY) !== '0'; } catch { return true; } };
  const italian = () => { try { return localStorage.getItem('cinefex-language') === 'it'; } catch { return false; } }, t = (it, en) => italian() ? it : en;
  const digest = async bytes => [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(b => b.toString(16).padStart(2, '0')).join('');
  let state = supported ? 'checking' : 'unsupported', progress = null, control = null, timer = null, work = Promise.resolve(), complete = false, draw = () => {};
  const show = (next, value = null) => { state = next; progress = value; draw(); };
  const own = async () => (await navigator.serviceWorker.getRegistrations()).find(r => r.scope === base);

  // From the private archive when it is in use, otherwise from Archive.org.
  async function font(item) {
    const archive = window.CinefexRD17, file = archive && !archive.folder() && (await archive.files()).get(item.url);
    return file ? archive.part(file) : null;
  }
  async function start() {
    clearTimeout(timer);
    if (!on()) return;
    control = new AbortController();
    const { signal } = control;
    try {
      complete = await caches.has(Core.CACHE) && !!await Core.ready(await caches.open(Core.CACHE), base);
      show(complete ? 'ready' : 'preparing');
      await navigator.serviceWorker.register(base + 'rd17-offline-sw.js' + version, { scope: base, updateViaCache: 'none' });
      await navigator.serviceWorker.ready;
      const run = async () => {
        if (signal.aborted || !on()) return;
        const cache = await caches.open(Core.CACHE);
        await Core.prepare({ cache, base, fetch: (...args) => fetch(...args), digest, font, signal, progress: value => { if (value.done === value.total) complete = true; show(complete ? 'ready' : 'preparing', value); } });
        show('ready');
      };
      await (navigator.locks ? navigator.locks.request('cinefex-rd17-offline', { signal }, run) : run()); // One tab at a time.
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
    work = work.then(async () => { if (on()) return; await caches.delete(Core.CACHE); await (await own())?.unregister(); }).catch(() => {});
  }
  function toggle() {
    const value = !on();
    try { localStorage.setItem(KEY, value ? '1' : '0'); } catch { return; }
    if (value) { show('preparing'); again(); } else stop();
  }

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
        ready: t('Attiva. La home e i fascicoli 1, 12 e 132 si aprono anche senza internet. Immagini e video solo se già scaricati.', 'On. The home page and issues 1, 12 and 132 open without internet too. Images and videos only if already downloaded.'),
        waiting: t('In attesa della connessione. La preparazione riprende da sola.', 'Waiting for the connection. It goes on by itself.'),
        failed: t('Preparazione non riuscita. Riprova da sola tra un minuto.', 'Preparation failed. It tries again in a minute.'),
        full: t('Spazio insufficiente su questo dispositivo.', 'Not enough space on this device.'),
        off: t('Disattivata. Il Reader si apre solo con una connessione a internet.', 'Off. The Reader opens only with an internet connection.'),
        unsupported: t('Questo browser non supporta la modalità offline.', 'This browser does not support offline mode.'),
      }[state]);
      bar.hidden = !running;
      if (running) { bar.max = progress.total; bar.value = progress.done; bar.setAttribute('aria-label', t('Preparazione della modalità offline', 'Preparing offline mode')); }
      set(button, on() ? t('Disattiva modalità offline', 'Turn off offline mode') : t('Attiva modalità offline', 'Turn on offline mode'));
      button.disabled = !supported;
    };
    button.onclick = toggle;
    new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    new MutationObserver(draw).observe(document.querySelector('#readerInfo'), { attributes: true, attributeFilter: ['open'] });
    draw();
  }
  window.CinefexOffline = { on, settled: () => work };
  const ready = () => setTimeout(mount, 0); // The dialog is created on DOMContentLoaded.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready, { once: true }); else ready();
  if (!supported) return;
  addEventListener('storage', event => { if (event.key === KEY) { if (on()) { show('preparing'); again(); } else stop(); } });
  addEventListener('online', () => { if (state === 'waiting' || state === 'failed') again(); });
  if (!on()) { stop(); return; }
  // The page being opened comes first.
  const later = () => setTimeout(again, 2000);
  if (document.readyState === 'complete') later(); else addEventListener('load', later, { once: true });
})();
