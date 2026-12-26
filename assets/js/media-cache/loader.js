/* RD-13 production cache: entry point and central switch.
   ENABLED=false restores the plain Archive.org path everywhere and keeps the files already stored. */
(() => {
  'use strict';
  const ENABLED = true, VERSION = '2';
  const context = window.CinefexRD13Context;
  if (!context || context.prototype) return; // The prototype has its own loader, database and flag.
  if (!ENABLED) { try { localStorage.removeItem(context.enabledKey); } catch {} return; }
  const base = new URL('.', document.currentScript.src), site = new URL('../../../', base);
  const embedded = parent !== window && window.name === 'cinefex-session';
  window.CinefexMediaCacheConfig = Object.freeze({ embedded, version: VERSION, catalogue: new URL('diagnostics/rd13/manifests/', site).href });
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
