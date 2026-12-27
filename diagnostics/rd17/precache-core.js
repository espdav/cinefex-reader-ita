/* RD-17 prototype, «Pre-caching»: what the page and its Service Worker share. No DOM. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.CinefexRD17PrecacheCore = factory();
})(typeof globalThis === 'undefined' ? this : globalThis, () => {
  'use strict';
  // Two groups, so that the images are ready without waiting for the videos: the browser gives nothing until a group is finished.
  const IMAGES = { ID: 'cinefex-rd17-precache', PLAN: 'precachePlan', STATE: 'precacheState' }, VIDEOS = { ID: 'cinefex-rd17-precache-video', PLAN: 'precacheVideoPlan', STATE: 'precacheVideoState' };
  const MAX_BYTES = 500e6, MAX_PACKS = 1500, RESERVE = 32 * 1048576;

  // Records kept next to the cache accounting: «Cancella cache» deletes them with everything else.
  function records(db) {
    const run = (mode, work) => new Promise((resolve, reject) => {
      const tx = db.transaction('meta', mode); let value;
      tx.oncomplete = () => resolve(value);
      tx.onabort = tx.onerror = () => reject(tx.error);
      work(tx.objectStore('meta'), next => { value = next; });
    });
    return {
      get: key => run('readonly', (meta, set) => { const r = meta.get(key); r.onsuccess = () => set(r.result || null); }),
      put: record => run('readwrite', meta => { meta.put(record); }),
      remove: key => run('readwrite', meta => { meta.delete(key); }),
      // Changes a record only if it still is the one expected.
      edit: (key, at, change) => run('readwrite', (meta, set) => { const r = meta.get(key); r.onsuccess = () => { if (r.result?.at !== at) return; const next = change(r.result); next ? meta.put(next) : meta.delete(key); set(true); }; }),
    };
  }

  const issueOf = group => Number(/^(\d+)-/.exec(group.id)?.[1]) || 0;
  // The order of the global download: files used everywhere, the issues from the last opened one on, then the earlier ones.
  function inOrder(groups, from) {
    const place = group => { const n = issueOf(group); return !n ? -1 : n >= from ? n : 1000 + n; };
    return [...groups].sort((a, b) => place(a) - place(b)); // Stable: the pages keep their order.
  }
  // Which active options ask for a pack: the covers, the issue opened last, or the whole catalogue while it is running.
  // Its videos are asked for by «Includi video» only, never by the catalogue.
  function reasons(issue, want, video) {
    return video ? (want.videos && issue === want.issue ? ['videos'] : []) : [['covers', want.covers && !issue], ['prefetch', want.prefetch && !!issue && issue === want.issue], ['global', want.global]].filter(([, asked]) => asked).map(([name]) => name);
  }
  // A pack stays in the group while an option that asked for it is still on, also after another issue has been opened.
  const keeps = (pack, want) => (pack.for || ['global']).some(name => want[name]) || reasons(pack.issue, want, !!pack.video).length > 0;
  // The next packs to download, as long as they fit in the free space and in one group.
  function choose({ groups, want = { global: true }, from, stored, skip = [], free, room = free, videoFree = 0 }) {
    const packs = [];
    let bytes = 0, images = 0, videos = 0, full = false;
    for (const group of inOrder(groups, from)) {
      const video = group.video, asked = reasons(issueOf(group), want, !!video);
      if (!asked.length) continue;
      if (skip.includes(group.page) || group.files.every(f => stored.has(f.url))) continue;
      const size = group.files.reduce((sum, f) => sum + f.size, 0);
      if (video && (bytes + size > room || videos + size > videoFree)) { full = true; continue; }
      if (!video && (bytes + size > room || images + size > free)) { full = true; break; }
      // The issue opened last is always asked for as a whole: with the Reader closed nobody asks for a second group.
      if (packs.length && !asked.includes('prefetch') && !video && (bytes + size > MAX_BYTES || packs.length >= MAX_PACKS)) break;
      bytes += size;
      if (video) { videos += size; packs.push({ page: group.page, name: video.file, issue: video.issue, for: asked, size, files: [], video }); continue; }
      images += size;
      packs.push({ page: group.page, issue: issueOf(group), for: asked, size, files: group.files.map(({ url, size: length, crc32, inside }) => ({ url, size: length, crc32, inside })) });
    }
    return { packs, bytes, full };
  }

  // Runs in the Service Worker when the browser has finished, failed or been stopped, with the Reader open or closed.
  // No plan means that the page has withdrawn it (local folder, clear): nothing is stored.
  async function settle({ ids: { PLAN, STATE } = IMAGES, registration, result, records: meta, store, videos, videoLimit = 0, crc32, clock = Date.now }) {
    const plan = await meta.get(PLAN);
    if (!plan) return null;
    // A stop asked by the page (pause, option off) keeps what has arrived and is not a refusal by the user.
    if (plan.stop) result = 'stopped';
    const out = { key: STATE, at: clock(), result, saved: 0, failed: [...(plan.skip || [])], full: false, tries: result === 'failed' ? (plan.tries || 0) + 1 : 0 };
    const current = async () => (await meta.get(PLAN))?.at === plan.at;
    const bad = pack => { if (!out.failed.includes(pack.page)) out.failed.push(pack.page); };
    let withdrawn = false;
    // Tells the page that the work goes on: storing the videos may take longer than its patience.
    const beat = async () => { if (!await meta.edit(PLAN, plan.at, p => ({ ...p, saving: clock() }))) throw Object.assign(Error('Plan withdrawn'), { code: 'STALE' }); };
    async function film(pack, response) {
      const list = await videos.all(), used = list.reduce((sum, r) => sum + (r.url === pack.video.url ? 0 : r.received), 0);
      if (list.some(r => r.url === pack.video.url && r.complete && r.crc32 === pack.video.crc32)) return;
      if (used + pack.size > videoLimit) return;
      try { if (await videos.write(await videos.begin(pack.video, true), response.body, { step: beat })) out.saved++; } catch (error) {
        if (['CRC', 'SIZE'].includes(error.code)) bad(pack); else if (error.code === 'STALE' || error.name === 'QuotaExceededError') throw error;
      }
    }
    try {
      for (const record of await registration.matchAll()) {
        const pack = plan.packs.find(p => new URL(record.request.url).pathname.endsWith('/' + (p.name || p.page)));
        if (!pack) continue;
        await beat();
        let blob;
        try {
          const response = await record.responseReady;
          if (!response.ok) { if (response.status >= 400 && response.status < 500 && ![401, 403, 429].includes(response.status)) bad(pack); continue; }
          if (pack.video) { await film(pack, response); continue; }
          blob = await response.blob();
        } catch (error) { if (error.code === 'STALE' || error.name === 'QuotaExceededError') throw error;
          if (pack.video && result === 'failed') bad(pack); // Refused by its archive: left to the page, which says why.
          continue; // Not arrived: a later plan asks for it again.
        }
        if (blob.size !== pack.size) { bad(pack); continue; }
        for (const file of pack.files) {
          const font = /\.otf$/i.test(file.url), type = font ? 'font/otf' : /\.png$/i.test(file.url) ? 'image/png' : 'image/jpeg', part = blob.slice(file.inside, file.inside + file.size, type);
          if (await crc32(part) !== file.crc32) { bad(pack); continue; }
          const now = await meta.get(PLAN); // The limit or the plan may have changed meanwhile.
          if (now?.at !== plan.at) { withdrawn = true; return null; }
          if ((await store.progress()).bytes + file.size > now.budget) { out.full = true; break; }
          // A copy of its own: a slice would keep the whole pack on disk.
          await store.commit({ url: file.url, type: font ? 'font' : 'image', size: file.size, crc32: file.crc32, issues: pack.issue ? [pack.issue] : [] }, new Blob([await part.arrayBuffer()], { type }), plan.generation);
          out.saved++;
        }
        if (out.full) break;
      }
    } catch (error) {
      if (error.code === 'STALE') { withdrawn = true; return null; } // The cache was cleared.
      if (error.name === 'QuotaExceededError') out.full = true; else out.error = String(error.message || error);
    } finally {
      if (!withdrawn && await current().catch(() => false)) { await meta.put(out); await meta.edit(PLAN, plan.at, () => null); }
    }
    return out;
  }
  return { ...IMAGES, IMAGES, VIDEOS, RESERVE, records, choose, keeps, inOrder, settle };
});
