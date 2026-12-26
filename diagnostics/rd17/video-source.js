/* RD-17 prototype: two clips of issue 132 are neutral test videos, while Cloudflare is chosen. With the personal code they come
   from the private archive, otherwise from a GitHub release. The Reader plays them directly, without downloading them
   first. Order: local folder, test video, Archive.org. */
(() => {
  'use strict';
  const RELEASE = 'https://github.com/espdav/cinefex-reader-ita/releases/download/rd17-video-test/';
  const CLIPS = { 'BW-V1.mp4': 'neutral-10mb.mp4', 'CA-V1.mp4': 'neutral-40mb-moov-end.mp4' };
  const archive = window.CinefexRD17;
  function start() {
    const issue = window.ISSUE, video = document.querySelector('#video');
    if (!archive || !issue?.mediaSources || !video) return;
    const failed = new Set(), address = file => archive.code?.() ? archive.address('video/' + file) : RELEASE + file;
    for (const [name, file] of Object.entries(CLIPS)) {
      const key = 'assets/videos/' + name, original = issue.mediaSources[key];
      if (!original) continue;
      Object.defineProperty(issue.mediaSources, key, { enumerable: true, configurable: true, get: () => archive.folder() || failed.has(name) ? original : { url: address(file), inZip: false } });
    }
    video.addEventListener('error', () => {
      const name = Object.keys(CLIPS).find(clip => video.src === address(CLIPS[clip]));
      if (!name || failed.has(name)) return;
      failed.add(name); // Open the same clip again, now from Archive.org.
      document.querySelectorAll('.film-card')[issue.films.findIndex(film => film.file === name)]?.click();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true }); else start();
})();
