/* RD-17 prototype, «Includi video»: videos stored in parts, shared by the page and its Service Worker. No DOM.
   A video is never whole in memory: it arrives as a stream, is written 4 MB at a time and is played from those parts. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.CinefexRD17VideoStore = factory();
})(typeof globalThis === 'undefined' ? this : globalThis, () => {
  'use strict';
  const DATABASE = 'cinefex-rd17-videos-v1', LIMIT = 2e9, PART = 4 * 1048576;
  const table = Uint32Array.from({ length: 256 }, (_, n) => { for (let i = 0; i < 8; i++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const add = (crc, bytes) => { for (let i = 0; i < bytes.length; i++) crc = table[(crc ^ bytes[i]) & 255] ^ (crc >>> 8); return crc >>> 0; };
  const fail = (message, code) => Object.assign(Error(message), { code });

  // The videos of the private archive that the prototype knows: the neutral files that stand in for two clips.
  // `url` is the address on Archive.org, as for the images.
  const FOLDER = 'https://archive.org/download/cinefex_2013/CineFex%20Magazine%202013%2C%20No.%20132-135/CineFex%202013%20No%20132.zip/videos%2F';
  const VIDEOS = Object.freeze([
    { issue: 132, name: 'BW-V1.mp4', file: 'neutral-10mb.mp4', url: FOLDER + 'BW-V1.mp4', size: 10540912, crc32: 660139052 },
    { issue: 132, name: 'CA-V1.mp4', file: 'neutral-40mb-moov-end.mp4', url: FOLDER + 'CA-V1.mp4', size: 41142580, crc32: 3859647408 },
  ]);

  function open(factory) {
    return new Promise((resolve, reject) => {
      const request = (factory || indexedDB).open(DATABASE, 1);
      request.onupgradeneeded = () => { request.result.createObjectStore('videos', { keyPath: 'url' }); request.result.createObjectStore('parts', { keyPath: ['url', 'n'] }); };
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
      request.onblocked = () => reject(fail('Database blocked', 'DB'));
    });
  }
  const whole = url => [[url, 0], [url, Infinity]];
  const matches = (record, video) => !!record && record.size === video.size && record.crc32 === video.crc32;

  function create(db, { clock = Date.now, part = PART, range = (from, to) => IDBKeyRange.bound(from, to) } = {}) {
    const run = (mode, work) => new Promise((resolve, reject) => {
      const tx = db.transaction(['videos', 'parts'], mode); let value, reason = null;
      tx.oncomplete = () => resolve(value);
      tx.onabort = tx.onerror = () => reject(reason || tx.error || fail('Transaction aborted', 'DB'));
      work(tx.objectStore('videos'), tx.objectStore('parts'), next => { value = next; }, error => { reason = error; tx.abort(); });
    });
    const get = url => run('readonly', (videos, _, set) => { const r = videos.get(url); r.onsuccess = () => set(r.result || null); });
    // Few records without files: every video, complete or not.
    const all = () => run('readonly', (videos, _, set) => { const r = videos.getAll(); r.onsuccess = () => set(r.result); });
    const remove = urls => run('readwrite', (videos, parts) => { for (const url of urls) { videos.delete(url); parts.delete(range(...whole(url))); } });
    const clear = () => run('readwrite', (videos, parts) => { videos.clear(); parts.clear(); });

    // The record of a download: the one left halfway, or a new one.
    const begin = (video, fresh) => run('readwrite', (videos, parts, set) => {
      const r = videos.get(video.url);
      r.onsuccess = () => {
        if (!fresh && matches(r.result, video)) { set(r.result); return; }
        const record = { url: video.url, issue: video.issue, size: video.size, crc32: video.crc32, received: 0, parts: 0, crc: 0xffffffff, complete: false, at: clock() };
        parts.delete(range(...whole(video.url))); videos.put(record); set(record);
      };
    });
    // A part and the progress become visible together. A record cleared or changed meanwhile stops the download.
    const append = (record, bytes, crc) => run('readwrite', (videos, parts, set, stop) => {
      const r = videos.get(record.url);
      r.onsuccess = () => {
        const now = r.result;
        if (!now || now.at !== record.at || now.received !== record.received) return stop(fail('Video removed during the download', 'STALE'));
        parts.put({ url: now.url, n: now.parts, blob: new Blob([bytes]) });
        Object.assign(now, { parts: now.parts + 1, received: now.received + bytes.length, crc });
        videos.put(now); set(now);
      };
    });

    // Writes the rest of a video from `stream`. What has arrived stays, except when the content is wrong.
    async function write(record, stream, { alive = () => {}, step = () => {} } = {}) {
      const reader = stream.getReader(), buffer = new Uint8Array(part);
      let used = 0, crc = record.crc;
      const flush = async () => { if (!used) return; const bytes = buffer.slice(0, used); crc = add(crc, bytes); record = await append(record, bytes, crc); used = 0; await step(record); };
      try {
        for (;;) {
          const { done, value } = await reader.read();
          if (done) break;
          alive();
          if (record.received + used + value.length > record.size) { await remove([record.url]); throw fail('More bytes than declared', 'SIZE'); }
          for (let at = 0; at < value.length;) {
            const n = Math.min(part - used, value.length - at);
            buffer.set(value.subarray(at, at + n), used); used += n; at += n;
            if (used === part) { await flush(); alive(); }
          }
        }
        await flush();
      } catch (error) { reader.cancel().catch(() => {}); throw error; }
      if (record.received < record.size) throw fail('Connection closed early', 'NETWORK');
      if ((crc ^ 0xffffffff) >>> 0 !== record.crc32) { await remove([record.url]); throw fail('CRC32 mismatch', 'CRC'); }
      return run('readwrite', (videos, _, set) => { const r = videos.get(record.url); r.onsuccess = () => { if (r.result?.at === record.at) { videos.put({ ...r.result, complete: true }); set(true); } }; });
    }
    // The whole video as one file that points to the stored parts: nothing is read until it is played.
    const blob = video => run('readonly', (videos, parts, set) => {
      const r = videos.get(video.url);
      r.onsuccess = () => {
        if (!r.result?.complete || !matches(r.result, video)) return;
        const list = parts.getAll(range(...whole(video.url)));
        list.onsuccess = () => { const file = new Blob(list.result.map(p => p.blob), { type: 'video/mp4' }); if (file.size === video.size) set(file); };
      };
    });
    return { get, all, remove, clear, begin, write, blob };
  }
  // The issues opened longest ago lose their videos first; `keep` (the current issue) never does.
  function oldest(rows, use, keep) { return rows.filter(r => r.issue !== keep).sort((a, b) => (use[a.issue] || 0) - (use[b.issue] || 0) || a.at - b.at); }
  const bytes = rows => rows.reduce((sum, r) => sum + r.received, 0);
  return { DATABASE, LIMIT, PART, VIDEOS, open, create, matches, oldest, bytes, fail };
});
