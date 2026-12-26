/* RD-17: prepares, on the user's computer, the files of the private archive: the pages of some issues, every cover and the videos.
   They come from Archive.org and are checked against the catalogue. Nothing is sent anywhere: the user uploads the result. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./hosting-test-core.js').crc32);
  else root.CinefexRD17PrivateArchive = factory(root.RD17.crc32);
})(typeof globalThis === 'undefined' ? this : globalThis, crc32 => {
  'use strict';
  const ISSUES = [1, 12, 132], LIMIT = 25 * 1048576; // Cloudflare Pages accepts files up to 25 MiB.
  const TOGETHER = 2e6, MAX_FILES = 20000; // The free plan accepts 20,000 files, sent with carica-cloudflare.mjs.
  // The pages of the speed test: the same as in the neutral archive.
  const TEST = ['1-6', '1-9', '1-13', '1-14', '12-10', '12-12', '12-15', '12-19', '132-17.1', '132-19.1', '132-23.1', '132-31.1'];
  const FIXED = {
    _headers: '/*\n  X-Robots-Tag: noindex\n',
    'index.html': '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Archivio privato</title><p>Archivio privato.</p>\n',
  };

  // `manifests`: the RD-13 lists of each issue; `data`: the data of each issue; `covers`: the RD-13 list of the covers.
  // One pack per page. A file that names no page has a pack of its own, so that nothing is ever downloaded for nothing.
  // The whole archive would have almost 30,000 packs: outside the first three issues, whose packs never change, the
  // parts of one page (17.1, 17.2…) and the files without a page stay together up to 2 MB. It makes about 19,000.
  function groups({ manifests, data, covers }, issues = ISSUES) {
    const out = [], pick = ({ url, size, crc32: crc }) => ({ url, size, crc32: crc });
    for (const issue of issues) {
      const pages = new Map(); let alone = 0;
      for (const file of manifests[issue]) {
        if (file.type !== 'image') continue;
        const page = /[-_]p(\d+(?:\.\d+)?)[^/]*$/i.exec(file.url)?.[1], id = `${issue}-${page || 'x' + ++alone}`;
        if (!pages.has(id)) pages.set(id, { id, label: `Fascicolo ${issue}${page ? ', pagina ' + page : ''}`, files: [] });
        pages.get(id).files.push(pick(file));
      }
      const fonts = Object.entries(data[issue].localAssets || {}).filter(([url]) => /^https:.*\.otf$/i.test(url)).map(([url, m]) => ({ url, size: m.size, crc32: m.crc }));
      if (fonts.length) pages.set('fonts', { id: issue + '-fonts', label: `Fascicolo ${issue}, caratteri`, files: fonts });
      const place = group => parseFloat(group.id.split('-')[1]) || 1e6;
      const sorted = [...pages.values()].sort((a, b) => place(a) - place(b));
      out.push(...ISSUES.includes(issue) ? sorted : together(sorted));
    }
    // The covers come last: the cover of an issue is also in its own pages, and the pack of the home wins.
    covers.forEach((file, i) => out.push({ id: 'home-' + (i + 1), label: 'Copertina ' + (i + 1), files: [pick(file)] }));
    if (out.length + 4 > MAX_FILES) throw Error('Too many files');
    for (const group of out) {
      group.page = `real/${group.id}.bin`; // Not «page/»: browsers keep the neutral packs of the first tests for a year.
      group.size = 0;
      for (const file of group.files) { file.inside = group.size; group.size += file.size; }
      if (group.size > LIMIT) throw Error('Pack too large: ' + group.id);
    }
    return out;
  }
  function together(list) {
    const out = [], weigh = group => group.files.reduce((n, file) => n + file.size, 0), whole = group => /-(x|\d+|fonts)/.exec(group.id)[1];
    let last = null, size = 0;
    for (const group of list) {
      const more = weigh(group);
      if (last && whole(last) === whole(group) && size + more <= TOGETHER) { last.files.push(...group.files); size += more; } else { out.push(last = group); size = more; }
    }
    return out;
  }
  const videos = (data, issues = ISSUES) => issues.flatMap(issue => Object.entries(data[issue].mediaSources || {}).filter(([key]) => /\.(mp4|m4v)$/i.test(key))
    .map(([key, meta]) => { const name = key.split('/').pop(); return { issue, name, file: `${issue}-${name}`, url: meta.url, size: meta.bytes }; }));

  // `folder`: { read(path) → bytes or null, write(path, bytes) }. What is already there and correct is not downloaded again.
  async function prepare({ sources, worker, folder, fetch, onProgress = () => {}, onFile = () => {}, stall = 90000, stopped = () => false, workers = 4, wait = ms => new Promise(done => setTimeout(done, ms)) }) {
    // First of all the check of the code: without it the archive would be public.
    if (!/READER_CODE/.test(worker)) throw Error('WORKER');
    const text = value => new TextEncoder().encode(value), same = (a, b) => !!a && a.length === b.length && a.every((v, i) => v === b[i]);
    for (const [name, value] of [['_worker.js', worker], ...Object.entries(FIXED)]) {
      if (same(await folder.read('cloudflare/' + name), text(value))) continue; // Also when copied by hand.
      try { await folder.write('cloudflare/' + name, text(value)); } catch { throw Error('WORKER'); }
      if (!same(await folder.read('cloudflare/' + name), text(value))) throw Error('WORKER');
    }
    // The limit is on silence, not on the whole file: Archive.org can be very slow with the large videos.
    async function body(file) {
      const control = new AbortController();
      let timer, give, at = 0;
      const silence = new Promise((_, reject) => { give = reject; });
      silence.catch(() => {});
      const quit = reason => { give(Error(reason)); control.abort(); };
      const alive = () => { clearTimeout(timer); timer = setTimeout(() => quit('SILENT'), stall); };
      const watch = setInterval(() => { if (stopped()) quit('STOPPED'); }, 500), or = work => Promise.race([work, silence]);
      try {
        alive();
        const response = await or(fetch(file.url, { signal: control.signal }));
        if (!response.ok) throw Error('HTTP ' + response.status);
        const reader = response.body.getReader(), bytes = new Uint8Array(file.size);
        for (;;) {
          const { done, value } = await or(reader.read());
          if (done) return at === file.size ? bytes : null;
          alive();
          if (at + value.length > file.size) { control.abort(); return null; }
          bytes.set(value, at); at += value.length;
          onFile(file, at);
        }
      } finally { clearTimeout(timer); clearInterval(watch); onFile(file, null); }
    }
    async function get(file) {
      for (let attempt = 1; ; attempt++) {
        try {
          const bytes = await body(file);
          if (!bytes || (file.crc32 !== undefined && crc32(bytes) !== file.crc32)) throw Error('DIFFERENT');
          return bytes;
        } catch (error) { if (attempt === 4 || stopped()) throw error; await wait(3000 * attempt); }
      }
    }
    const list = groups(sources), films = videos(sources.data), total = [...list, ...films].reduce((n, item) => n + item.size, 0), jobs = [...list, ...films], failed = [];
    let next = 0, done = 0, bytes = 0;
    async function pack(group) {
      const path = 'cloudflare/' + group.page, sound = data => data?.length === group.size && group.files.every(f => crc32(data.subarray(f.inside, f.inside + f.size)) === f.crc32);
      if (sound(await folder.read(path))) return;
      const data = new Uint8Array(group.size);
      for (const file of group.files) data.set(await get(file), file.inside);
      await folder.write(path, data);
    }
    async function film(video) {
      const path = 'backblaze/' + video.file;
      let data = await folder.read(path);
      if (data?.length !== video.size) { data = await get(video); await folder.write(path, data); }
      video.crc32 = crc32(data); // The catalogue does not know it.
    }
    await Promise.all(Array.from({ length: workers }, async () => {
      while (next < jobs.length && !stopped()) {
        const job = jobs[next++];
        try { await (job.file ? film(job) : pack(job)); done++; bytes += job.size; } catch (error) {
          if (['NotAllowedError', 'QuotaExceededError', 'NoModificationAllowedError'].includes(error.name)) throw error; // The folder, not the file.
          failed.push({ name: job.label || job.file, reason: error.message });
        }
        onProgress({ done, count: jobs.length, bytes, total, failed: failed.length });
      }
    }));
    // The index is written last: an archive without some of its files must not be uploaded.
    if (done < jobs.length) return { complete: false, done, count: jobs.length, failed };
    await folder.write('cloudflare/index.json', text(JSON.stringify({ schemaVersion: 1, private: true, test: TEST, groups: list.map(({ id, label, page, files }) => ({ id, label, page, files })), videos: films })));
    return { complete: true, done, count: jobs.length, failed, packs: list.length, videos: films.length, bytes: total };
  }
  return { ISSUES, TEST, groups, videos, prepare };
});
