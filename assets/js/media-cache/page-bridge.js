/* RD-13 production cache: tells the engine which issue and which page images are on screen. Read only. */
(() => {
  'use strict';
  const host = window.CinefexMediaCacheConfig?.embedded ? parent : window;
  // In a session the engine lives in the parent document and survives navigation.
  const withEngine = work => {
    try {
      if (host.CinefexMediaCache) { work(host.CinefexMediaCache); return; }
      host.addEventListener('cinefexmediacacheready', () => work(host.CinefexMediaCache), { once: true });
    } catch {}
  };

  const start = engine => {
    const number = Number(window.ISSUE?.issue) || 0;
    if (!number) return;
    let panel = null, panelObserver = null, frameObserver = null, token = 0, signature = null, queued = false;

    function publish(urls) {
      const list = [...new Set(urls.filter(url => typeof url === 'string' && /^https?:\/\//i.test(url)))], next = list.join('\n');
      if (next === signature) return;
      signature = next;
      engine.setPage(list);
    }
    const reading = () => !!window.CinefexReadingView?.active();

    // Images tied to the original page under the reading position, never the whole article.
    function readingUrls() {
      if (!panel || panel.hidden) return [];
      const line = panel.getBoundingClientRect().top + (panel.querySelector('.article-tools')?.offsetHeight || 0) + 24;
      const anchors = [...panel.querySelectorAll('[data-article-anchor]')].filter(el => !el.parentElement.closest('[data-article-anchor]'));
      if (!anchors.length) return [panel.querySelector('img[data-reader-src]')?.dataset.readerSrc];
      let point = anchors[0];
      for (const el of anchors) { if (el.getBoundingClientRect().top > line + .5) break; point = el; }
      const page = CSS.escape(point.dataset.articlePage || '');
      return [...panel.querySelectorAll(`[data-article-page="${page}"] img[data-article-src]`)].map(image => image.dataset.articleSrc);
    }
    function updateReading() {
      if (queued) return;
      queued = true;
      setTimeout(() => { queued = false; if (reading()) publish(readingUrls()); }, 150);
    }
    function bindPanel() {
      const next = document.querySelector('#articleReading');
      if (next === panel) return;
      panelObserver?.disconnect();
      panel?.removeEventListener('scroll', updateReading);
      panel = next;
      if (!panel) return;
      panel.addEventListener('scroll', updateReading, { passive: true });
      panelObserver = new MutationObserver(updateReading);
      panelObserver.observe(panel, { subtree: true, childList: true, attributes: true, attributeFilter: ['data-article-src', 'data-article-page'] });
    }

    const frameDocument = () => { try { return document.querySelector('#page')?.contentDocument; } catch { return null; } };
    function scanFrame() {
      const doc = frameDocument();
      if (!doc || reading()) return;
      publish([...[...doc.querySelectorAll('img[data-media-src]')].map(image => image.dataset.mediaSrc), ...[...doc.querySelectorAll('[data-media-background]')].map(el => el.dataset.mediaBackground)]);
    }
    function watchFrame() {
      frameObserver?.disconnect();
      const doc = frameDocument();
      if (!doc?.documentElement) return;
      frameObserver = new MutationObserver(scanFrame);
      frameObserver.observe(doc.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['data-media-src', 'data-media-background'] });
      scanFrame();
    }
    function pageChanged() {
      const current = ++token;
      bindPanel();
      requestAnimationFrame(() => {
        if (current !== token) return;
        if (reading()) { updateReading(); return; }
        const watch = () => { if (current === token) watchFrame(); };
        document.querySelector('#page')?.addEventListener('load', watch, { once: true });
        watch();
      });
    }

    const enter = () => { signature = null; engine.setIssue(number, window.ISSUE.localAssets); pageChanged(); };
    addEventListener('cinefexpagechange', pageChanged);
    // In a session the engine outlives this document.
    addEventListener('pagehide', () => { token++; if (host !== window) engine.setIssue(0); });
    addEventListener('pageshow', event => { if (event.persisted) enter(); });
    enter();
  };
  // Runs when a page asks for an image, before it gets the answer and starts loading it.
  addEventListener('message', event => {
    if (!event.data?.cinefexResolveMedia || !Array.isArray(event.data.urls)) return;
    try {
      const frame = [...document.querySelectorAll('#paper iframe')].find(item => item.contentWindow === event.source);
      for (const image of frame?.contentDocument?.images || []) if (/^https:/i.test(image.dataset.mediaSrc) && event.data.urls.includes(image.dataset.mediaSrc)) window.CinefexMediaCachePrepare?.(image);
    } catch {}
  });
  // `ISSUE` and the Reader exist only once the document has been parsed.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => withEngine(start), { once: true });
  else withEngine(start);
})();
