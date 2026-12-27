/* RD-17 prototype, «Pre-caching»: hands packs to the browser, which goes on downloading with the Reader closed. */
(function (root, factory) {
  const api = factory(typeof module === 'object' && module.exports ? require('./precache-core.js') : root.CinefexRD17PrecacheCore);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.CinefexRD17Precache = api;
})(typeof globalThis === 'undefined' ? this : globalThis, Core => {
  'use strict';
  const { RESERVE } = Core, WAIT = 60000, POLL = 2000, STILL = 15000;

  // `wanted`: what the other options ask for now, { covers, prefetch, issue, global }; nothing while this one is off.
  // `blocked`: the local folder is in use. `ids`: which of the two groups this is. `other`: the plan of the other group.
  // `queued`: the browser is working on the other group, so this one is not still, it waits for its turn.
  function create(deps) {
    const { ID, PLAN, STATE } = deps.ids || Core;
    const { records, store, groups, option, address, wanted, blocked, budget, from, changed = () => {}, clock = Date.now } = deps;
    const later = deps.setTimeout || setTimeout, cancelLater = deps.clearTimeout || clearTimeout, lock = deps.lock || (work => work());
    let active = new Set(), registration = null, queue = Promise.resolve(), timer = null, orphan = 0, asked = null, stopped = false, held = false, gathering = null, job = null;
    const want = () => held ? {} : wanted(), idle = w => !w.covers && !w.prefetch && !w.global && !w.videos && !w.catalogue;
    let status = { state: 'idle', done: 0, total: 0 };
    const show = next => { status = { done: 0, total: 0, ...next }; changed(); };
    const again = ms => { cancelLater(timer); if (!stopped) timer = later(() => apply(), ms); };
    function release() { const had = active.size; active = new Set(); registration = null; orphan = 0; if (had) deps.released?.(); }
    const current = async manager => registration || await manager?.get(ID).catch(() => null) || null;

    // Drops everything: with the plan gone the Service Worker stores nothing more.
    async function withdraw() {
      cancelLater(timer);
      await records.remove(PLAN);
      await (await current(await deps.manager(false).catch(() => null)))?.abort?.().catch(() => {});
      release();
    }
    // True when the browser has finished but nobody has stored the files for a while: the plan was lost with a crash.
    function lost(plan) { orphan ||= clock(); return clock() - Math.max(orphan, plan.saving || 0) > WAIT; }

    // What has already arrived is kept; the Service Worker removes the plan when it has stored it.
    async function halt(plan, running) {
      if (!plan.stop) await records.edit(PLAN, plan.at, p => ({ ...p, stop: true }));
      if (running) await running.abort().catch(() => {});
      registration = null;
      show({ state: 'stopping' }); again(POLL);
    }

    // With the Reader open the files are stored as they arrive. It works beside the queue, which stays free for the options.
    function gather(plan, running) {
      if (!deps.gather || gathering) return;
      if (job?.at !== plan.at) job = { at: plan.at };
      const mine = job; let told = 0;
      const tell = () => { told = clock(); deps.gathered?.(); };
      gathering = deps.gather({ registration: running, job: mine, going: () => !stopped && !blocked() && job === mine && active.size > 0 && !running.result, saved: () => { mine.news = true; if (clock() - told >= 1000) { mine.news = false; tell(); } } })
        .catch(() => {}).finally(() => { gathering = null; if (mine.news) { mine.news = false; tell(); } });
    }

    // The browser can accept a download and then stay still, for half a minute or for ever. The other options do not
    // wait for it: they download by themselves, and it keeps its files for when the Reader is closed.
    const online = deps.online || (() => typeof navigator === 'undefined' || navigator.onLine !== false);
    async function still(plan, running) {
      const bytes = running?.downloaded || 0;
      if (plan.seen?.bytes === bytes && online() && !deps.queued?.()) return clock() - plan.seen.at >= STILL;
      await records.edit(PLAN, plan.at, p => ({ ...p, seen: { bytes, at: clock() } }));
      return false;
    }
    const stored = async plan => { const urls = plan.packs.flatMap(p => p.video ? [p.video.url] : p.files.map(f => f.url)); return (await store.present(urls)).size === urls.length; };

    async function rest() {
      const plan = await records.get(PLAN);
      if (blocked()) { if (plan) await withdraw(); release(); show({ state: 'blocked' }); return; }
      const manager = await deps.manager(false).catch(() => null), running = await current(manager);
      if (plan && manager && !(!running && lost(plan))) return halt(plan, running);
      if (plan) await records.edit(PLAN, plan.at, () => null);
      release();
      if (!option.get()) await deps.remove?.().catch(() => {});
      if (status.state !== 'cancelled') show({ state: 'idle' });
    }

    async function step() {
      cancelLater(timer);
      const last = await records.get(STATE);
      if (last?.result === 'aborted') { // Stopped from the browser's own controls: this option goes off, the catalogue waits.
        await records.remove(STATE);
        option.set(false); show({ state: 'cancelled' }); deps.pause();
        return rest();
      }
      if (blocked() || idle(want())) return rest();
      const manager = await deps.manager(true);
      let plan = await records.get(PLAN);
      const running = await manager.get(ID).catch(() => null);
      if (plan) {
        if (running && !running.result) { registration = running; orphan = 0; } else if (lost(plan)) {
          await records.edit(PLAN, plan.at, () => null);
          await running?.abort?.().catch(() => {});
          plan = null;
        }
        if (plan) {
          active = new Set(plan.packs.map(p => p.page));
          // Paused or turned off: the group is made again without the files that nobody asks for any more.
          if (plan.stop || plan.packs.some(p => !Core.keeps(p, want()))) return halt(plan, running);
          if (running && !running.result && await still(plan, running)) {
            if (await stored(plan)) return halt(plan, running); // Everything has been downloaded meanwhile.
            release(); show({ state: 'slow', done: running.downloaded || 0, total: plan.bytes }); again(POLL * 2);
            return;
          }
          // The browser has finished: the files are being checked and copied into the cache.
          show({ state: 'running', done: running?.downloaded || 0, total: plan.bytes, saving: !running || !!running.result }); again(POLL);
          if (running && !running.result) gather(plan, running);
          return;
        }
      } else if (running && !running.result) await running.abort().catch(() => {}); // Nobody would store its files.
      release();
      if (last?.result === 'failed') {
        const left = last.at + Math.min(3600000, WAIT * 2 ** (last.tries - 1)) - clock();
        if (left > 0) { show({ state: 'waiting' }); again(Math.min(left, WAIT)); return; }
      }
      const list = groups(), files = list.flatMap(g => g.files.map(f => f.url));
      if (!files.length) { show({ state: deps.trouble?.() || 'waiting' }); again(WAIT); return; }
      // Free space only, and twice the size: the browser keeps its download until the files have been copied.
      const space = await deps.estimate().catch(() => null), other = await deps.other?.();
      const room = Number.isFinite(space?.quota) && Number.isFinite(space?.usage) ? (space.quota - space.usage - RESERVE) / 2 - (other?.bytes || 0) : Infinity;
      const skip = last?.failed || [], asked = { ...want() };
      if ((asked.videos || asked.catalogue) && !deps.videosReady()) asked.videos = asked.catalogue = false; // The archive has just refused: later.
      const videoFree = asked.videos || asked.catalogue ? await deps.videoFree(asked.videos ? asked.issue : 0) : 0; // Only the open issue replaces older videos.
      const next = Core.choose({ groups: list, want: asked, from: from(), stored: new Set([...await store.present(files), ...files.filter(url => deps.arriving?.(url))]), skip: [...skip, ...(other?.packs || []).map(p => p.page)], room, videoFree, free: budget() - (await store.progress()).bytes });
      // What is left (too little space, unavailable files, or nothing) is up to the options themselves.
      if (!next.packs.length) { show({ state: 'foreground' }); again(WAIT); return; }
      if (blocked() || next.packs.some(p => !Core.keeps(p, want()))) { again(0); return; } // Changed while reading.
      // The addresses of the videos are made one by one. If the archive refuses, the images go on without them.
      const urls = [];
      for (const pack of next.packs) {
        try { urls.push(pack.video ? await deps.link(pack.video) : address(pack.page)); } catch (error) { deps.linkFailed?.(error); again(0); return; }
      }
      plan = { key: PLAN, at: clock(), packs: next.packs, bytes: next.bytes, skip, budget: budget(), generation: await store.generation(), tries: last?.tries || 0 };
      await records.put(plan);
      try {
        registration = await manager.fetch(ID, urls, { title: deps.title || 'Cinefex Reader', downloadTotal: next.bytes });
      } catch (error) {
        await records.edit(PLAN, plan.at, () => null);
        if (error.name !== 'QuotaExceededError') await records.put({ key: STATE, at: clock(), result: 'failed', failed: skip, tries: plan.tries + 1 });
        release(); show({ state: 'waiting' }); again(WAIT);
        return;
      }
      active = new Set(next.packs.map(p => p.page));
      deps.taken?.();
      show({ state: 'running', total: next.bytes }); again(POLL);
    }
    const run = work => queue = queue.then(() => lock(work)).catch(error => { release(); show({ state: 'error', detail: error.message }); again(WAIT); });
    const apply = () => run(step);
    return {
      apply,
      status: () => status,
      // The global download waits while the browser is working; the other options only leave it the files it has.
      deferred: (page, lane) => active.size > 0 && lane !== 'reader' && lane !== 'seen' && ((lane === 'global' && !deps.aside) || active.has(page)),
      // Called at every change of the engine: acts only when the answer is different.
      check() { const w = want(), now = [!!w.covers, w.prefetch ? w.issue : 0, !!w.global, !!w.videos, !!w.catalogue, blocked()].join(); if (now !== asked) { asked = now; apply(); } },
      // The page is about to use the other source: nothing goes on in the background, whatever option is on.
      hold() { held = true; asked = null; this.check(); return queue; },
      set(value) { option.set(value); status = { ...status, state: 'idle' }; if (value) run(() => records.remove(STATE)); asked = null; this.check(); return queue; },
      forgetFailures: () => run(() => records.remove(STATE)),
      setBudget: () => run(async () => { const plan = await records.get(PLAN); if (plan) await records.edit(PLAN, plan.at, p => ({ ...p, budget: budget() })); }),
      withdraw: () => run(withdraw),
      settled: () => queue,
      stop() { stopped = true; cancelLater(timer); },
    };
  }

  // The two groups as one option. The images are handed over first: the browser follows the order.
  function pair(images, videos) {
    const list = [images, videos].filter(Boolean), each = name => (...args) => Promise.all(list.map(c => c[name](...args)));
    const after = name => () => { const first = images[name](); if (videos) images.settled().then(() => videos[name]()); return first; };
    return {
      apply: after('apply'), check: after('check'), hold: each('hold'), forgetFailures: each('forgetFailures'), setBudget: each('setBudget'), withdraw: each('withdraw'), settled: each('settled'), stop: each('stop'),
      async set(value) { await images.set(value); await videos?.set(value); },
      deferred: (page, lane) => list.some(c => c.deferred(page, lane)),
      // What is moving, group by group; otherwise the state that says most.
      status() {
        const all = list.map((c, i) => ({ ...c.status(), kind: i ? 'videos' : 'images' })), moving = all.filter(s => s.state === 'running' || s.state === 'slow');
        const said = all.find(s => s.state === 'cancelled') || (moving.length ? { state: moving.some(s => s.state === 'slow') ? 'slow' : 'running' } : all.find(s => !['idle', 'foreground'].includes(s.state)) || all[0]);
        return { ...said, groups: moving };
      },
    };
  }

  // The browser side: a worker of its own, registered only while the option is on.
  function browser(folder, version) {
    const supported = 'serviceWorker' in navigator && 'BackgroundFetchManager' in self;
    const find = () => navigator.serviceWorker.getRegistration(folder);
    return {
      supported,
      async manager(create) {
        let worker = await find();
        if (worker && worker.scope !== folder) worker = null;
        if (!create) return worker?.backgroundFetch || null;
        worker = await navigator.serviceWorker.register(folder + 'precache-sw.js?v=' + version, { scope: folder, updateViaCache: 'none' });
        const pending = worker.installing || worker.waiting;
        if (!worker.active && pending) await new Promise((resolve, reject) => {
          const timer = setTimeout(() => reject(Error('Service Worker timeout')), 15000);
          pending.addEventListener('statechange', () => { if (pending.state === 'activated') { clearTimeout(timer); resolve(); } else if (pending.state === 'redundant') { clearTimeout(timer); reject(Error('Service Worker not installed')); } });
        });
        return worker.backgroundFetch;
      },
      async remove() { const worker = await find(); if (worker?.scope === folder) await worker.unregister(); },
    };
  }

  // An option of its own, the last before the diagnostics. It can be turned on only while another option is on (`others`).
  // `control` is null while Archive.org is in use.
  function mount({ control, option, supported, blocked, italian, others = () => false, completed = () => false, paused = () => false }) {
    const diagnostics = document.querySelector('#readerInfo .media-cache [data-c=diagnostics]')?.closest('.mc-option');
    if (!diagnostics || document.querySelector('#rd17Precache')) return () => {};
    const row = document.createElement('div');
    row.id = 'rd17Precache'; row.className = 'mc-option';
    row.innerHTML = '<label class="mc-toggle"><span></span><input type="checkbox"></label><p class="mc-note"></p>';
    diagnostics.before(row);
    const input = row.querySelector('input'), note = row.querySelector('p'), name = row.querySelector('span');
    input.onchange = () => { control?.set(input.checked); draw(); };
    function draw() {
      const t = (it, en) => italian() ? it : en, s = control?.status?.(), mb = n => (n / 1e6).toLocaleString(italian() ? 'it-IT' : 'en-US', { maximumFractionDigits: 1 });
      const about = t('Continua i download delle opzioni attive anche a Reader chiuso. Può usare i dati mobili.', 'Goes on with the downloads of the active options with the Reader closed. It may use mobile data.');
      const sizes = (s?.groups || []).map(g => `${g.kind === 'videos' ? t('Video', 'Videos') : t('Immagini', 'Images')}: ${g.saving ? t('salvataggio in corso', 'being stored') : `${mb(g.done)} / ${mb(g.total)} MB`}`).join(' · ');
      const words = {
        idle: completed() ? t('Tutti i file sono già scaricati.', 'Every file is already downloaded.') : paused() ? t('In attesa: riprendi il download globale o attiva un’altra opzione.', 'Waiting: resume the global download or turn on another option.') : about,
        running: `${sizes}. ${t('Puoi chiudere il Reader.', 'You can close the Reader.')}`,
        slow: `${sizes}. ${t('Il browser è fermo: intanto scarica il Reader.', 'The browser is not moving: the Reader downloads meanwhile.')}`,
        stopping: t('Interruzione in corso…', 'Stopping…'),
        foreground: t('Nessun altro file da affidare al browser.', 'Nothing else to hand to the browser.'),
        waiting: t('Interrotto: riprova da solo più tardi. Intanto il download continua a Reader aperto.', 'Interrupted: it retries later. Meanwhile the download goes on with the Reader open.'),
        denied: t('In attesa: codice dell’archivio mancante o errato.', 'Waiting: archive code missing or wrong.'),
        outdated: t('In attesa: carica su Cloudflare i nuovi file dell’archivio.', 'Waiting: upload the new archive files to Cloudflare.'),
        cancelled: t('Annullato dal browser. Riattivalo per continuare.', 'Cancelled from the browser. Turn it on again to go on.'),
        blocked: t('In attesa: è in uso la cartella locale.', 'Waiting: the local folder is in use.'),
        error: t('Il browser non ha avviato il download a Reader chiuso.', 'The browser did not start the download.'),
      };
      const usable = !!control && supported && others(), text = !control ? t('Disponibile solo con Cloudflare.', 'Available with Cloudflare only.') : !supported ? t('Questo browser non può scaricare a Reader chiuso.', 'This browser cannot download with the Reader closed.')
        : !usable || (!option.get() && s.state !== 'cancelled') ? about : words[s.state];
      if (note.textContent !== text) note.textContent = text;
      if (!name.textContent) name.textContent = 'Pre-caching';
      input.checked = usable && option.get();
      input.disabled = !usable || blocked();
    }
    draw();
    new MutationObserver(draw).observe(document.querySelector('#readerInfo'), { attributes: true, attributeFilter: ['open'] });
    return draw;
  }
  return { create, pair, browser, mount };
});
