/* RD-20 prototype: connects the RD-13 cache engine to the external archive. Loaded between engine.js and ui.js.
   The engine keeps its rules (options, order, limits, checks). Only its surroundings change: files come from the
   pack of their page, the catalogue is the archive index, database and preferences are separate, and what the active
   options ask for can be handed to the browser («Pre-caching»). */
(() => {
  'use strict';
  const archive = window.CinefexRD20, Engine = window.CinefexMediaCacheEngine, Storage = window.CinefexMediaCacheStorage;
  if (!archive || !Engine || !Storage) return;
  const PREFIX = 'cinefex-rd20-cache-', own = key => key.replace(Engine.PREFIX, PREFIX);
  const NEVER = { schemaVersion: 1, assets: [] };
  const VideoStore = window.CinefexRD20VideoStore, Videos = window.CinefexRD20Videos;
  let films = null, videos = null, opened = 0, left = false;
  let store = null, engine = null, precache = null, draw = () => {}, pending = false, files = 0;
  const Precache = window.CinefexRD20Precache, Core = window.CinefexRD20PrecacheCore, browser = Precache.browser(new URL('.', document.currentScript.src).href, window.CinefexMediaCacheConfig.version);
  const packed = archive.cloudflare?.() !== false, worker = packed ? browser : { ...browser, supported: false }; // The browser can only be given whole packs.
  const enabled = () => { try { return localStorage.getItem(archive.cache.enabledKey) === '1'; } catch { return false; } };

  // The engine lets the page work after every file. In a tab not selected browsers stretch even a timer of 0 to about
  // a second, so that pause is a message to ourselves, which they do not slow down. Real waits are still timers.
  function pauses(timer) {
    if (typeof MessageChannel !== 'function') return timer;
    const { port1, port2 } = new MessageChannel(), waiting = [];
    port1.onmessage = () => waiting.shift()?.();
    port1.unref?.(); // Node.js tests only.
    return (work, ms) => { if (ms) return timer(work, ms); waiting.push(work); port2.postMessage(0); };
  }

  const font = url => /\.otf$/i.test(url), home = group => group.id.startsWith('home');
  // One request per page: the other images of the same page are already in the pack.
  async function request(url, { signal, cache } = {}) {
    const file = (await archive.files()).get(url);
    if (!file) return new Response('', { status: 404 });
    try {
      return new Response(await archive.part(file, { fresh: cache === 'reload', signal }), { headers: { 'content-type': font(url) ? 'font/otf' : /\.png$/i.test(url) ? 'image/png' : 'image/jpeg' } });
    } catch (error) {
      if (error.status) return new Response('', { status: error.status });
      throw error;
    }
  }

  // The archive index, in the form the engine expects: one part per issue.
  async function catalogue(name) {
    const files = await archive.files();
    if (!files.size) throw Storage.fail('Archive index unavailable', archive.denied?.() || archive.outdated?.() ? 'CATALOGUE' : 'NETWORK');
    const issues = [...new Set(archive.groups().filter(g => !home(g)).map(g => Number(g.id.split('-')[0])))].sort((a, b) => a - b);
    const list = match => [...files.values()].filter(f => match(f.group)).map(f => ({ url: f.url, size: f.size, crc32: f.crc32 }));
    if (name === 'manifest-index.json') return { schemaVersion: 1, covers: 'covers', sharedAssets: 'shared', extras: [], uniqueAssetCount: files.size,
      shards: issues.map((n, i) => ({ path: 'issue-' + n, issueStart: i ? issues[i - 1] + 1 : 1, issueEnd: n })) };
    if (name === 'covers') { const assets = list(home); return { schemaVersion: 1, count: assets.length, assets }; }
    if (name === 'shared') return { schemaVersion: 1, assets: list(home) };
    const issue = Number(/^issue-(\d+)$/.exec(name)?.[1]);
    return issue ? { schemaVersion: 1, assets: list(g => g.id.startsWith(issue + '-')).map(a => ({ ...a, issues: [issue] })) } : NEVER;
  }

  window.CinefexMediaCacheEngine = Object.freeze({
    ...Engine,
    PREFIX,
    CATEGORIES: [...Engine.CATEGORIES, 'videos'], // One more column in the diagnostics.
    createEngine(deps) {
      store = deps.store; archive.opened?.();
      const prefs = { get: key => deps.prefs.get(own(key)), set: (key, value) => deps.prefs.set(own(key), value) };
      const read = (name, fallback) => deps.prefs.get(PREFIX + name) ?? fallback;
      // The browser helps with whatever is on. Stopping it from its own controls is a pause.
      const option = { get: () => ['covers', 'prefetch', 'global'].some(name => read(name) === '1'), set() {} };
      const held = () => read('held') === '1', ALLOWED = 'cinefex-rd20-allowed';
      let allowed = false; try { allowed = sessionStorage.getItem(ALLOWED) === '1'; } catch {}
      const metered = () => !allowed && (navigator.connection?.type === 'cellular' || !!navigator.connection?.saveData);
      const again = () => { real.retryNow(); refresh(); };
      function hold(value) { if (held() === value) return; deps.prefs.set(PREFIX + 'held', value ? '1' : '0'); if (!value) { precache?.forgetFailures(); videos?.retry(); } again(); }
      const included = { get: () => read('videos') === '1', set: value => { deps.prefs.set(PREFIX + 'videos', value ? '1' : '0'); refresh(); } };
      const noVideos = Object.fromEntries(Engine.EVENTS.map(event => [event, 0]));
      let tally = { ...noVideos };
      try { tally = { ...tally, ...JSON.parse(read('videoDiagnostics', '{}')) }; } catch {}
      const keepTally = () => deps.prefs.set(PREFIX + 'videoDiagnostics', JSON.stringify(tally));
      const refresh = () => { precache?.check(); videos?.check(); draw(); };
      const blocked = () => pending || archive.folder(), continues = () => worker.supported && option.get() && !held() && !metered();
      const real = Engine.createEngine({
        ...deps, prefs, setTimeout: pauses(deps.setTimeout || ((work, ms) => setTimeout(work, ms))), fetch: request, loadJSON: catalogue,
        groupOf: url => archive.known().get(url)?.group.page,
        deferred: (url, lane) => (held() && lane !== 'reader' && lane !== 'seen') || (lane === 'global' && metered()) || (videos?.turn() && (lane === 'covers' || lane === 'global')) || !!precache?.deferred(archive.known().get(url)?.group.page, lane),
      });
      // The issue opened last: its download goes on also from the home page and with the Reader closed.
      const visited = () => { try { return Number(Object.entries(JSON.parse(read('issueUse', '{}'))).sort((a, b) => b[1] - a[1])[0]?.[0]) || 0; } catch { return 0; } };
      const link = Videos.linker(archive.address), withVideos = () => !!videos && !held() && !metered() && included.get() && read('prefetch') === '1';
      // The catalogue includes its videos unless the user has paused it: the limit of the images does not concern them.
      const everyVideo = () => !!videos && !held() && !metered() && included.get() && read('global') === '1' && (['running', 'completed'].includes(read('globalState')) || (read('globalState') === 'paused' && !!read('limit', '')));
      const start = () => Number(read('from', '1')) || 1;
      const use = () => { try { return JSON.parse(read('issueUse', '{}')) || {}; } catch { return {}; } };
      async function cinema() {
        films = VideoStore.create(await VideoStore.open());
        if (!packed) return; // Videos are downloaded from the private archive only.
        videos = Videos.create({
          videos: archive.videos(), store: films, link, use, wanted: () => withVideos() && !left && !blocked() ? opened : 0, catalogue: () => everyVideo() && !left && !blocked(), from: start,
          calm: () => { const s = real.snapshot(); return s.globalState !== 'running' && !s.queued.covers; },
          quiet: () => { const s = real.snapshot(); return s.ready && !s.clearing && !s.active && !s.queued.reader && !s.queued.seen && !s.queued.prefetch; },
          estimate: () => navigator.storage.estimate(), playing: () => !!document.querySelector('#player')?.open,
          background: video => !!precache?.deferred('video/' + video.file, 'prefetch'), released: () => real.retryNow(), changed: () => draw(), count: (event, amount = 1) => { tally[event] += amount; keepTally(); },
          lock: navigator.locks ? work => navigator.locks.request('cinefex-rd20-videos', { ifAvailable: true }, work) : undefined,
        });
        for (const type of ['play', 'close']) document.addEventListener(type, () => videos.check(), true); // A video being watched comes first.
      }
      async function background() {
        const db = await Storage.open(archive.cache.database), records = Core.records(db);
        const present = videos ? async urls => new Set([...await store.present(urls), ...await videos.present(urls)]) : store.present;
        const wanted = () => continues() ? { covers: read('covers') === '1', prefetch: read('prefetch') === '1', issue: visited(), videos: withVideos(), catalogue: everyVideo(), global: read('global') === '1' && read('globalState') === 'running' } : {};
        const group = (ids, more) => { const rest = ids === Core.IMAGES ? Core.VIDEOS : Core.IMAGES; return Precache.create({
          ids, records, option, blocked, wanted, address: archive.address, store: { ...store, present }, arriving: archive.arriving, other: () => records.get(rest.PLAN), trouble: () => archive.denied?.() ? 'denied' : archive.outdated?.() ? 'outdated' : null,
          budget: () => Math.max(1, Math.min(8, Number(read('budget', '6')) || 6)) * real.GB, from: start, estimate: () => navigator.storage.estimate(), manager: worker.manager,
          remove: async () => { if (!await records.get(rest.PLAN)) await worker.remove(); }, // Not while the other group is being put away.
          lock: navigator.locks ? work => navigator.locks.request(ids.ID, work) : undefined,
          pause: () => hold(true), taken: () => real.retryNow(), released: () => { real.refresh(); real.retryNow(); videos?.check(); }, changed: () => draw(),
          gather: job => Core.gather({ ...job, ids, records, store, videos: films, videoLimit: VideoStore.LIMIT, crc32: Engine.crc32, lock: navigator.locks ? work => navigator.locks.request(VideoStore.WRITING, work) : undefined }),
          gathered: () => { real.refresh(); videos?.check(); }, ...more,
        }); };
        // `videos` stays in what the images want: a group made by an earlier version holds both, and it is kept.
        const images = group(Core.IMAGES, { title: 'Cinefex Reader: immagini', groups: () => archive.groups(), videosReady: () => false, wanted: () => ({ ...wanted(), catalogue: false }) });
        precache = Precache.pair(images, videos && group(Core.VIDEOS, {
          title: 'Cinefex Reader: video', aside: true, groups: () => archive.groups().length ? videos.groups() : [], wanted: () => { const w = wanted(); return { videos: w.videos, catalogue: w.catalogue, issue: w.issue }; },
          queued: () => images.status().state === 'running', link, linkFailed: error => videos.problem({ OLD: 'old', DENIED: 'denied', SETUP: 'setup' }[error.code] || 'network'), videoFree: issue => videos.free(issue), videosReady: () => videos.usable(),
        }));
        // Cancelled from the browser while the Reader was closed: nothing starts again by itself.
        return (await Promise.all([Core.STATE, Core.VIDEOS.STATE].map(records.get))).some(r => r?.result === 'aborted');
      }
      engine = {
        ...real,
        snapshot() { const s = real.snapshot(); return { ...s, metrics: { ...s.metrics, videos: tally } }; },
        async start(options) {
          await archive.files();
          window.CinefexRD20Panel?.convert({ read: name => deps.prefs.get(PREFIX + name), write: (name, value) => deps.prefs.set(PREFIX + name, value) });
          await cinema().catch(error => { videos = null; console.warn('Video storage unavailable:', error); });
          if (worker.supported && await background().catch(() => false)) hold(true);
          // What to keep on the device is a lasting choice: opening the Reader again goes on from there, unless it is paused.
          await real.start({ ...options, resumed: true });
          navigator.connection?.addEventListener?.('change', again);
          archive.started?.();
          real.subscribe(refresh);
          videos?.check();
          if (!precache) return;
          precache.check();
          navigator.serviceWorker.addEventListener('message', event => { if (event.data?.cinefexPrecache) { precache.apply(); videos?.check(); } });
          navigator.serviceWorker.startMessages?.();
        },
        // Only files the archive holds, with the size and checksum it declares.
        setIssue(number, assets) {
          opened = number || 0;
          const known = archive.known(), held = Object.keys(assets || {}).filter(url => known.has(url));
          files = held.length;
          real.setIssue(number, Object.fromEntries(held.map(url => [url, { size: known.get(url).size, crc: known.get(url).crc32 }])));
        },
        setCovers(value) { precache?.forgetFailures(); real.setCovers(value); },
        setPrefetch(value) { precache?.forgetFailures(); if (value) videos?.retry(); real.setPrefetch(value); },
        setGlobal(value) { precache?.forgetFailures(); if (value) videos?.retry(); real.setGlobal(value); },
        resume() { precache?.forgetFailures(); videos?.retry(); real.resume(); },
        setBudget(value) { real.setBudget(value); precache?.setBudget(); },
        folderChanged(value = false) { pending = value; real.folderChanged(value); precache?.check(); },
        async clear() { await precache?.withdraw(); await videos?.clear(); await real.clear(); tally = { ...noVideos }; keepTally(); await precache?.apply(); },
        suspend() { precache?.stop(); videos?.stop(); real.suspend(); },
        wake() { real.wake(); videos?.start(); },
        sync(key) {
          if (!key?.startsWith(PREFIX)) return;
          real.sync(key.replace(PREFIX, Engine.PREFIX));
          if (key === PREFIX + 'held') again(); else refresh();
        },
        // For the panel: what the engine of the normal Reader does not have.
        simple: {
          held, hold, metered, issue: () => ({ number: opened, total: files }), supported: () => worker.supported, background: () => precache?.status() || null,
          allow() { allowed = true; try { sessionStorage.setItem(ALLOWED, '1'); } catch {} again(); },
          trouble: () => archive.denied?.() ? 'denied' : archive.outdated?.() ? 'outdated' : null, summary: () => archive.summary?.(),
          size: () => [...archive.known().values()].reduce((sum, file) => sum + file.size, 0) + (included.get() ? archive.videos().reduce((sum, video) => sum + video.size, 0) : 0),
          videos: { usable: () => !!videos, on: included.get, set: value => { included.set(value); if (value) videos?.retry(); }, status: () => videos.status() },
          subscribe: listener => { draw = listener; },
        },
      };
      return engine;
    },
  });

  window.CinefexRD20Cache = {
    async lookup(url, file) {
      if (!store || !enabled()) return null;
      try {
        const record = await store.get(url);
        return Storage.matches(record, { type: font(url) ? 'font' : 'image', size: file.size, crc32: file.crc32 }) ? record.blob : null;
      } catch { return null; }
    },
    seen: (url, file) => { if (file) engine?.seen(url, { size: file.size, crc: file.crc32 }); },
    // A stored video, for the player; and what to do with a copy that cannot be played.
    async video(item) { if (!films || !enabled()) return null; try { return await films.blob(item) || null; } catch { return null; } },
    async dropVideo(item) { await films?.remove([item.url]).catch(() => {}); videos?.check(); },
    // Before changing source: the browser stops too.
    async leave() { left = true; videos?.check(); await precache?.hold(); },
    recheck: url => engine?.recheck(url).catch(() => {}),
  };
})();
