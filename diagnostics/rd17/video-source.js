/* RD-17 prototype: two clips of issue 132 are neutral test videos, while Cloudflare is chosen. With the personal code they come
   from the private archive, otherwise from a GitHub release. The Reader plays them directly, without downloading them
   first. Order: local folder, stored copy («Includi video»), test video, Archive.org. */
(() => {
  'use strict';
  const RELEASE = 'https://github.com/espdav/cinefex-reader-ita/releases/download/rd17-video-test/';
  const archive = window.CinefexRD17, sources = window.CinefexSources, stored = () => window.CinefexRD17Cache;
  function start() {
    const issue = window.ISSUE, video = document.querySelector('#video');
    if (!archive || !issue?.mediaSources || !video) return;
    const clips = window.CinefexRD17VideoStore.VIDEOS.filter(v => v.issue === issue.issue && issue.mediaSources['assets/videos/' + v.name]);
    const failed = new Set(), broken = new Set(), address = clip => archive.code?.() ? archive.address('video/' + clip.file) : RELEASE + clip.file;
    let copy = null; // The clip being played from its stored copy.
    for (const clip of clips) {
      const key = 'assets/videos/' + clip.name, original = issue.mediaSources[key];
      Object.defineProperty(issue.mediaSources, key, { enumerable: true, configurable: true, get: () => archive.folder() || failed.has(clip) ? original : { url: address(clip), inZip: false } });
    }
    if (sources?.resolve) {
      const resolve = sources.resolve;
      sources.resolve = async (url, meta) => {
        const clip = clips.find(c => url === address(c));
        if (clip) {
          copy = null;
          const file = broken.has(clip) || archive.folder() ? null : await stored()?.video(clip);
          if (file) { copy = clip; return file; }
        }
        return resolve(url, meta);
      };
    }
    video.addEventListener('error', () => {
      const clip = copy && video.src.startsWith('blob:') ? copy : clips.find(c => video.src === address(c));
      if (!clip) return;
      if (clip === copy) { copy = null; broken.add(clip); stored()?.dropVideo(clip); } else if (failed.has(clip)) return; else failed.add(clip);
      document.querySelectorAll('.film-card')[issue.films.findIndex(film => film.file === clip.name)]?.click(); // Open it again from the next source.
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true }); else start();
})();
