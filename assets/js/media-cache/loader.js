/* RD-13 production cache: entry point and central switch.
   ENABLED=false restores the plain Archive.org path everywhere and keeps the files already stored. */
(() => {
  'use strict';
  const ENABLED = true, VERSION = '12';
  const context = window.CinefexRD13Context;
  if (!context || context.prototype) return; // The prototype has its own loader, database and flag.
  if (!ENABLED) { try { localStorage.removeItem(context.enabledKey); } catch {} return; }
  const base = new URL('.', document.currentScript.src), site = new URL('../../../', base);
  const embedded = parent !== window && window.name === 'cinefex-session';
  window.CinefexMediaCacheConfig = Object.freeze({ embedded, version: VERSION, catalogue: new URL('diagnostics/rd13/manifests/', site).href });
  // The page keeps loading its images from Archive.org by itself, a little at a time. While the cache is on, they are
  // requested in a way (CORS) that lets the cache reuse the browser's copy instead of downloading it a second time.
  const cacheOn = () => { try { return localStorage.getItem(context.enabledKey) === '1'; } catch { return false; } };
  const prepared = new WeakSet();
  function prepare(image) {
    // An image that already has a picture would reload it: leave it alone.
    if (prepared.has(image) || image.hasAttribute('src') || !cacheOn()) return;
    prepared.add(image);
    image.crossOrigin = 'anonymous';
    image.addEventListener('error', event => {
      if (image.crossOrigin === null || !/^https:/i.test(image.src)) return;
      event.stopImmediatePropagation(); // Try once more as the page would without the cache.
      const src = image.src;
      image.removeAttribute('crossorigin');
      image.src = src;
    }, { capture: true });
  }
  const tell = (method, ...args) => { try {
    const host = embedded ? parent : window;
    if (host.CinefexMediaCache) host.CinefexMediaCache[method](...args)?.catch?.(() => {});
    else host.addEventListener('cinefexmediacacheready', () => tell(method, ...args), { once: true }); // Shown while the cache was starting.
  } catch {} };
  const sources = window.CinefexSources, showImage = sources?.image;
  if (showImage) sources.image = (image, url) => {
    if (/^https:/i.test(url)) {
      prepare(image);
      const loaded = () => { if (image.dataset.readerSrc === url && /^https:/i.test(image.src) && cacheOn()) tell('seen', url, (window.ISSUE?.localAssets || window.BROWSE_SOURCES)?.[url]); };
      image.addEventListener('load', loaded, { once: true });
      // A stored copy that cannot be shown: check it, and use Archive.org meanwhile.
      const broken = () => { if (image.dataset.readerSrc === url && image.src.startsWith('blob:') && cacheOn()) { tell('recheck', url); image.src = url; } };
      image.addEventListener('error', broken, { once: true });
    }
    return showImage(image, url);
  };
  window.CinefexMediaCachePrepare = prepare;
  const files = embedded ? [] : ['storage.js', 'engine.js', 'ui.js'];
  if (/\/issues\/\d+\/(?:index\.html)?$/.test(location.pathname)) files.push('page-bridge.js');
  else if (embedded) { try { parent.CinefexMediaCache?.setIssue(0); } catch {} } // Left the previous issue.
  if (!embedded) {
    const style = document.createElement('link');
    style.rel = 'stylesheet';
    style.href = new URL('../../css/media-cache.css?v=' + VERSION, base).href;
    document.head.append(style);
  }
  for (const file of files) {
    const script = document.createElement('script');
    script.async = false;
    script.src = new URL(file + '?v=' + VERSION, base).href;
    document.head.append(script);
  }
})();
