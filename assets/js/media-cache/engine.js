/* RD-13 production cache: lanes, transfers and global session. No DOM: everything external is injected. */
(function (root, factory) {
  const api = factory(typeof module === 'object' && module.exports ? require('./storage.js') : root.CinefexMediaCacheStorage);
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.CinefexMediaCacheEngine = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function (Storage) {
  'use strict';
  const MAX_ASSET = 10 * 1024 * 1024, RESERVE = 16 * 1024 * 1024, GB = 1e9, STALL = 60000, CLEAR_WAIT = 30000, SKIP_LIMIT = 5;
  const PREFIX = 'cinefex-media-cache-';
  // Strict priority: a lane gets the single slot only when every lane before it is empty.
  const LANES = ['reader', 'seen', 'prefetch', 'covers', 'global'];
  // What the diagnostics count: the images just shown (`seen`) belong to the covers or to the issue they are from.
  const CATEGORIES = LANES.filter(lane => lane !== 'seen');
  const EVENTS = ['cached', 'transfers', 'shared', 'completed', 'aborted', 'failed', 'bytes'];
  const { fail } = Storage;

  const table = Uint32Array.from({ length: 256 }, (_, n) => { for (let i = 0; i < 8; i++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  async function crc32(blob) {
    let c = 0xffffffff;
    const reader = blob.stream().getReader();
    for (;;) {
      const { done, value } = await reader.read();
      if (done) return (c ^ 0xffffffff) >>> 0;
      for (const byte of value) c = table[(c ^ byte) & 255] ^ (c >>> 8);
    }
  }

  function assetType(url) {
    if (typeof url !== 'string' || !url.startsWith('https://archive.org/')) return null;
    if (/\.(png|jpe?g)(?:[?#]|$)/i.test(url)) return 'image';
    return /\.(otf|ttf|woff2?)(?:[?#]|$)/i.test(url) ? 'font' : null;
  }
  function makeItem(url, size, crc) {
    const type = assetType(url);
    return type && Number.isSafeInteger(size) && size > 0 && Number.isInteger(crc) ? { url, type, size, crc32: crc >>> 0 } : null;
  }
  // `ISSUE.localAssets` already carries size and CRC32, so a visited issue needs no catalogue.
  function issueItems(assets) {
    const items = new Map();
    for (const [url, meta] of Object.entries(assets || {})) {
      const item = makeItem(url, meta?.size, meta?.crc);
      if (item && item.size <= MAX_ASSET) items.set(url, item);
    }
    return items;
  }
  // Printed page in the file name; -1 when it has none (covers, advertising, icons).
  const pageNumber = url => Number(/[-_]p(\d+)[^/]*$/i.exec(url)?.[1] ?? -1);
  // Fonts, then the page being read, the following ones, the previous ones and finally files without a page.
  function fromPage(items, current) {
    const distance = item => {
      if (item.type === 'font') return -1;
      const n = pageNumber(item.url);
      if (n < 0) return 1e6;
      return n >= current ? n - current : 1e5 + current - n;
    };
    return [...items].map(item => [distance(item), item]).sort((a, b) => a[0] - b[0]).map(pair => pair[1]);
  }
  function mimeAllowed(item, mime) {
    // Archive.org has no reliable type for fonts inside a ZIP: size and CRC32 identify them.
    if (item.type === 'font') return true;
    return /\.png(?:[?#]|$)/i.test(item.url) ? mime === 'image/png' : mime === 'image/jpeg' || mime === 'image/jpg';
  }

  async function readBody(response, item, stalled) {
    const expected = item.size;
    if (typeof response.body?.getReader !== 'function') throw fail('Streaming unavailable', 'STREAM');
    const reader = response.body.getReader(), chunks = [];
    let received = 0;
    try {
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        stalled();
        received += value.byteLength;
        if (received > expected || received > MAX_ASSET) throw fail('More bytes than declared', 'SIZE');
        chunks.push(value);
      }
    } catch (error) { try { await reader.cancel(); } catch {} throw error; }
    if (received !== expected) throw fail(`Received ${received} of ${expected} bytes`, 'SIZE');
    return new Blob(chunks, { type: item.type === 'font' ? 'font/otf' : response.headers.get('content-type') || '' });
  }

  function createEngine(deps) {
    const { store, prefs, loadJSON, folderStatus, setLookup } = deps;
    const request = deps.fetch || ((...args) => fetch(...args));
    const estimate = deps.estimate || (async () => null);
    const later = deps.setTimeout || setTimeout, cancelLater = deps.clearTimeout || clearTimeout;
    const idle = deps.idle || (work => later(work, 0));
    // Optional, unused by the production Reader: files that something else is already downloading, and the pack a file
    // comes in (a missing pack is one error, however many images it holds).
    const deferred = (url, lane) => !!deps.deferred?.(url, lane), groupOf = url => deps.groupOf?.(url);
    const lease = store.lease(deps.owner);
    const lanes = Object.fromEntries(LANES.map(name => [name, new Map()]));
    const tokens = { reader: 0, seen: 0, prefetch: 0, covers: 0, global: 0 };
    const built = new Set(), stopped = new Set(), failed = new Set(), checked = new Set(), distrusted = new Set();
    const troubles = new Map(), resting = new Set(); let skippedInRow = 0, skippedGroup; // Files that keep failing wait aside while the others go on.
    const listeners = new Set();
    let ready = false, suspended = false, folderPending = false, clearing = false, trimNeeded = false;
    let active = null, pumping = null, again = false, retryTimer = null, attempts = 0, lastError = null;
    let progress = { completed: 0, bytes: 0 }, index = null, covers = null, coversDone = new Set();
    let issue = { number: 0, items: new Map() }, pageUrls = [], position = 0, reclaimed = null, page = { total: 0, tracked: 0, verified: 0 };
    const metrics = readMetrics();
    // Session averages for the pilot: download from Archive.org against a full read from the cache.
    const speed = { remote: { files: 0, ms: 0 }, cache: { files: 0, ms: 0 } };
    const timed = (source, since) => { speed[source].files++; speed[source].ms += performance.now() - since; };

    const get = (key, fallback = '') => prefs.get(PREFIX + key) ?? fallback;
    const put = (key, value) => prefs.set(PREFIX + key, String(value));
    const on = key => get(key) === '1';
    const globalState = () => get('globalState', 'not_started');
    const setGlobalState = state => { if (globalState() !== state) put('globalState', state); };
    const budget = () => Math.max(1, Math.min(8, Number(get('budget', '6')) || 6)) * GB;
    // Reading uses the cache with Prefetch, or with the global download unless it is paused.
    // A stop for lack of space is not a pause: reading goes on and may replace old files.
    const cacheOn = () => on('prefetch') || (on('global') && (['running', 'completed'].includes(globalState()) || (globalState() === 'paused' && get('limit') !== '')));
    // Why the last bulk download stopped: '', 'budget' (chosen limit) or 'browser' (browser storage).
    const setLimit = reason => { if (get('limit') !== reason) put('limit', reason); };
    const local = () => { const s = folderStatus(); return folderPending || !!(s.connected || s.needsPermission) || on('folder'); };
    // Another tab is emptying the cache: nothing may be written until it has finished (or was closed halfway).
    const clearedElsewhere = () => !clearing && Date.now() - (Number(get('clearing', '0')) || 0) < CLEAR_WAIT;
    const halted = () => !ready || suspended || clearing || clearedElsewhere() || local();
    function waitForClear() {
      if (!clearedElsewhere()) return;
      abort('clear');
      later(() => apply(), CLEAR_WAIT + 100);
    }
    const enabled = lane => !stopped.has(lane) && (lane === 'reader' || lane === 'prefetch' ? cacheOn() : lane === 'seen' ? cacheOn() || enabled('covers') : lane === 'covers' ? on('covers') : on('global') && globalState() === 'running');

    function readMetrics() {
      let saved = {};
      try { saved = JSON.parse(prefs.get(PREFIX + 'diagnostics') || '{}') || {}; } catch {}
      return Object.fromEntries(CATEGORIES.map(lane => [lane, Object.fromEntries(EVENTS.map(event => [event, Number(saved[lane]?.[event]) || 0]))]));
    }
    const category = (lane, url) => lane !== 'seen' ? lane : issue.items.has(url) && !covers?.has(url) ? 'prefetch' : 'covers';
    function metric(lane, event, amount = 1) {
      if (!amount) return;
      metrics[lane][event] += amount;
      put('diagnostics', JSON.stringify(metrics));
    }
    function emit() { for (const listener of listeners) listener(); }
    function setError(code, detail) { lastError = code ? { code, detail: String(detail || '') } : null; emit(); }

    function peek() {
      for (const lane of LANES) if (enabled(lane)) for (const item of lanes[lane].values()) if (!resting.has(item.url) && !deferred(item.url, lane)) return { lane, item };
      return null;
    }
    const rank = lane => LANES.indexOf(lane);
    const laneOf = url => LANES.find(lane => enabled(lane) && lanes[lane].has(url));
    function abort(reason) { if (active && !active.controller.signal.aborted) { active.reason = reason; active.controller.abort(); } }
    function drop(url) { for (const lane of LANES) lanes[lane].delete(url); }

    // Keeps the single transfer aligned with the queues: shared, preempted or dropped.
    function reconsider() {
      if (active) {
        const lane = laneOf(active.item.url), next = peek();
        const finishing = active.lane === 'global' && globalState() === 'paused' && !local();
        if (!lane && !finishing) abort('dropped');
        else if (next && next.item.url !== active.item.url && rank(next.lane) < rank(lane || active.lane)) abort('preempted');
        else if (lane && rank(lane) < rank(active.lane) && !active.shared) { active.shared = true; metric(category(lane, active.item.url), 'shared'); }
      }
      pump();
    }

    async function loadIndex() {
      if (index) return index;
      const data = await loadJSON('manifest-index.json');
      if (data?.schemaVersion !== 1 || !Array.isArray(data.shards) || !data.shards.length || !data.sharedAssets || !data.covers) throw fail('Invalid catalogue index', 'CATALOGUE');
      return index = data;
    }
    async function loadCovers() {
      if (covers) return covers;
      const data = await loadJSON((await loadIndex()).covers), map = new Map();
      for (const a of data?.assets || []) { const item = makeItem(a.url, a.size, a.crc32); if (item) map.set(a.url, item); }
      if (data?.schemaVersion !== 1 || map.size !== data.count) throw fail('Invalid cover catalogue', 'CATALOGUE');
      return covers = map;
    }

    async function fillLane(lane, source) {
      const token = ++tokens[lane];
      built.add(lane);
      try {
        const items = await source();
        const stored = await store.present([...items.keys()]);
        if (token !== tokens[lane] || halted() || !built.has(lane)) return;
        if (lane === 'covers') coversDone = new Set(stored);
        lanes[lane].clear();
        // Sorted here because the page may have changed while the files were being looked up.
        for (const item of lane === 'prefetch' ? fromPage(items.values(), position) : items.values()) if (!stored.has(item.url) && !failed.has(item.url)) lanes[lane].set(item.url, item);
        metric(lane, 'cached', stored.size);
        emit();
        reconsider();
      } catch (error) {
        if (token !== tokens[lane]) return;
        built.delete(lane);
        failure(error, lane);
      }
    }
    function emptyLane(lane) { tokens[lane]++; built.delete(lane); lanes[lane].clear(); }
    // Another issue was opened: the catalogue goes on from there. The file being downloaded keeps its place.
    function reorderGlobal() {
      const current = active && lanes.global.get(active.item.url);
      emptyLane('global');
      if (current) lanes.global.set(current.url, current);
    }

    const prefetchItems = async () => {
      const items = new Map(issue.items);
      // Images used only by a ReadingView: listed in the index, not in localAssets.
      for (const a of (await loadIndex()).extras || []) if (a.issues?.includes(issue.number)) { const item = makeItem(a.url, a.size, a.crc32); if (item) items.set(a.url, item); }
      issue.items = items;
      return items;
    };

    async function fillReader() {
      const token = ++tokens.reader, urls = pageUrls.slice();
      built.add('reader');
      lanes.reader.clear();
      const items = urls.map(url => issue.items.get(url) || covers?.get(url)).filter(Boolean);
      const next = { total: urls.length, tracked: items.length, verified: 0 };
      const missing = [], verified = [];
      try {
        for (const item of items) {
          const record = await store.get(item.url);
          if (token !== tokens.reader || halted()) return;
          if (Storage.matches(record, item)) { next.verified++; verified.push(item); continue; }
          if (record) await store.remove([item.url], () => !local());
          missing.push(item);
        }
        if (token !== tokens.reader || halted()) return;
        for (const item of missing) if (!failed.has(item.url)) lanes.reader.set(item.url, item);
        page = next;
        metric('reader', 'cached', verified.length);
        emit();
        reconsider();
        checkBytes(verified.filter(item => !checked.has(item.url)), token);
      } catch (error) { if (token === tokens.reader) failure(error, 'reader'); }
    }
    // Re-reads the stored bytes once per session, one file at a time and only when the page is idle.
    function checkBytes(items, token) {
      const item = items.shift();
      if (!item) return;
      idle(async () => {
        if (token !== tokens.reader || halted()) return;
        try {
          const since = performance.now(), record = await store.get(item.url);
          let sound = false;
          try { sound = !!record && await crc32(record.blob) === item.crc32; } catch {}
          if (token !== tokens.reader || halted()) return;
          checked.add(item.url);
          if (sound) timed('cache', since);
          if (record && !sound) { await store.remove([item.url], () => !local()); await refreshProgress(); fillReader(); return; }
        } catch { return; }
        checkBytes(items, token);
      });
    }

    // Loads one catalogue part at a time; false when nothing is left to download.
    // The issues after the last one opened come first, up to the end, then the catalogue starts again from issue 1.
    async function advanceGlobal() {
      const data = await loadIndex(), from = Number(get('from', '1')) || 1;
      const first = Math.max(0, data.shards.findIndex(shard => from >= shard.issueStart && from <= shard.issueEnd));
      const split = data.shards[first]?.issueStart < from; // The first part also holds earlier issues: they are read last.
      const order = [data.sharedAssets, ...data.shards.slice(first), ...data.shards.slice(0, first)].map(part => part.path || part);
      if (split) order.push(data.shards[first].path);
      const done = new Set(get('done').split(',').filter(Boolean));
      const finished = path => { done.add(path); put('done', [...done].join(',')); };
      for (const [index, path] of order.entries()) {
        if (done.has(path)) continue;
        const token = ++tokens.global;
        const document = await loadJSON(path);
        if (document?.schemaVersion !== 1 || !Array.isArray(document.assets)) throw fail('Invalid catalogue part', 'CATALOGUE');
        const items = new Map();
        for (const a of document.assets) { const item = makeItem(a.url, a.size, a.crc32); if (item) items.set(a.url, { ...item, issues: a.issues }); }
        const stored = await store.present([...items.keys()]);
        if (token !== tokens.global || halted() || !enabled('global')) return true;
        metric('global', 'cached', stored.size);
        let pending = [...items.values()].filter(item => !stored.has(item.url) && !failed.has(item.url));
        if (!pending.length) { finished(path); continue; }
        const issueOf = item => Math.min(...(item.issues || []).filter(n => !split || index !== 1 || n >= from));
        if (split && index === 1) pending = pending.filter(item => issueOf(item) !== Infinity);
        if (!pending.length) continue;
        const pages = new Map(fromPage(pending, 0).map((item, place) => [item, place]));
        pending.sort((a, b) => (issueOf(a) - issueOf(b) || 0) || pages.get(a) - pages.get(b));
        lanes.global.clear();
        for (const item of pending) lanes.global.set(item.url, item);
        return true;
      }
      return false;
    }

    async function refreshProgress() { progress = await store.progress(); emit(); }
    const guard = () => !local() && !suspended;

    const issueUse = () => { try { return JSON.parse(get('issueUse', '{}')) || {}; } catch { return {}; } };
    function markOpened() { if (issue.number) put('issueUse', JSON.stringify({ ...issueUse(), [issue.number]: Date.now() })); }
    // Files of issues never opened go first, then issues by last opening, then covers and fonts.
    function evictionRank() {
      const use = issueUse();
      return ({ url, issues, lastUsed }) => {
        if (covers?.has(url) || assetType(url) === 'font') return [2, 0];
        if (!issues?.length) return [1, lastUsed]; // Saved before issues were recorded.
        const opened = Math.max(...issues.map(n => use[n] || 0));
        return opened ? [1, opened] : [0, 0];
      };
    }
    // Only the page and the issue being read may replace other files.
    const mayReplace = url => ['reader', 'prefetch'].includes(laneOf(url)) || (cacheOn() && issue.items.has(url));
    const reading = () => new Set([...pageUrls, ...issue.items.keys()]);

    async function makeRoom(needed, keep, reason = 'budget') {
      await loadCovers().catch(() => {}); // Without the list covers only lose their precedence.
      let freed = 0;
      try { freed = await store.evict(needed, keep, evictionRank(), guard, cancel => { cancelWrite = cancel; }); } finally { cancelWrite = null; }
      if (freed) {
        put('done', '');
        if (['running', 'completed'].includes(globalState())) { setLimit(reason); setGlobalState('paused'); }
        if (covers) coversDone = await store.present([...covers.keys()]);
      }
      await refreshProgress();
      return freed;
    }
    let cancelWrite = null;

    // Bytes missing for `size`, against the chosen limit and the space the browser grants.
    async function shortage(size, reserve = RESERVE) {
      const overBudget = (await store.progress()).bytes + size - budget();
      const space = await estimate();
      let overQuota = 0;
      if (Number.isFinite(space?.quota) && Number.isFinite(space?.usage)) {
        // Browsers update `usage` late: count what was just freed, or every file would evict again.
        const late = reclaimed && Date.now() < reclaimed.until ? Math.max(0, reclaimed.bytes - Math.max(0, reclaimed.usage - space.usage)) : 0;
        overQuota = size + reserve - (space.quota - space.usage + late);
      }
      return { bytes: Math.max(0, overBudget, overQuota), reason: overBudget > 0 ? 'budget' : 'browser', usage: space?.usage };
    }
    async function ensureRoom(item) {
      const needed = await shortage(item.size);
      if (!needed.bytes) return;
      if (!mayReplace(item.url)) throw Object.assign(fail('No free space', 'LIMIT'), { reason: needed.reason });
      const freed = await makeRoom(needed.bytes, new Set([item.url, ...reading()]), needed.reason);
      if (needed.reason === 'browser' && freed) reclaimed = { bytes: freed, usage: needed.usage, until: Date.now() + 60000 };
      if (freed < needed.bytes) throw Object.assign(fail('Not enough space', needed.reason === 'budget' ? 'LIMIT' : 'QUOTA'), { reason: needed.reason });
    }

    // An image just shown on screen, on any page: stored right away, ahead of the rest of the issue.
    async function seen(url, meta) {
      if (halted() || failed.has(url)) return;
      await loadCovers().catch(() => {}); // Tells covers from the other images.
      if (halted()) return;
      const item = issue.items.get(url) || makeItem(url, meta?.size, meta?.crc);
      if (!item || lanes.reader.has(url) || active?.item.url === url) return;
      // With only the covers option on, nothing but covers is stored.
      if (!cacheOn() && (!enabled('covers') || !covers?.has(url))) return;
      if (Storage.matches(await store.get(url), item) || halted()) return;
      lanes.seen.set(url, item);
      emit();
      reconsider();
    }

    async function transfer(job) {
      const { item, lane, controller } = job, { signal } = controller;
      const generation = await store.generation();
      if (!mayReplace(item.url)) {
        // Bulk downloads use free space only, and check before downloading.
        const needed = await shortage(item.size, RESERVE * 2);
        if (needed.bytes) throw Object.assign(fail('No free space', 'LIMIT'), { reason: needed.reason });
      }
      if (signal.aborted) throw fail('Cancelled', 'STALE');
      let timer = null, stalledOut = false;
      const watch = () => { cancelLater(timer); timer = later(() => { stalledOut = true; controller.abort(); }, STALL); };
      let blob;
      const since = performance.now();
      try {
        watch();
        const response = await request(item.url, {
          mode: 'cors', credentials: 'omit', signal,
          // The copy the browser has just shown is reused; after a failure the file comes from Archive.org again.
          cache: distrusted.has(item.url) ? 'reload' : 'force-cache',
        });
        if (response.type === 'opaque') throw fail('Opaque response', 'OPAQUE');
        if (!response.ok) throw fail(`HTTP ${response.status}`, response.status === 429 || response.status >= 500 ? 'NETWORK' : 'HTTP');
        const mime = (response.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
        if (!mimeAllowed(item, mime)) throw fail(`Unexpected type ${mime || 'none'}`, 'MIME');
        blob = await readBody(response, item, watch);
        timed('remote', since);
      } catch (error) {
        if (stalledOut) throw fail('Transfer stalled', 'NETWORK');
        if (signal.aborted) throw fail('Cancelled', 'STALE');
        throw error.code && typeof error.code === 'string' ? error : fail(error.message, 'NETWORK');
      } finally { cancelLater(timer); }
      if (await crc32(blob) !== item.crc32) throw fail('CRC32 mismatch', 'CRC');
      if (signal.aborted || local()) throw fail('Cancelled', 'STALE');
      await ensureRoom(item);
      if (signal.aborted || local()) throw fail('Cancelled', 'STALE');
      const save = async () => {
        const issues = item.issues || (issue.items.has(item.url) ? [issue.number] : []);
        try { await store.commit({ ...item, issues }, blob, generation, () => guard() && !signal.aborted, cancel => { cancelWrite = cancel; }); } finally { cancelWrite = null; }
      };
      try { await save(); } catch (error) {
        // The browser can refuse even when its estimate was fine: free some more once, only for what is being read.
        if (error.name !== 'QuotaExceededError') throw error;
        if (!mayReplace(item.url)) throw Object.assign(fail('No free space', 'LIMIT'), { reason: 'browser' });
        if (!await makeRoom(Math.max(item.size * 2, RESERVE), new Set([item.url, ...reading()]), 'browser')) throw error;
        if (signal.aborted || local()) throw fail('Cancelled', 'STALE');
        await save();
      }
      if (lane === 'global') store.forget();
    }

    function failure(error, lane, item) {
      const code = error.name === 'QuotaExceededError' ? 'QUOTA' : typeof error.code === 'string' ? error.code : 'DB';
      if (code === 'STALE' || error.name === 'AbortError') return;
      if (code === 'LIMIT') {
        // An expected state, not an error.
        if (lane === 'seen') lanes.seen.delete(item?.url);
        else if (lane === 'global') { setLimit(error.reason); setGlobalState('paused'); lanes.global.clear(); } else stopped.add(lane);
        emit();
        return;
      }
      const damaged = !!item && ['MIME', 'SIZE', 'CRC', 'HTTP', 'OPAQUE'].includes(code);
      const group = damaged ? groupOf(item.url) : undefined;
      if (damaged && lane === 'global' && ((group !== undefined && group === skippedGroup) || ++skippedInRow < SKIP_LIMIT)) {
        skippedGroup = group;
        // One bad file is skipped and counted. Many in a row mean Archive.org is not answering properly: stop below.
        failed.add(item.url);
        drop(item.url);
        emit();
        return;
      }
      setError(code, error.message);
      if (code === 'NETWORK') {
        // To the back of its own lane, so one unavailable file cannot hold up the others.
        if (item && lanes[lane].delete(item.url)) lanes[lane].set(item.url, item);
        if (item) rest(item.url);
        scheduleRetry();
        return;
      }
      if (damaged) { failed.add(item.url); drop(item.url); } else if (lane !== 'global') stopped.add(lane);
      if (lane === 'global') { skippedInRow = 0; skippedGroup = undefined; setGlobalState('paused'); lanes.global.clear(); }
      emit();
    }
    function rest(url) {
      const times = (troubles.get(url) || 0) + 1;
      troubles.set(url, times);
      resting.add(url);
      later(() => { if (resting.delete(url)) pump(); }, Math.min(600000, 10000 * 2 ** times));
    }
    function scheduleRetry(delay) {
      if (retryTimer !== null) return;
      const wait = delay ?? Math.min(60000, 3000 * 2 ** attempts++);
      retryTimer = later(() => { retryTimer = null; if (!halted()) apply(); }, wait);
    }
    function cancelRetry() { if (retryTimer !== null) { cancelLater(retryTimer); retryTimer = null; } }
    function retryNow() {
      cancelRetry();
      resting.clear();
      attempts = 0;
      if (!halted()) apply();
    }

    // Space is never freed while every option is off; a pending reduction waits for one to be turned on.
    const trimDue = () => trimNeeded && ['covers', 'prefetch', 'global'].some(on);
    const hasWork = () => trimDue() || !!peek() || (enabled('global') && !lanes.global.size);
    function pump() {
      if (halted() || retryTimer !== null || !hasWork()) return;
      if (pumping) { again = true; return; }
      pumping = work().catch(error => failure(error, 'global')).finally(() => { pumping = null; emit(); if (again) { again = false; pump(); } });
    }
    async function work() {
      if (!await lease.acquire()) { scheduleRetry(3000); return; }
      let lost = false;
      const lose = () => { lost = true; abort('lease'); };
      const beat = setInterval(() => lease.renew().then(held => { if (!held) lose(); }, lose), 5000);
      beat.unref?.();
      try {
        while (!halted() && retryTimer === null) {
          if (lost) { scheduleRetry(3000); break; }
          again = false;
          if (trimDue()) {
            trimNeeded = false;
            const over = (await store.progress()).bytes - budget();
            if (over > 0) await makeRoom(over, reading());
            continue;
          }
          const next = peek();
          if (!next) {
            if (!enabled('global') || lanes.global.size) break; // Resting files resume by themselves.
            if (await advanceGlobal()) continue;
            put('done', '');
            setGlobalState('completed');
            break;
          }
          await take(next);
          await new Promise(resolve => later(resolve, 0));
        }
      } finally {
        clearInterval(beat);
        await lease.release().catch(() => {});
      }
    }
    async function take({ lane, item }) {
      if (Storage.matches(await store.get(item.url), item)) { completed(item.url); return; }
      if (halted() || !laneOf(item.url)) return;
      active = { lane, item, controller: new AbortController(), shared: false };
      const kind = category(lane, item.url);
      metric(kind, 'transfers');
      emit();
      const job = active;
      try {
        try { await transfer(job); } catch (error) {
          const retry = !distrusted.has(item.url) && !job.controller.signal.aborted;
          if (['NETWORK', 'HTTP', 'MIME', 'SIZE', 'CRC'].includes(error.code)) distrusted.add(item.url);
          if (!retry || !['HTTP', 'MIME', 'SIZE', 'CRC'].includes(error.code)) throw error;
          await transfer(job); // The browser's copy may be the damaged one.
        }
        skippedInRow = 0; skippedGroup = undefined;
        distrusted.delete(item.url); troubles.delete(item.url);
        metric(kind, 'completed');
        metric(kind, 'bytes', item.size);
        attempts = 0;
        lastError = null;
        checked.add(item.url);
        completed(item.url);
        await refreshProgress();
      } catch (error) {
        metric(kind, error.code === 'STALE' || error.name === 'AbortError' ? 'aborted' : error.code === 'LIMIT' ? 'aborted' : 'failed');
        failure(error, laneOf(item.url) || lane, item);
      } finally { active = null; }
    }
    function completed(url) {
      drop(url);
      if (covers?.has(url)) coversDone.add(url);
      if (pageUrls.includes(url)) page = { ...page, verified: Math.min(page.tracked, page.verified + 1) };
      emit();
    }

    // Idempotent: brings lanes, lookup flag and transfer in line with preferences, page and folder.
    function apply() {
      if (!ready) return;
      const blocked = local();
      if (blocked) {
        if (globalState() === 'running') setGlobalState('paused');
        abort('folder');
        cancelWrite?.(fail('Local folder active', 'STALE', 'AbortError'));
        LANES.forEach(emptyLane);
      }
      setLookup(!blocked && (cacheOn() || on('covers')));
      if (!blocked && !suspended && !clearing) {
        if (!enabled('seen')) emptyLane('seen');
        else if (!cacheOn()) for (const url of [...lanes.seen.keys()]) if (!covers?.has(url)) lanes.seen.delete(url);
        if (!enabled('covers')) emptyLane('covers'); else if (!built.has('covers')) fillLane('covers', loadCovers);
        if (!enabled('prefetch') || !issue.number) emptyLane('prefetch'); else if (!built.has('prefetch')) fillLane('prefetch', prefetchItems);
        if (!enabled('reader') || !pageUrls.length) emptyLane('reader'); else if (!built.has('reader')) fillReader();
        if (!enabled('global')) emptyLane('global');
        reconsider();
      }
      emit();
    }

    return {
      GB,
      subscribe(listener) { listeners.add(listener); return () => listeners.delete(listener); },
      async start({ resumed = false } = {}) {
        // After a close, crash or reload the global download waits for an explicit resume.
        if (globalState() === 'running' && (!on('global') || (!resumed && !await lease.heldElsewhere()))) setGlobalState(on('global') ? 'paused' : 'stopped');
        progress = await store.progress();
        trimNeeded = progress.bytes > budget(); // A reduction interrupted by closing the page.
        // The global download used to skip the covers: check the whole catalogue again once.
        if (get('catalogue') !== '2') {
          put('catalogue', '2'); put('done', '');
          if (globalState() === 'completed') setGlobalState('paused');
        }
        ready = true;
        waitForClear();
        apply();
      },
      setIssue(number, assets) {
        issue = { number: number || 0, items: number ? issueItems(assets) : new Map() };
        pageUrls = [];
        page = { total: 0, tracked: 0, verified: 0 };
        position = 0;
        markOpened();
        stopped.delete('prefetch'); stopped.delete('reader');
        emptyLane('prefetch'); emptyLane('reader');
        if (number && String(number) !== get('from', '1')) { put('from', number); reorderGlobal(); }
        apply();
      },
      setPage(urls) {
        pageUrls = [...new Set([...(urls || [])].filter(url => typeof url === 'string'))];
        page = { total: pageUrls.length, tracked: 0, verified: 0 };
        const next = pageUrls.map(pageNumber).find(n => n >= 0);
        if (next !== undefined && next !== position) {
          position = next;
          const pending = fromPage(lanes.prefetch.values(), position);
          lanes.prefetch.clear();
          for (const item of pending) lanes.prefetch.set(item.url, item);
        }
        markOpened();
        stopped.delete('reader');
        emptyLane('reader');
        for (const url of pageUrls) resting.delete(url); // Opening the page again is a new attempt.
        cancelRetry();
        apply();
      },
      setCovers(value) {
        put('covers', value ? 1 : 0);
        stopped.delete('covers'); emptyLane('covers'); apply();
      },
      setPrefetch(value) { put('prefetch', value ? 1 : 0); stopped.delete('prefetch'); apply(); },
      setGlobal(value) {
        put('global', value ? 1 : 0);
        failed.clear(); setLimit(''); stopped.delete('prefetch'); put('done', '');
        lanes.global.clear();
        setGlobalState(value ? 'running' : 'stopped');
        if (value) lastError = null;
        apply();
      },
      pause() { if (globalState() === 'running') setGlobalState('paused'); apply(); },
      resume() {
        if (!on('global') || local() || globalState() === 'running' || globalState() === 'completed') return;
        if (failed.size) put('done', '');
        failed.clear(); setLimit(''); lastError = null;
        setGlobalState('running');
        retryNow();
      },
      setBudget(value) {
        const before = budget();
        put('budget', Math.max(1, Math.min(8, Math.round(Number(value)) || 6)));
        if (budget() < before) { if (progress.bytes > budget()) { if (globalState() === 'running') { setLimit('budget'); setGlobalState('paused'); } trimNeeded = true; } } else if (budget() > before) stopped.clear(); // The catalogue still waits for «Riprendi».
        apply();
      },
      // `pending` covers the time between the click on «File locali» and the end of its scan.
      folderChanged(pending = false) {
        folderPending = pending;
        const s = folderStatus();
        put('folder', pending || s.connected || s.needsPermission ? 1 : 0);
        apply();
      },
      // Another tab changed a shared preference.
      sync(key) {
        if (!key?.startsWith(PREFIX)) return;
        const name = key.slice(PREFIX.length);
        if (name === 'clearing') waitForClear();
        if (name === 'from') reorderGlobal();
        if (name === 'cleared') { LANES.forEach(emptyLane); coversDone.clear(); refreshProgress().catch(() => {}); }
        if (['covers', 'prefetch', 'global', 'globalState', 'limit', 'budget', 'folder', 'clearing', 'from'].includes(name)) apply();
      },
      // The page could not show a stored copy: remove it if it is damaged.
      async recheck(url) {
        const record = await store.get(url);
        if (!record || halted()) return;
        let sound = false;
        try { sound = await crc32(record.blob) === record.crc32; } catch {}
        if (sound || halted()) return;
        await store.remove([url], guard);
        coversDone.delete(url);
        await refreshProgress();
      },
      seen: (url, meta) => seen(url, meta).catch(() => {}),
      retryNow,
      total: async () => (await loadIndex()).uniqueAssetCount,
      // For the count shown in the panel, also while the covers are not being downloaded.
      async listCovers() {
        const list = await loadCovers();
        coversDone = await store.present([...list.keys()]);
        emit();
      },
      refresh: () => refreshProgress().catch(() => {}),
      suspend() { suspended = true; abort('navigation'); if (clearing) put('clearing', 0); },
      wake() { if (!suspended) return; suspended = false; apply(); },
      async clear() {
        if (clearing) return;
        clearing = true;
        lastError = null;
        // Every option that is on starts again right after; a catalogue paused by the user stays paused.
        const pausedByUser = globalState() === 'paused' && get('limit') === '';
        put('clearing', Date.now());
        LANES.forEach(emptyLane);
        abort('clear');
        emit();
        let held = false, emptied = false;
        try {
          await pumping;
          for (let left = 50; left && !(held = await lease.acquire()); left--) await new Promise(resolve => later(resolve, 500));
          if (!held) { setError('BUSY'); return; }
          await store.clear(await store.generation());
          emptied = true;
          coversDone.clear(); failed.clear(); checked.clear(); stopped.clear(); resting.clear(); troubles.clear(); setLimit(''); reclaimed = null; trimNeeded = false;
          for (const lane of CATEGORIES) for (const event of EVENTS) metrics[lane][event] = 0;
          put('diagnostics', JSON.stringify(metrics));
          put('done', '');
          put('cleared', Date.now());
          page = { ...page, verified: 0 };
        } catch (error) { failure(error, 'covers'); } finally {
          if (held) await lease.release().catch(() => {});
          clearing = false;
          if (emptied) setGlobalState(!on('global') ? 'not_started' : pausedByUser ? 'paused' : 'running');
          put('clearing', 0);
          await refreshProgress().catch(() => {});
          cancelRetry();
          apply();
        }
      },
      snapshot() {
        const s = folderStatus();
        return {
          ready, clearing, skipped: failed.size, limit: get('limit'), coversLimited: stopped.has('covers') && !lastError, error: lastError,
          folder: { connected: !!s.connected, blocked: local() },
          covers: on('covers'), prefetch: on('prefetch'), global: on('global'), globalState: globalState(), budget: budget() / GB,
          completed: progress.completed, bytes: progress.bytes, coversDone: coversDone.size,
          coversTotal: covers?.size || 0, coversBytes: covers ? [...covers.values()].reduce((sum, item) => sum + item.size, 0) : 0,
          page: { ...page, queued: lanes.reader.size, active: !!active && pageUrls.includes(active.item.url) },
          queued: Object.fromEntries(LANES.map(lane => [lane, lanes[lane].size])),
          active: active && { lane: active.lane, url: active.item.url }, metrics, speed,
        };
      },
      settled: async () => { while (pumping) await pumping; },
    };
  }

  return { createEngine, issueItems, makeItem, fromPage, mimeAllowed, crc32, LANES, CATEGORIES, EVENTS, PREFIX, MAX_ASSET };
});
