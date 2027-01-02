/* RD-13 production cache: starts the engine and draws «Spazio di archiviazione». File locali is only observed. */
(() => {
  'use strict';
  const context = window.CinefexRD13Context, config = window.CinefexMediaCacheConfig, sources = window.CinefexSources;
  const Storage = window.CinefexMediaCacheStorage, Engine = window.CinefexMediaCacheEngine;
  if (!context || !config || !sources || !Storage || !Engine) return;
  const ORIGIN = config.source || 'Archive.org';
  const DIAGNOSTICS = 'cinefex-media-cache-showDiagnostics' /* The same with either source. */;
  const NAVIGATION = Engine.PREFIX + 'navigation';
  const italian = () => { try { return localStorage.getItem('cinefex-language') === 'it'; } catch { return false; } };
  const t = (it, en) => italian() ? it : en;

  const memory = new Map();
  const prefs = {
    get(key) { if (memory.has(key)) return memory.get(key); try { return localStorage.getItem(key); } catch { return null; } },
    set(key, value) { try { localStorage.setItem(key, value); memory.delete(key); } catch { memory.set(key, value); } },
  };
  // Resumes the global download only across a navigation of this same tab, not after a reload, close or crash.
  function takeNavigation() {
    try {
      const saved = JSON.parse(sessionStorage.getItem(NAVIGATION) || 'null');
      sessionStorage.removeItem(NAVIGATION);
      const reload = performance.getEntriesByType?.('navigation')[0]?.type === 'reload';
      if (saved && Date.now() - saved.at < 30000) return { owner: saved.owner, resumed: !reload };
    } catch {}
    return { owner: crypto.randomUUID?.() || 'tab-' + Math.random().toString(36).slice(2), resumed: false };
  }

  const errors = {
    NETWORK: ['Problema di rete. Il download riprova da solo.', 'Network problem. The download retries by itself.'],
    HTTP: [`Una risorsa non è disponibile su ${ORIGIN}`, `A file is unavailable on ${ORIGIN}`],
    OPAQUE: ['Risposta non verificabile', 'Response cannot be verified'],
    MIME: ['Formato della risorsa non valido', 'Invalid file format'],
    SIZE: ['Dimensione ricevuta non conforme', 'Received size does not match'],
    CRC: ['Verifica di integrità non superata', 'Integrity check failed'],
    STREAM: ['Trasferimento progressivo non disponibile', 'Progressive transfer unavailable'],
    QUOTA: ['Spazio di archiviazione insufficiente', 'Not enough storage space'],
    DB: ['Archivio cache non disponibile', 'Cache storage unavailable'],
    CATALOGUE: ['Elenco delle risorse non disponibile', 'File list unavailable'],
    BUSY: ['Un’altra scheda sta usando la cache. Attendi qualche secondo e riprova.', 'Another tab is using the cache. Wait a few seconds, then try again.'],
  };

  function mount(engine) {
    const dialog = document.querySelector('#readerInfo'), files = dialog?.querySelector('.local-files');
    if (!files) return;
    const box = document.createElement('section');
    box.className = 'media-cache';
    box.innerHTML = `<h3 data-t="title"></h3>
      <div class="mc-line"><span data-t="storage"></span><strong data-v="storage"></strong></div><div class="mc-meter"><span data-w="storage"></span></div>
      <div class="mc-budget"><div class="mc-budget-head"><label for="mcBudget" data-t="limit"></label><strong class="mc-budget-value"><input id="mcBudget" type="number" min="1" max="8" step="1"><span>GB</span></strong></div>
        <input type="range" min="1" max="8" step="1"><div class="mc-ends"><span>1 GB</span><span>8 GB</span></div></div>
      <section class="mc-status" role="status" hidden><strong data-v="statusTitle"></strong><p data-v="statusText"></p></section>
      <p class="mc-note" data-t="localNote" hidden></p>
      <div class="mc-option"><label class="mc-toggle"><span data-t="covers"></span><input type="checkbox" data-c="covers"></label><p class="mc-note" data-v="covers"></p></div>
      <div class="mc-option"><label class="mc-toggle"><span data-t="prefetch"></span><input type="checkbox" data-c="prefetch"></label></div>
      <div class="mc-option"><label class="mc-toggle"><span data-t="global"></span><input type="checkbox" data-c="global"></label>
        <div class="mc-detail" data-d="global"><p class="mc-note" data-v="progress"></p><button type="button" data-b="run"></button></div></div>
      <div class="mc-option"><label class="mc-toggle"><span data-t="diagnostics"></span><input type="checkbox" data-c="diagnostics"></label>
        <div class="mc-detail" data-d="diagnostics"><p class="mc-note" data-v="page"></p><p class="mc-note" data-v="speed"></p><table></table></div></div>
      <div class="mc-line mc-total"><span data-t="downloaded"></span><strong data-v="count"></strong></div><div class="mc-meter"><span data-w="count"></span></div>
      <button type="button" class="mc-clear" data-b="clear" data-t="clear"></button>`;
    files.insertAdjacentElement('afterend', box);
    const find = (kind, name) => box.querySelector(`[data-${kind}="${name}"]`);
    const text = (name, value) => { const el = find('v', name); if (el.textContent !== value) el.textContent = value; };
    const number = box.querySelector('input[type=number]'), range = box.querySelector('input[type=range]'), status = box.querySelector('.mc-status');
    let diagnostics = prefs.get(DIAGNOSTICS) === '1', usage = null, total = 0, scheduled = false, timer = null;
    let listing = false, listFailed = false;

    function labels() {
      const words = {
        title: t('Spazio di archiviazione', 'Storage'), storage: t('Archiviazione utilizzata dal sito', 'Storage used by this site'),
        localNote: t('La cartella locale ha la precedenza. La cache resta conservata ma non viene consultata né aggiornata.', 'The local folder takes priority. The cache is kept but is not checked or updated.'),
        covers: t('Precaricamento copertine', 'Preload covers'), prefetch: t('Precaricamento dei fascicoli visitati', 'Prefetch visited issues'),
        global: t('Download globale del catalogo', 'Download the whole catalogue'), limit: t('Limite download', 'Download limit'),
        diagnostics: t('Diagnostica download', 'Download diagnostics'), downloaded: t('Risorse già scaricate', 'Files already downloaded'), clear: t('Cancella cache', 'Clear cache'),
      };
      for (const el of box.querySelectorAll('[data-t]')) if (el.textContent !== words[el.dataset.t]) el.textContent = words[el.dataset.t];
      range.setAttribute('aria-label', words.limit);
    }
    function render() {
      scheduled = false;
      if (!dialog.open) return;
      labels();
      const s = engine.snapshot(), locale = italian() ? 'it-IT' : 'en-US', count = n => n.toLocaleString(locale);
      const blocked = s.folder.blocked;
      for (const name of ['covers', 'prefetch', 'global']) { const input = find('c', name); input.checked = s[name]; input.disabled = blocked || !s.ready || s.clearing; }
      find('t', 'localNote').hidden = !blocked;
      status.hidden = !(s.error || s.clearing || s.folder.connected);
      status.classList.toggle('error', !!s.error);
      const message = s.error && errors[s.error.code];
      text('statusTitle', s.error ? t('Si è verificato un problema', 'A problem occurred') : s.clearing ? t('Cancellazione in corso', 'Clearing cache') : t('Cartella collegata', 'Local folder connected'));
      text('statusText', s.error ? (message ? message[italian() ? 0 : 1] : s.error.code) : s.clearing ? t('Attendi qualche secondo.', 'Please wait a few seconds.') : t('I file locali sono pronti. I download automatici sono disattivati.', 'Local files are ready. Automatic downloads are disabled.'));
      find('v', 'covers').hidden = !s.covers || blocked;
      text('covers', s.coversTotal
        ? `${count(s.coversDone)}/${count(s.coversTotal)} ${t('copertine scaricate', 'covers downloaded')} (${Math.round(s.coversBytes / 1e6)} MB)${s.coversLimited && s.coversDone < s.coversTotal ? t(' · spazio esaurito', ' · no space left') : ''}`
        : listFailed ? t('Elenco non disponibile: riprova più tardi', 'List unavailable: try again later') : t('Lettura dell’elenco…', 'Reading the list…'));
      if (s.covers && !blocked && !s.coversTotal && !listing) {
        listing = true;
        engine.listCovers().then(() => { listFailed = false; }, () => { listFailed = true; draw(); }).finally(() => setTimeout(() => { listing = false; draw(); }, listFailed ? 15000 : 0));
      }
      find('d', 'global').hidden = !s.global || blocked;
      number.disabled = range.disabled = blocked || !s.ready || s.clearing;
      if (document.activeElement !== number) number.value = s.budget;
      if (document.activeElement !== range) range.value = s.budget;
      const running = s.globalState === 'running', done = s.globalState === 'completed';
      text('progress', (s.globalState === 'paused' && s.limit ? (s.limit === 'browser' ? t('Spazio del browser esaurito: catalogo in pausa', 'Browser storage full: catalogue paused') : t('Limite raggiunto: catalogo in pausa', 'Limit reached: catalogue paused')) : running ? t('Download in corso', 'Download in progress') : done ? t('Download completato', 'Download complete') : s.globalState === 'paused' ? t('Download in pausa', 'Download paused') : t('Download non avviato', 'Download not started')) + (s.skipped ? ` · ${count(s.skipped)} ${s.skipped === 1 ? t('file non disponibile, saltato', 'file unavailable, skipped') : t('file non disponibili, saltati', 'files unavailable, skipped')}` : ''));
      const run = find('b', 'run');
      run.hidden = done;
      run.textContent = running ? t('Pausa', 'Pause') : s.globalState === 'paused' ? t('Riprendi', 'Resume') : t('Avvia', 'Start');
      text('count', `${count(s.completed)}${total ? ' / ' + count(total) : ''} ${t('risorse', 'resources')}`);
      find('w', 'count').style.width = total ? Math.min(100, s.completed / total * 100) + '%' : '0';
      text('storage', usage ? `${(usage.usage / engine.GB).toFixed(2)} GB / ${(usage.quota / engine.GB).toFixed(2)} GB` : t('Non disponibile', 'Unavailable'));
      find('w', 'storage').style.width = usage ? Math.min(100, usage.usage / usage.quota * 100) + '%' : '0';
      find('b', 'clear').disabled = s.clearing || !s.ready;
      find('c', 'diagnostics').checked = diagnostics;
      find('d', 'diagnostics').hidden = !diagnostics;
      if (diagnostics) drawDiagnostics(s, count);
    }
    function drawDiagnostics(s, count) {
      text('page', s.page.total ? `${t('Pagina corrente', 'Current page')}: ${s.page.total} ${t('immagini', 'images')} · ${s.page.verified} ${t('in cache', 'cached')} · ${s.page.queued} ${t('in coda', 'queued')}` : t('Nessuna immagine della pagina corrente individuata.', 'No current-page images detected.'));
      const mean = source => source.files ? `${Math.round(source.ms / source.files)} ms (${count(source.files)})` : '–';
      text('speed', `${t('Tempo medio per file in questa sessione', 'Average time per file in this session')}: ${ORIGIN} ${mean(s.speed.remote)} · cache ${mean(s.speed.cache)}`);
      const rows = { cached: t('Già in cache', 'Already cached'), transfers: t('Avviati', 'Started'), shared: t('Condivisi', 'Shared'), completed: t('Verificati', 'Verified'), aborted: t('Interrotti', 'Interrupted'), failed: t('Errori', 'Errors'), bytes: 'MB' };
      const heads = { reader: 'Reader', prefetch: t('Fascicoli', 'Prefetch'), covers: t('Copertine', 'Covers'), global: t('Globale', 'Global'), videos: t('Video', 'Videos') /* Prototype RD-17 only. */ };
      const cell = (tag, value) => { const el = document.createElement(tag); el.textContent = value; return el; };
      const line = cells => { const tr = document.createElement('tr'); tr.append(...cells); return tr; };
      box.querySelector('table').replaceChildren(line([cell('th', ''), ...Engine.CATEGORIES.map(lane => cell('th', heads[lane]))]),
        ...Engine.EVENTS.map(event => line([cell('th', rows[event]), ...Engine.CATEGORIES.map(lane => cell('td', event === 'bytes' ? (s.metrics[lane].bytes / 1e6).toFixed(1) : count(s.metrics[lane][event])))])));
    }
    // The engine can change many times per second: one redraw per 200 ms, and none while the dialog is closed.
    const draw = () => { if (!scheduled && dialog.open) { scheduled = true; setTimeout(render, 200); } };
    async function measure() {
      try { const e = await navigator.storage.estimate(); usage = Number.isFinite(e.usage) && e.quota > 0 ? e : null; } catch { usage = null; }
      draw();
    }
    engine.subscribe(draw);
    let asked = 0;
    function askTotal() {
      if (total || Date.now() - asked < 15000) return; // The list may be unavailable for a while: ask again.
      asked = Date.now();
      engine.total().then(value => { total = value; draw(); }, () => {});
    }
    function opened() {
      clearInterval(timer);
      if (!dialog.open) return;
      render();
      measure();
      engine.refresh();
      asked = 0; askTotal();
      timer = setInterval(() => { engine.refresh(); askTotal(); }, 2000); // Progress made by another tab.
    }
    new MutationObserver(opened).observe(dialog, { attributes: true, attributeFilter: ['open'] });
    opened(); // The page may have opened it before the cache was ready, as after a change of source.

    find('c', 'covers').onchange = e => engine.setCovers(e.target.checked);
    find('c', 'prefetch').onchange = e => engine.setPrefetch(e.target.checked);
    find('c', 'global').onchange = e => engine.setGlobal(e.target.checked);
    find('c', 'diagnostics').onchange = e => { diagnostics = e.target.checked; prefs.set(DIAGNOSTICS, diagnostics ? '1' : '0'); render(); };
    find('b', 'run').onclick = () => { if (engine.snapshot().globalState === 'running') engine.pause(); else engine.resume(); };
    range.oninput = () => { number.value = range.value; };
    range.onchange = () => engine.setBudget(range.value);
    number.onchange = () => { engine.setBudget(number.value); number.value = range.value = engine.snapshot().budget; };
    find('b', 'clear').onclick = async () => {
      if (!confirm(t('Saranno eliminate tutte le risorse già scaricate, se presenti, insieme ai dati della cache. La cartella locale e i suoi file non verranno modificati.', 'All downloaded files, if any, and cache data will be deleted. Your local folder and its files will not be changed.'))) return;
      await engine.clear();
      measure();
    };
  }

  function watchFolder(engine) {
    const dialog = document.querySelector('#readerInfo');
    if (!dialog) return;
    // Stops transfers as soon as a folder is being chosen; the buttons and their handlers are untouched.
    for (const id of ['chooseLocalFolder', 'refreshLocalFolder']) dialog.querySelector('#' + id)?.addEventListener('click', () => engine.folderChanged(true), { capture: true });
    const actions = dialog.querySelector('.folder-actions');
    if (actions) new MutationObserver(() => {
      if ([...actions.querySelectorAll('button')].every(button => !button.disabled)) engine.folderChanged(false);
    }).observe(actions, { subtree: true, attributes: true, attributeFilter: ['disabled'] });
  }

  async function boot() {
    const { owner, resumed } = takeNavigation();
    await sources.ready;
    const store = Storage.create(await Storage.open(context.database));
    const engine = Engine.createEngine({
      store, prefs, owner,
      folderStatus: () => sources.status(),
      setLookup(active) { try { if (active) localStorage.setItem(context.enabledKey, '1'); else localStorage.removeItem(context.enabledKey); } catch {} },
      estimate: async () => { try { return await navigator.storage.estimate(); } catch { return null; } },
      idle: work => typeof requestIdleCallback === 'function' ? requestIdleCallback(work, { timeout: 5000 }) : setTimeout(work, 500),
      async loadJSON(file) {
        let response;
        try { response = await fetch(new URL(file + '?v=' + config.version, config.catalogue)); } catch (error) { throw Storage.fail(error.message, 'NETWORK'); }
        if (!response.ok) throw Storage.fail(`${file}: HTTP ${response.status}`, response.status >= 500 ? 'NETWORK' : 'CATALOGUE');
        return response.json();
      },
    });
    addEventListener('storage', event => engine.sync(event.key));
    addEventListener('online', engine.retryNow);
    addEventListener('cinefexsourcechange', () => engine.folderChanged(false));
    addEventListener('cinefexfolderstatus', () => engine.folderChanged(false));
    addEventListener('pagehide', () => {
      try { sessionStorage.setItem(NAVIGATION, JSON.stringify({ owner, at: Date.now() })); } catch {}
      // A folder picked without persistent access belongs to this tab only.
      if (!sources.persistent && sources.status().connected) prefs.set(Engine.PREFIX + 'folder', '0');
      engine.suspend();
    });
    addEventListener('pageshow', event => { if (event.persisted) engine.wake(); });
    engine.folderChanged(false);
    await engine.start({ resumed });
    // The dialog is created by reader-info.js on DOMContentLoaded.
    if (!document.querySelector('#readerInfo') && document.readyState !== 'complete') await new Promise(resolve => {
      document.addEventListener('DOMContentLoaded', () => setTimeout(resolve, 0), { once: true });
      addEventListener('load', resolve, { once: true });
    });
    watchFolder(engine);
    if (window.CinefexRD20Panel) window.CinefexRD20Panel.mount(engine, { origin: ORIGIN }); else mount(engine); // The prototype RD-20 has a panel of its own.
    window.CinefexMediaCache = engine;
    dispatchEvent(new Event('cinefexmediacacheready'));
  }
  // Any failure here leaves the Reader on its original Archive.org path.
  boot().catch(error => { try { localStorage.removeItem(context.enabledKey); } catch {} console.warn('Media cache unavailable:', error); });
})();
