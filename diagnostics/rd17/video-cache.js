/* RD-17 prototype, «Includi video»: with «Precaricamento dei fascicoli visitati» the videos of the open issue are stored after its
   images; with «Download globale del catalogo» those of every issue, after the images of the catalogue. One transfer at a time: it gives way to the images being read and to a video being played. */
(function (root, factory) {
  const api = factory(typeof module === 'object' && module.exports ? require('./video-store.js') : root.CinefexRD17VideoStore);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.CinefexRD17Videos = api;
})(typeof globalThis === 'undefined' ? this : globalThis, Store => {
  'use strict';
  const HEADROOM = 256 * 1048576, STALL = 60000, AGAIN = 60000, fail = Store.fail;

  // `catalogue`: every video is asked for too. `calm`: the images of the catalogue and the covers are finished.
  // `wanted`: the issue whose videos are asked for, 0 for none. `quiet`: no image is waiting or being downloaded.
  // `background`: the browser is already downloading this video («Pre-caching»).
  function create(deps) {
    const { store, wanted, quiet, catalogue = () => false, calm = () => true, from = () => 1, link, use = () => ({}), estimate = async () => null, background = () => false, playing = () => false, released = () => {}, changed = () => {}, count: tally = () => {}, clock = Date.now, videos = [] } = deps;
    const later = deps.setTimeout || setTimeout, cancelLater = deps.clearTimeout || clearTimeout, request = deps.fetch || ((...args) => fetch(...args));
    const lock = deps.lock || (work => work(true));
    const failed = new Set();
    let active = null, stepping = null, timer = null, turn = false, stopped = false, retryAt = 0, tries = 0, problem = null, again = false, counted = 0;
    let status = { state: 'idle', done: 0, total: 0, bytes: 0, received: 0, size: 0 };
    const of = issue => videos.filter(v => v.issue === issue);
    const asked = () => !!wanted() || catalogue(), asks = v => v.issue === wanted() || catalogue();
    // The open issue first, then the catalogue in the order of its images.
    const order = () => { const issue = wanted(), start = from(), place = v => v.issue === issue ? -1 : v.issue >= start ? v.issue : 1000 + v.issue; return videos.filter(asks).sort((a, b) => place(a) - place(b)); };
    const show = next => { status = { ...status, received: 0, size: 0, ...next }; changed(); };
    // While it is the turn of a video, the covers and the catalogue wait.
    function take(value) { const had = turn; turn = value; if (had && !value) released(); }

    function pause(code) { problem = code; tries++; retryAt = clock() + Math.min(600000, AGAIN * 2 ** (tries - 1)); }
    // Room for what is missing: the videos of the issues opened longest ago go first.
    async function room(video, missing) {
      const rows = await store.all(), space = await estimate().catch(() => null);
      const free = Number.isFinite(space?.quota) && Number.isFinite(space?.usage) ? space.quota - space.usage - HEADROOM : Infinity;
      let over = Math.max(Store.bytes(rows) + missing - Store.LIMIT, missing - free);
      const out = [];
      // Only the open issue replaces other videos: the catalogue would delete and download the same ones for ever.
      for (const row of video.issue === wanted() ? Store.oldest(rows, use(), video.issue) : []) { if (over <= 0) break; out.push(row.url); over -= row.received; }
      if (over > 0) return false; // Nothing is deleted for nothing.
      if (out.length) await store.remove(out);
      return true;
    }
    async function download(video, { signal }, alive) {
      let record = await store.begin(video);
      if (!await room(video, video.size - record.received)) throw fail('No free space', 'LIMIT');
      const address = await link(video, signal);
      if (signal.aborted) throw fail('Cancelled', 'STALE');
      const from = record.received;
      let response;
      try {
        response = await request(address, { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-store', signal, headers: from ? { Range: `bytes=${from}-` } : {} });
      } catch (error) {
        if (signal.aborted) throw error;
        // The archive has just answered, so the network works: the bucket does not let this site read its files, or not in parts.
        if (from) await store.remove([video.url]);
        throw fail(error.message, 'REFUSED');
      }
      if (!response.ok) throw fail('HTTP ' + response.status, response.status === 404 ? 'MISSING' : 'NETWORK');
      if (from && response.status !== 206) record = await store.begin(video, true); // The whole file again.
      alive();
      try { await store.write(record, response.body, { alive, step: now => show({ state: 'running', received: now.received, size: now.size }) }); } catch (error) {
        if (from && error.code === 'CRC') throw fail(error.message, 'NETWORK'); // Joined from two downloads: once more from the start.
        throw error;
      }
    }

    async function step() {
      cancelLater(timer); timer = null;
      if (stopped) return;
      const issue = wanted();
      const rows = await store.all(), complete = v => rows.some(r => r.complete && Store.matches(r, v)), list = order(), own = v => v.issue === issue;
      const count = { done: list.filter(complete).length, total: list.length, bytes: Store.bytes(rows) };
      if (!asked()) { counted = 0; take(false); show({ state: 'idle', ...count }); return; }
      const key = issue + (catalogue() ? '+' : '');
      if (counted !== key) { counted = key; if (count.done) tally('cached', count.done); }
      const missing = list.filter(v => !complete(v)), left = missing.filter(v => !failed.has(v.url) && !background(v));
      const fits = v => own(v) || Store.bytes(rows.filter(r => r.url !== v.url)) + v.size <= Store.LIMIT, next = left.find(fits);
      if (!next) { take(false); show({ state: left.length ? 'full' : !list.length ? 'none' : !missing.length ? 'done' : missing.some(v => background(v)) ? 'background' : 'damaged', ...count }); return; }
      if (clock() < retryAt) { take(false); show({ state: problem, ...count }); timer = later(check, retryAt - clock()); return; }
      if (playing()) { take(false); show({ state: 'playing', ...count }); return; }
      if (!own(next) && !calm()) { take(false); show({ state: 'waiting', ...count }); return; } // The catalogue must be free to finish.
      take(true);
      if (!quiet()) { show({ state: 'waiting', ...count }); return; } // Called again when the images are finished.
      await lock(async held => {
        if (!held) { take(false); show({ state: 'elsewhere', ...count }); timer = later(check, 5000); return; }
        const control = new AbortController();
        let quietTimer = null, stalled = false;
        const alive = () => { cancelLater(quietTimer); quietTimer = later(() => { stalled = true; control.abort(); }, STALL); };
        active = { video: next, control };
        show({ state: 'running', ...count, received: rows.find(r => r.url === next.url)?.received || 0, size: next.size });
        try {
          alive(); check(); tally('transfers');
          await download(next, control, alive);
          tally('completed'); tally('bytes', next.size);
          tries = 0; problem = null;
        } catch (error) {
          if (control.signal.aborted && !stalled || error.code === 'STALE') { tally('aborted'); return; } // Given up on purpose: what has arrived stays.
          tally(error.code === 'LIMIT' ? 'aborted' : 'failed');
          if (['CRC', 'SIZE', 'MISSING'].includes(error.code)) failed.add(next.url);
          else pause(error.name === 'QuotaExceededError' || error.code === 'LIMIT' ? 'full' : { REFUSED: 'refused', OLD: 'old', DENIED: 'denied', SETUP: 'setup' }[error.code] || 'network');
        } finally { cancelLater(quietTimer); active = null; again = true; }
      });
    }
    // Called at every change of the engine, of the options and of the page.
    function check() {
      if (active) {
        if (stopped || !asks(active.video) || (active.video.issue !== wanted() && !calm()) || !quiet() || playing() || background(active.video)) active.control.abort();
        return;
      }
      if (stopped || stepping) { again = true; return; }
      if (timer !== null) cancelLater(timer);
      timer = later(() => {
        timer = null; again = false;
        stepping = step().catch(error => { take(false); show({ state: 'error', detail: error.message }); }).finally(() => { stepping = null; if (again) { again = false; check(); } });
      }, 300);
    }
    return {
      // While images arrive without a pause the first check is still to come: the videos are waiting for them.
      check, status: () => status.state === 'idle' && asked() ? { ...status, state: 'waiting' } : status, turn: () => turn,
      // Videos the browser may be asked for with the Reader closed, as groups of one file each.
      groups: () => videos.filter(v => !failed.has(v.url)).map(v => ({ id: `${v.issue}-video`, page: 'video/' + v.file, video: v, files: [{ url: v.url, size: v.size, crc32: v.crc32, inside: 0 }] })),
      present: async urls => new Set((await store.all()).filter(r => r.complete && urls.includes(r.url) && videos.some(v => v.url === r.url && Store.matches(r, v))).map(r => r.url)),
      // Space for the videos of an issue, after removing older ones if they are in the way.
      async free(issue) {
        const have = await this.present(of(issue).map(v => v.url));
        for (const v of of(issue)) if (!have.has(v.url)) { const row = (await store.all()).find(r => r.url === v.url); await room(v, of(issue).filter(o => !have.has(o.url)).reduce((n, o) => n + o.size, 0) - (row?.received || 0)); break; }
        const rows = await store.all();
        return Store.LIMIT - Store.bytes(rows.filter(r => r.complete || r.issue !== issue));
      },
      retry() { failed.clear(); retryAt = 0; tries = 0; problem = null; check(); },
      problem: code => { pause(code); check(); },
      usable: () => clock() >= retryAt,
      async clear() { active?.control.abort(); await store.clear(); failed.clear(); again = true; check(); },
      stop() { stopped = true; cancelLater(timer); active?.control.abort(); },
      start() { stopped = false; check(); },
      settled: async () => { while (stepping) await stepping; },
    };
  }

  // Asks the private archive for the address of a video, valid for a few hours.
  function linker(address, request = (...args) => fetch(...args)) {
    return async (video, signal) => {
      const url = address('video/' + video.file);
      let response;
      try { response = await request(url + (url.includes('?') ? '&' : '?') + 'link=1', { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer', redirect: 'manual', cache: 'no-store', signal }); } catch (error) { throw fail(error.message, 'NETWORK'); }
      if (response.type === 'opaqueredirect') throw fail('The archive has an earlier version', 'OLD');
      if (response.status !== 200) throw fail('HTTP ' + response.status, { 403: 'DENIED', 503: 'SETUP', 404: 'MISSING' }[response.status] || 'NETWORK');
      const text = (await response.text()).trim();
      if (!/^https:\/\/s3\.[a-z0-9-]+\.backblazeb2\.com\//.test(text)) throw fail('Unexpected address', 'OLD');
      return text;
    };
  }

  // An option of its own, after «Download globale del catalogo». It can be used while that or the prefetch is on
  // (`others`); otherwise it is off and locked, and the choice is remembered.
  function mount({ control, option, others, paused = () => false, blocked, italian }) {
    const above = document.querySelector('#readerInfo .media-cache [data-c="global"]')?.closest('.mc-option');
    if (!above || document.querySelector('#rd17Videos')) return () => {};
    const row = document.createElement('div');
    row.id = 'rd17Videos'; row.className = 'mc-option';
    row.innerHTML = '<label class="mc-toggle"><span></span><input type="checkbox"></label><p class="mc-note"></p>';
    above.after(row);
    const input = row.querySelector('input'), name = row.querySelector('span'), note = row.querySelector('p');
    input.onchange = () => { option.set(input.checked); if (input.checked) control.retry(); draw(); };
    function draw() {
      const t = (it, en) => italian() ? it : en, s = control.status(), mb = n => Math.round(n / 1e6);
      const why = {
        idle: paused() ? t('riprendi il download globale', 'resume the global download') : t('apri un fascicolo', 'open an issue'),
        damaged: t('un file non disponibile, saltato', 'one file unavailable, skipped'),
        background: t('puoi chiudere il Reader', 'you can close the Reader'),
        waiting: t('prima le immagini', 'images first'),
        playing: t('in attesa', 'waiting'),
        elsewhere: t('in corso in un’altra scheda', 'in progress in another tab'),
        running: `${mb(s.received)}/${mb(s.size)} MB`,
        network: t('riprova da solo', 'it retries by itself'),
        full: t('spazio esaurito', 'no space left'),
        denied: t('codice dell’archivio errato', 'wrong archive code'),
        setup: t('Backblaze non configurato', 'Backblaze not set up'),
        old: t('aggiorna l’archivio su Cloudflare', 'update the archive on Cloudflare'),
        refused: t('controlla «CORS Rules» su Backblaze', 'check «CORS Rules» on Backblaze'),
        error: t('archivio non disponibile', 'storage unavailable'),
      }[s.state];
      const about = t('Scarica anche i video: del fascicolo aperto con il precaricamento, di tutto il catalogo con il download globale. Limite separato di 2 GB.', 'Downloads the videos too: of the open issue with the prefetch, of the whole catalogue with the global download. Separate limit of 2 GB.');
      const usable = others() && !blocked();
      const text = !usable || !option.get() ? about : s.state === 'none' ? t('Nessun video in questo fascicolo', 'No videos in this issue')
        : (s.total ? `${s.done}/${s.total} ${t('video scaricati', 'videos downloaded')} (${mb(s.bytes)} MB)` : t('Video in attesa', 'Videos waiting')) + (why ? ' · ' + why : '');
      if (note.textContent !== text) note.textContent = text;
      const label = t('Includi video', 'Include videos');
      if (name.textContent !== label) name.textContent = label;
      input.checked = usable && option.get();
      input.disabled = !usable;
    }
    draw();
    new MutationObserver(draw).observe(document.querySelector('#readerInfo'), { attributes: true, attributeFilter: ['open'] });
    return draw;
  }
  return { create, linker, mount, HEADROOM };
});
