/* RD-13 production cache: IndexedDB primitives. No DOM, no network. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.CinefexMediaCacheStorage = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const LEASE = 'rd13Lease';
  // Oldest records remembered by one LRU scan: a fixed bound, whatever the cache size.
  const LRU_WINDOW = 2000;

  function fail(message, code, name) {
    const error = Error(message);
    error.code = code;
    if (name) error.name = name;
    return error;
  }

  function open(name, factory) {
    return new Promise((resolve, reject) => {
      const request = (factory || indexedDB).open(name, 1);
      request.onupgradeneeded = () => {
        const d = request.result;
        if (!d.objectStoreNames.contains('assets')) d.createObjectStore('assets', { keyPath: 'url' });
        if (!d.objectStoreNames.contains('meta')) d.createObjectStore('meta', { keyPath: 'key' });
      };
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
      request.onblocked = () => reject(fail('Database blocked', 'DB'));
    });
  }

  function matches(record, item) {
    return !!(record && record.complete && record.blob && record.type === item.type && record.size === item.size &&
      record.blob.size === item.size && record.crc32 === (item.crc32 >>> 0));
  }

  function create(db, options) {
    const clock = options?.clock || Date.now;
    let oldest = [], scannedAt = 0;

    // Runs `work(stores, set, abort)` in one transaction; resolves with the last value passed to `set`.
    function run(names, mode, work, onStart) {
      return new Promise((resolve, reject) => {
        let value, failure = null;
        const tx = db.transaction(names, mode);
        const abort = error => { failure = error; try { tx.abort(); } catch { reject(error); } };
        tx.oncomplete = () => resolve(value);
        tx.onabort = () => reject(failure || tx.error || fail('Transaction aborted', 'DB'));
        tx.onerror = () => {};
        onStart?.(abort);
        const stores = Object.fromEntries(names.map(name => [name, tx.objectStore(name)]));
        try { work(stores, next => { value = next; }, abort); } catch (error) { abort(error); }
      });
    }

    function readProgress(meta, use) {
      const request = meta.get('progress');
      request.onsuccess = () => use(request.result || { key: 'progress', completed: 0, bytes: 0 });
    }

    const generation = () => run(['meta'], 'readonly', ({ meta }, set) => {
      const request = meta.get('generation');
      request.onsuccess = () => set(Number.isSafeInteger(request.result?.value) ? request.result.value : 0);
    });

    // Accounting is updated in the same transaction as every asset, so no scan is needed.
    const progress = () => run(['meta'], 'readonly', ({ meta }, set) => readProgress(meta, p => set({ completed: p.completed, bytes: p.bytes })));

    const get = url => run(['assets'], 'readonly', ({ assets }, set) => {
      const request = assets.get(url);
      request.onsuccess = () => set(request.result || null);
    });

    // Subset of `urls` already stored. Only keys are read, in short transactions.
    async function present(urls) {
      const found = new Set();
      for (let i = 0; i < urls.length; i += 500) {
        await run(['assets'], 'readonly', ({ assets }) => {
          for (const url of urls.slice(i, i + 500)) {
            const request = assets.getKey(url);
            request.onsuccess = () => { if (request.result !== undefined) found.add(url); };
          }
        });
      }
      return found;
    }

    // Blob, metadata and accounting become visible together or not at all.
    const commit = (item, blob, expected, guard, onStart) => run(['assets', 'meta'], 'readwrite', ({ assets, meta }, set, abort) => {
      const request = meta.get('generation');
      request.onsuccess = () => {
        if ((request.result?.value || 0) !== expected) return abort(fail('Cache cleared during transfer', 'STALE', 'AbortError'));
        const previous = assets.get(item.url);
        previous.onsuccess = () => readProgress(meta, p => {
          if (guard && !guard()) return abort(fail('Cache write blocked', 'STALE', 'AbortError'));
          const old = previous.result;
          // A sound copy is never written again, whichever option or tab downloaded it.
          if (matches(old, item)) { set(false); return; }
          p.completed = Math.max(0, p.completed - (old ? 1 : 0)) + 1;
          p.bytes = Math.max(0, p.bytes - (old ? old.size : 0)) + blob.size;
          const now = clock();
          meta.put(p);
          assets.put({ url: item.url, type: item.type, size: blob.size, crc32: item.crc32 >>> 0, blob, issues: item.issues || [], complete: true, verifiedAt: now, lastUsed: now });
          set(true);
        });
      };
    }, onStart);

    // Deletes records. With `expected` (url -> lastUsed) a record used since then is kept.
    const remove = (urls, guard, expected, onStart) => run(['assets', 'meta'], 'readwrite', ({ assets, meta }, set, abort) => {
      let left = urls.length, bytes = 0, completed = 0;
      const removed = [];
      const finish = () => readProgress(meta, p => {
        if (guard && !guard()) return abort(fail('Eviction blocked', 'STALE', 'AbortError'));
        for (const url of removed) assets.delete(url);
        p.completed = Math.max(0, p.completed - completed);
        p.bytes = Math.max(0, p.bytes - bytes);
        meta.put(p);
        set({ urls: removed, bytes });
      });
      if (!left) return finish();
      for (const url of urls) {
        const request = assets.get(url);
        request.onsuccess = () => {
          const old = request.result;
          if (old && (!expected || (old.lastUsed || 0) === expected.get(url))) { removed.push(url); bytes += old.size || 0; completed++; }
          if (!--left) finish();
        };
      }
    }, onStart);

    // `rank(row)` returns [tier, time]; the lowest goes first. A row is { url, issues, lastUsed }.
    const before = (a, b) => a.rank[0] - b.rank[0] || a.rank[1] - b.rank[1] || a.lastUsed - b.lastUsed;
    const scanOldest = (keep, rank) => run(['assets'], 'readonly', ({ assets }, set) => {
      const list = [];
      const trim = () => { list.sort(before); list.length = Math.min(list.length, LRU_WINDOW); };
      const request = assets.openCursor();
      request.onsuccess = () => {
        const cursor = request.result;
        if (!cursor) { trim(); set(list); return; }
        const { url, size, issues, lastUsed = 0 } = cursor.value;
        if (!keep.has(url)) list.push({ url, size, issues, lastUsed, rank: rank({ url, issues, lastUsed }) });
        if (list.length >= LRU_WINDOW * 2) trim();
        cursor.continue();
      };
    });
    // Forgets the last scan, for example after storing files that should go before the ones it found.
    const forget = () => { oldest = []; };

    // Frees at least `bytes`, lowest rank first, never touching `keep`. Returns the bytes actually freed.
    async function evict(bytes, keep, rank, guard, onStart) {
      let freed = 0, scanned = false;
      if (clock() - scannedAt > 300000) forget();
      while (freed < bytes) {
        oldest = oldest.filter(row => !keep.has(row.url));
        // An issue opened after the scan changes the order: scan again.
        if (oldest.some(row => { const now = rank(row); return now[0] !== row.rank[0] || now[1] !== row.rank[1]; })) forget();
        if (!oldest.length) {
          if (scanned) break;
          scanned = true;
          oldest = await scanOldest(keep, rank);
          scannedAt = clock();
          if (!oldest.length) break;
        }
        const batch = [];
        let planned = 0;
        while (oldest.length && freed + planned < bytes && batch.length < 200) {
          const row = oldest.shift();
          batch.push(row);
          planned += row.size;
        }
        const result = await remove(batch.map(row => row.url), guard, new Map(batch.map(row => [row.url, row.lastUsed])), onStart);
        if (result.bytes) scanned = false;
        freed += result.bytes;
      }
      return freed;
    }

    const clear = expected => run(['assets', 'meta'], 'readwrite', ({ assets, meta }, set, abort) => {
      const request = meta.get('generation');
      request.onsuccess = () => {
        const current = request.result?.value || 0;
        if (current !== expected) return abort(fail('Cache generation changed', 'STALE', 'AbortError'));
        const lease = meta.get(LEASE);
        lease.onsuccess = () => {
          oldest = [];
          assets.clear();
          meta.clear();
          meta.put({ key: 'generation', value: current + 1 });
          if (lease.result) meta.put(lease.result);
          set(current + 1);
        };
      };
    });

    // One transfer at a time across tabs.
    function lease(owner, ttl = 20000) {
      const edit = work => run(['meta'], 'readwrite', ({ meta }, set) => {
        const request = meta.get(LEASE);
        request.onsuccess = () => set(work(request.result, meta));
      });
      const take = meta => { meta.put({ key: LEASE, owner, expiresAt: clock() + ttl }); return true; };
      return {
        acquire: () => edit((now, meta) => !now || now.expiresAt <= clock() || now.owner === owner ? take(meta) : false),
        renew: () => edit((now, meta) => now?.owner === owner ? take(meta) : false),
        release: () => edit((now, meta) => { if (now?.owner === owner) meta.delete(LEASE); return true; }),
        heldElsewhere: () => run(['meta'], 'readonly', ({ meta }, set) => {
          const request = meta.get(LEASE);
          request.onsuccess = () => set(!!request.result && request.result.owner !== owner && request.result.expiresAt > clock());
        }),
      };
    }

    return { generation, progress, get, present, commit, remove, evict, forget, clear, lease };
  }

  return { open, create, matches, fail, LRU_WINDOW };
});
