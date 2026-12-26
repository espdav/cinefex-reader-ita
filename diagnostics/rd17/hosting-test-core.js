/* RD-17: measures. No storage, no page code: everything it needs is passed in. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.RD17 = factory();
})(typeof globalThis === 'undefined' ? this : globalThis, () => {
  'use strict';
  const TIMEOUT = 45000, METHODS = ['archive', 'single', 'page', 'range'];
  const table = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xedb88320 : n >>> 1; return n >>> 0; });
  const crc32 = bytes => { let c = 0xffffffff; for (const b of bytes) c = table[(c ^ b) & 255] ^ c >>> 8; return (c ^ 0xffffffff) >>> 0; };
  const median = list => { const a = [...list].sort((x, y) => x - y), m = a.length >> 1; return a.length ? (a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2) : null; };

  function address(value) {
    let url;
    try { url = new URL(/^[a-z]+:\/\//i.test(value.trim()) ? value.trim() : 'https://' + value.trim()); } catch { return null; }
    const local = ['localhost', '127.0.0.1'].includes(url.hostname);
    return local || (url.protocol === 'https:' && /\.(pages|workers)\.dev$/.test(url.hostname)) ? url.origin + '/' : null;
  }

  function create({ fetch, base, decode, now = () => performance.now(), rest = async () => {} }) {
    async function get(url, { headers, expected, partial, cache }) {
      const control = new AbortController(), timer = setTimeout(() => control.abort(), TIMEOUT);
      try {
        const response = await fetch(url, { headers, cache, mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer', signal: control.signal });
        if (partial && response.status === 200) { control.abort(); throw Error('RANGE'); } // The whole pack would follow.
        if (response.status !== (partial ? 206 : 200)) throw Error('HTTP ' + response.status);
        const bytes = new Uint8Array(await response.arrayBuffer());
        if (bytes.length !== expected) throw Error('SIZE');
        return bytes;
      } catch (error) {
        throw control.signal.aborted && error.message !== 'RANGE' ? Error('TIMEOUT') : error;
      } finally { clearTimeout(timer); }
    }
    const sound = (file, bytes) => { if (crc32(bytes) !== file.crc32) throw Error('CRC'); return bytes; };

    // Loads one page the way the Reader needs it: every image downloaded and decoded.
    async function load(method, group, index, cache) {
      const total = group.files.reduce((n, f) => n + f.size, 0), start = now();
      let first = null, received;
      const done = async bytes => { await decode(bytes); first ??= now() - start; return bytes; };
      if (method === 'page') {
        const bytes = await get(base + group.page, { expected: total, cache });
        received = await Promise.all(group.files.map(f => done(bytes.subarray(f.inside, f.inside + f.size))));
      } else received = await Promise.all(group.files.map(async f => done(await get(
        method === 'archive' ? f.url : base + (method === 'single' ? f.name : index.pack),
        { expected: f.size, cache, partial: method === 'range', headers: method === 'range' ? { Range: `bytes=${f.offset}-${f.offset + f.size - 1}` } : undefined }))));
      const time = now() - start;
      if (method !== 'archive') group.files.forEach((f, i) => sound(f, received[i])); // Checked after the clock stops.
      return { time, first, bytes: total };
    }

    async function run({ rounds = 2, onProgress = () => {}, stopped = () => false } = {}) {
      const response = await fetch(base + 'index.json', { cache: 'no-store', mode: 'cors', credentials: 'omit' });
      if (!response.ok) throw Error('HTTP ' + response.status);
      const index = await response.json();
      if (index.schemaVersion !== 1 || !(index.neutral || index.private) || !Array.isArray(index.groups)) throw Error('INDEX');
      // The archive with the real files names the pages to test and has packs only.
      if (index.test) index.groups = index.groups.filter(g => index.test.includes(g.id));
      const results = [], off = new Set(index.pack ? [] : ['single', 'range']), steps = rounds * index.groups.length * METHODS.length;
      let step = 0;
      for (let round = 0; round < rounds; round++) for (const [place, group] of index.groups.entries()) {
        for (let k = 0; k < METHODS.length; k++) {
          if (stopped()) return { results, unsupported: [...off], stopped: true };
          const method = METHODS[(k + place + round) % METHODS.length]; // Nobody always goes first.
          onProgress(++step, steps, group.label);
          if (off.has(method)) continue;
          const entry = { method, round, group: group.id };
          try { Object.assign(entry, await load(method, group, index, 'no-store')); } catch (error) {
            entry.error = error.message;
            if (error.message === 'RANGE') off.add(method);
          }
          results.push(entry);
          await rest();
        }
      }
      return { results, unsupported: [...off], stopped: false };
    }
    return { run, load };
  }

  function summary({ results, unsupported }) {
    const out = {};
    for (const method of METHODS) {
      const mine = results.filter(r => r.method === method), good = mine.filter(r => !r.error);
      out[method] = { pages: good.length, errors: mine.length - good.length, supported: !unsupported.includes(method), median: median(good.map(r => r.time)), first: median(good.map(r => r.first)), worst: good.length ? Math.max(...good.map(r => r.time)) : null, codes: [...new Set(mine.filter(r => r.error).map(r => r.error))] };
    }
    // Compared page by page, only where both succeeded in the same round.
    for (const method of METHODS.slice(1)) {
      const pairs = results.filter(r => r.method === method && !r.error).map(r => [r, results.find(a => a.method === 'archive' && !a.error && a.group === r.group && a.round === r.round)]).filter(p => p[1]);
      out[method].pairs = pairs.length;
      out[method].wins = pairs.filter(([r, a]) => r.time < a.time).length;
      out[method].speedup = median(pairs.map(([r, a]) => a.time / r.time));
    }
    return out;
  }
  return { create, summary, address, crc32, median, METHODS };
});
