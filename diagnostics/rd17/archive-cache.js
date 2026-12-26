/* RD-17 prototype: connects the RD-13 cache engine to the external archive. Loaded between engine.js and ui.js.
   The engine keeps its rules (options, order, limits, checks). Only its surroundings change: files come from the
   pack of their page, the catalogue is the archive index, and database and preferences are separate. */
(() => {
  'use strict';
  const archive = window.CinefexRD17, Engine = window.CinefexMediaCacheEngine, Storage = window.CinefexMediaCacheStorage;
  if (!archive || !Engine || !Storage) return;
  const PREFIX = 'cinefex-rd17-cache-', own = key => key.replace(Engine.PREFIX, PREFIX);
  const NEVER = { schemaVersion: 1, assets: [] };
  let store = null, engine = null;
  const enabled = () => { try { return localStorage.getItem(archive.cache.enabledKey) === '1'; } catch { return false; } };

  // One request per page: the other images of the same page are already in the pack.
  async function request(url, { signal, cache } = {}) {
    const file = (await archive.files()).get(url);
    if (!file) return new Response('', { status: 404 });
    const cancelled = new Promise((_, reject) => {
      const stop = () => reject(new DOMException('Cancelled', 'AbortError'));
      if (signal?.aborted) stop(); else signal?.addEventListener('abort', stop, { once: true });
    });
    try {
      const bytes = await Promise.race([archive.part(file, cache === 'reload'), cancelled]);
      return new Response(bytes, { headers: { 'content-type': /\.png$/i.test(url) ? 'image/png' : 'image/jpeg' } });
    } catch (error) {
      if (error.status) return new Response('', { status: error.status });
      throw error;
    }
  }

  // The archive index, in the form the engine expects: one part per issue.
  async function catalogue(name) {
    const files = await archive.files();
    if (!files.size) throw Storage.fail('Archive index unavailable', 'NETWORK');
    const issues = [...new Set(archive.groups().filter(g => g.id !== 'home').map(g => Number(g.id.split('-')[0])))].sort((a, b) => a - b);
    const list = match => [...files.values()].filter(f => match(f.group)).map(f => ({ url: f.url, size: f.size, crc32: f.crc32 }));
    if (name === 'manifest-index.json') return { schemaVersion: 1, covers: 'covers', sharedAssets: 'shared', extras: [], uniqueAssetCount: files.size,
      shards: issues.map((n, i) => ({ path: 'issue-' + n, issueStart: i ? issues[i - 1] + 1 : 1, issueEnd: n })) };
    if (name === 'covers') { const assets = list(g => g.id === 'home'); return { schemaVersion: 1, count: assets.length, assets }; }
    if (name === 'shared') return { schemaVersion: 1, assets: list(g => g.id === 'home') };
    const issue = Number(/^issue-(\d+)$/.exec(name)?.[1]);
    return issue ? { schemaVersion: 1, assets: list(g => g.id.startsWith(issue + '-')).map(a => ({ ...a, issues: [issue] })) } : NEVER;
  }

  window.CinefexMediaCacheEngine = Object.freeze({
    ...Engine,
    PREFIX,
    createEngine(deps) {
      store = deps.store;
      const real = Engine.createEngine({
        ...deps, fetch: request, loadJSON: catalogue,
        prefs: { get: key => deps.prefs.get(own(key)), set: (key, value) => deps.prefs.set(own(key), value) },
        // With Archive.org in use the cache rests, exactly as it does for a local folder.
        folderStatus: () => archive.cloudflare() ? deps.folderStatus() : { connected: true, needsPermission: false },
      });
      return engine = {
        ...real,
        async start(options) { await archive.files(); await real.start(options); },
        // Only files the archive holds, with the size and checksum it declares.
        setIssue(number, assets) {
          const known = archive.known();
          real.setIssue(number, Object.fromEntries(Object.keys(assets || {}).filter(url => known.has(url)).map(url => [url, { size: known.get(url).size, crc: known.get(url).crc32 }])));
        },
        sync: key => real.sync(key?.startsWith(PREFIX) ? key.replace(PREFIX, Engine.PREFIX) : null),
      };
    },
  });

  window.CinefexRD17Cache = {
    async lookup(url, file) {
      if (!store || !enabled()) return null;
      try {
        const record = await store.get(url);
        return Storage.matches(record, { type: 'image', size: file.size, crc32: file.crc32 }) ? record.blob : null;
      } catch { return null; }
    },
    seen: (url, file) => { if (file) engine?.seen(url, { size: file.size, crc: file.crc32 }); },
    recheck: url => engine?.recheck(url).catch(() => {}),
  };
  addEventListener('cinefexmediacacheready', () => archive.controls(), { once: true });
})();
