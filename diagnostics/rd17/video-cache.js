/* RD-17 prototype, «Includi video»: with «Prefetch dei fascicoli visitati», the videos of the open issue are stored after
   its images. One transfer at a time: it gives way to the images being read and to a video being played. */
(function (root, factory) {
  const api = factory(typeof module === 'object' && module.exports ? require('./video-store.js') : root.CinefexRD17VideoStore);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.CinefexRD17Videos = api;
})(typeof globalThis === 'undefined' ? this : globalThis, Store => {
  'use strict';
  const HEADROOM = 256 * 1048576, STALL = 60000, AGAIN = 60000, fail = Store.fail;

  // `wanted`: the issue whose videos are asked for, 0 for none. `quiet`: no image is waiting or being downloaded.
  // `background`: the browser is already downloading this video («Pre-caching»).
  function create(deps) {
    const { store, wanted, quiet, link, use = () => ({}), estimate = async () => null, background = () => false, playing = () => false, released = () => {}, changed = () => {}, clock = Date.now, videos = Store.VIDEOS } = deps;
    const later = deps.setTimeout || setTimeout, cancelLater = deps.clearTimeout || clearTimeout, request = deps.fetch || ((...args) => fetch(...args));
    const lock = deps.lock || (work => work(true));
    const failed = new Set();
    let active = null, stepping = null, timer = null, turn = false, stopped = false, retryAt = 0, tries = 0, problem = null, again = false;
    let status = { state: 'idle', done: 0, total: 0, bytes: 0, received: 0, size: 0 };
    const of = issue => videos.filter(v => v.issue === issue);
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
      for (const row of Store.oldest(rows, use(), video.issue)) { if (over <= 0) break; out.push(row.url); over -= row.received; }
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
      const rows = await store.all(), complete = v => rows.some(r => r.complete && Store.matches(r, v)), list = of(issue);
      const count = { done: list.filter(complete).length, total: list.length, bytes: Store.bytes(rows) };
      if (!issue) { take(false); show({ state: 'idle', ...count }); return; }
      const missing = list.filter(v => !complete(v)), next = missing.find(v => !failed.has(v.url) && !background(v));
      if (!next) { take(false); show({ state: !list.length ? 'none' : !missing.length ? 'done' : missing.some(v => background(v)) ? 'background' : 'damaged', ...count }); return; }
      if (clock() < retryAt) { take(false); show({ state: problem, ...count }); timer = later(check, retryAt - clock()); return; }
      if (playing()) { take(false); show({ state: 'playing', ...count }); return; }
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
          alive(); check();
          await download(next, control, alive);
          tries = 0; problem = null;
        } catch (error) {
          if (control.signal.aborted && !stalled || error.code === 'STALE') return; // Given up on purpose: what has arrived stays.
          if (['CRC', 'SIZE', 'MISSING'].includes(error.code)) failed.add(next.url);
          else pause(error.name === 'QuotaExceededError' || error.code === 'LIMIT' ? 'full' : { REFUSED: 'refused', OLD: 'old', DENIED: 'denied', SETUP: 'setup' }[error.code] || 'network');
        } finally { cancelLater(quietTimer); active = null; again = true; }
      });
    }
    // Called at every change of the engine, of the options and of the page.
    function check() {
      if (active) {
        if (stopped || active.video.issue !== wanted() || !quiet() || playing() || background(active.video)) active.control.abort();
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
      check, status: () => status, turn: () => turn,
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

  // Inside «Prefetch dei fascicoli visitati», visible while that option is on.
  function mount({ control, option, prefetch, blocked, italian }) {
    const row = document.querySelector('#readerInfo .media-cache [data-c="prefetch"]')?.closest('.mc-option');
    if (!row || document.querySelector('#rd17Videos')) return () => {};
    const box = document.createElement('div');
    box.id = 'rd17Videos'; box.className = 'mc-detail'; box.style.cssText = 'padding:0 0 10px 16px;margin:0';
    box.innerHTML = '<label class="mc-toggle"><span></span><input type="checkbox"></label><p class="mc-note"></p>';
    row.append(box);
    const input = box.querySelector('input'), note = box.querySelector('p'), name = box.querySelector('span');
    input.onchange = () => { option.set(input.checked); if (input.checked) control.retry(); draw(); };
    function draw() {
      const t = (it, en) => italian() ? it : en, s = control.status(), mb = n => (n / 1e6).toLocaleString(italian() ? 'it-IT' : 'en-US', { maximumFractionDigits: 1 });
      const words = {
        idle: t('In attesa: apri un fascicolo.', 'Waiting: open an issue.'),
        none: t('Questo fascicolo non ha video nel nuovo archivio.', 'This issue has no videos in the new archive.'),
        done: t('Video del fascicolo scaricati.', 'Videos of this issue downloaded.'),
        damaged: t('Un video non è disponibile o è danneggiato: resta quello online.', 'A video is unavailable or damaged: the online one is used.'),
        background: t('Affidati al pre-caching: puoi chiudere il Reader.', 'Handed to pre-caching: you can close the Reader.'),
        waiting: t('In attesa: prima le immagini del fascicolo.', 'Waiting: the images of this issue come first.'),
        playing: t('In attesa: è aperto un video.', 'Waiting: a video is open.'),
        elsewhere: t('In corso in un’altra scheda.', 'In progress in another tab.'),
        running: `${t('Download in corso', 'Downloading')}: ${mb(s.received)} / ${mb(s.size)} MB.`,
        network: t('Interrotto: riprova da solo più tardi.', 'Interrupted: it retries later.'),
        full: t('Spazio per i video esaurito.', 'No space left for videos.'),
        denied: t('Codice dell’archivio mancante o errato.', 'Archive code missing or wrong.'),
        setup: t('Backblaze non è configurato su Cloudflare.', 'Backblaze is not set up on Cloudflare.'),
        old: t('Carica su Cloudflare la nuova versione dell’archivio.', 'Upload the new version of the archive to Cloudflare.'),
        refused: t('Backblaze non permette al sito di leggere i video: controlla «CORS Rules» del bucket.', 'Backblaze does not let this site read the videos: check the bucket «CORS Rules».'),
        error: t('Archivio dei video non disponibile in questo browser.', 'Video storage unavailable in this browser.'),
      };
      const text = !option.get() ? t('Dopo le immagini scarica anche i video del fascicolo. Limite separato: 2 GB.', 'After the images it also downloads the videos of the issue. Separate limit: 2 GB.')
        : `${words[s.state] || ''}${s.total ? ` ${s.done}/${s.total}` : ''} · ${mb(s.bytes)} MB ${t('su', 'of')} 2 GB`;
      if (note.textContent !== text) note.textContent = text;
      const label = t('Includi video', 'Include videos');
      if (name.textContent !== label) name.textContent = label;
      box.hidden = !prefetch() || blocked();
      input.checked = option.get();
    }
    draw();
    new MutationObserver(draw).observe(document.querySelector('#readerInfo'), { attributes: true, attributeFilter: ['open'] });
    return draw;
  }
  return { create, linker, mount, HEADROOM };
});
