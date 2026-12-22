/* Cinefex Reader passive performance collector.
 * Paste into DevTools Console on an issue's parent Reader page before the
 * integrated session. It observes existing browser events only: no fetches,
 * no request interception, no storage writes and no application changes.
 * Export once at the end with: __cinefexPerf.export()
 */
(() => {
  'use strict';
  if (window.__cinefexPerf?.active) {
    console.info('Cinefex collector già attivo. Usa __cinefexPerf.export().');
    return;
  }

  const startedAt = new Date().toISOString();
  const startedPerf = performance.now();
  const resources = [];
  const events = [];
  const imageChanges = [];
  const frames = new Map();
  const observedDocs = new WeakSet();
  const observers = [];
  const resourceKeys = new Set();
  let stopped = false;

  const cleanUrl = (value, base) => {
    if (!value) return null;
    try {
      const url = new URL(value, base || location.href);
      if (url.protocol === 'blob:' || url.protocol === 'data:') return null;
      return url.href;
    } catch { return String(value); }
  };
  const now = () => Math.round((performance.now() - startedPerf) * 10) / 10;
  const frameKey = win => {
    try { return win.location.href; } catch { return 'cross-origin'; }
  };
  const recordEvent = (type, detail = {}, win = window) => {
    events.push({ t_ms: now(), type, frame: frameKey(win), ...detail });
  };
  const imageUrl = (img, doc) => cleanUrl(img.getAttribute('data-media-src') || img.currentSrc || img.getAttribute('src'), doc.baseURI);

  function recordImage(img, doc, reason) {
    const ImageType = doc.defaultView?.HTMLImageElement;
    if (!ImageType || !(img instanceof ImageType)) return;
    const url = imageUrl(img, doc);
    if (!url && !img.getAttribute('data-media-src')) return;
    imageChanges.push({
      t_ms: now(), reason, frame: cleanUrl(doc.location.href), url,
      complete: !!img.complete, naturalWidth: img.naturalWidth || 0,
      naturalHeight: img.naturalHeight || 0,
      loading: img.loading || null, decoding: img.decoding || null,
      width: img.getBoundingClientRect?.().width || 0,
      height: img.getBoundingClientRect?.().height || 0
    });
  }

  function resourceEntry(entry, frameUrl) {
    const key = String(frameUrl) + '|' + entry.name + '|' + entry.startTime + '|' + entry.initiatorType;
    if (resourceKeys.has(key)) return;
    resourceKeys.add(key);
    resources.push({
      frame: frameUrl, name: entry.name, initiatorType: entry.initiatorType,
      startTime: Math.round(entry.startTime * 10) / 10,
      duration: Math.round(entry.duration * 10) / 10,
      transferSize: entry.transferSize,
      encodedBodySize: entry.encodedBodySize,
      decodedBodySize: entry.decodedBodySize,
      responseStatus: entry.responseStatus ?? null
    });
  }

  function snapshotDocument(doc, frameUrl) {
    let images = [];
    try {
      images = [...doc.images].map(img => ({
        url: imageUrl(img, doc),
        originalUrl: cleanUrl(img.getAttribute('data-media-src'), doc.baseURI),
        complete: !!img.complete,
        naturalWidth: img.naturalWidth || 0,
        naturalHeight: img.naturalHeight || 0,
        loading: img.loading || null,
        decoding: img.decoding || null,
        renderedWidth: Math.round(img.getBoundingClientRect().width),
        renderedHeight: Math.round(img.getBoundingClientRect().height)
      }));
    } catch {}
    const backgrounds = [];
    try {
      for (const el of doc.querySelectorAll('[data-media-background]')) {
        backgrounds.push({
          url: cleanUrl(el.getAttribute('data-media-background'), doc.baseURI),
          renderedWidth: Math.round(el.getBoundingClientRect().width),
          renderedHeight: Math.round(el.getBoundingClientRect().height)
        });
      }
    } catch {}
    let navigation = null;
    try {
      const n = doc.defaultView.performance.getEntriesByType('navigation')[0];
      if (n) navigation = {
        domContentLoadedEventEnd: n.domContentLoadedEventEnd,
        loadEventEnd: n.loadEventEnd,
        domInteractive: n.domInteractive,
        transferSize: n.transferSize
      };
    } catch {}
    return {
      url: frameUrl, imageCount: images.length,
      loadedImages: images.filter(x => x.complete && x.naturalWidth > 0).length,
      failedImages: images.filter(x => x.complete && x.naturalWidth === 0 && x.url).length,
      images, backgrounds, navigation
    };
  }

  function actionName(target) {
    const el = target?.closest?.('button,a,input,[role="button"]');
    if (!el) return null;
    const id = (el.id || '').toLowerCase();
    const cls = (typeof el.className === 'string' ? el.className : '').toLowerCase();
    const label = ((el.getAttribute('aria-label') || '') + ' ' + (el.title || '') + ' ' + (el.textContent || '')).trim().toLowerCase();
    if (id === 'next' || /next page/.test(label)) return 'navigation-next';
    if (id === 'previous' || /previous page/.test(label)) return 'navigation-previous';
    if (id === 'progress') return 'navigation-seek';
    const storyAction = el.closest('.story-actions');
    if (storyAction && el.dataset.kind === 'article') return 'reading-view';
    if (storyAction && el.dataset.kind === 'gallery') return 'gallery-open';
    if (id === 'gallerytoggle' || /hide images|show images/.test(label)) return 'gallery-toggle';
    if (cls.includes('choices') || el.closest('#choices')) return 'gallery-select';
    if (cls.includes('article-gallery')) return 'reading-view-gallery';
    if (id === 'zoombutton' || /zoom/.test(label)) return 'zoom';
    if (/reading.?view|article view|text view/.test(id + ' ' + label)) return 'reading-view';
    if (/fit page|fit width/.test(label)) return 'fit-view';
    return null;
  }

  function attachDocument(doc) {
    if (!doc || observedDocs.has(doc)) return;
    observedDocs.add(doc);
    const win = doc.defaultView;
    const url = frameKey(win);
    frames.set(url, { doc, win });
    recordEvent('frame-attached', { readyState: doc.readyState }, win);

    try {
      const po = new win.PerformanceObserver(list => {
        for (const entry of list.getEntries()) resourceEntry(entry, url);
      });
      po.observe({ type: 'resource', buffered: true });
      observers.push(po);
    } catch {}

    doc.addEventListener('load', event => {
      if (event.target?.tagName === 'IMG') recordImage(event.target, doc, 'load');
      if (event.target?.tagName === 'IFRAME') attachFrame(event.target);
    }, true);
    doc.addEventListener('error', event => {
      if (event.target?.tagName === 'IMG') recordImage(event.target, doc, 'error');
    }, true);
    doc.addEventListener('click', event => {
      const action = actionName(event.target);
      if (action) recordEvent('action', { action }, win);
    }, true);
    doc.addEventListener('change', event => {
      if (event.target?.id === 'progress') recordEvent('action', { action: 'navigation-seek', value: event.target.value }, win);
    }, true);
    win.addEventListener('cinefexpagechange', event => {
      recordEvent('page-change', { index: event.detail?.index ?? null }, win);
    });
    win.addEventListener('message', event => {
      const data = event.data || {};
      const sourceFrame = frameKey(event.source);
      if (data.cinefexMediaLoading) recordEvent('media-loading', { sourceFrame }, win);
      else if (data.cinefexMediaReady) recordEvent('media-ready', { sourceFrame }, win);
      else if (data.cinefexMediaError) recordEvent('media-error', { sourceFrame }, win);
    });

    for (const img of doc.images) recordImage(img, doc, 'initial');
    const mo = new win.MutationObserver(records => {
      for (const mutation of records) {
        if (mutation.type === 'attributes' && mutation.target.tagName === 'IMG') recordImage(mutation.target, doc, 'attribute-change');
        for (const node of mutation.addedNodes || []) {
          if (node.nodeType !== 1) continue;
          if (node.tagName === 'IMG') recordImage(node, doc, 'added');
          for (const img of node.querySelectorAll?.('img') || []) recordImage(img, doc, 'added');
          if (node.tagName === 'IFRAME') attachFrame(node);
          for (const frame of node.querySelectorAll?.('iframe') || []) attachFrame(frame);
        }
      }
    });
    mo.observe(doc.documentElement, {
      subtree: true, childList: true, attributes: true,
      attributeFilter: ['src', 'srcset', 'data-media-src', 'data-media-background']
    });
    observers.push(mo);
    for (const frame of doc.querySelectorAll('iframe')) attachFrame(frame);
  }

  function attachFrame(frame) {
    if (frame.__cinefexPerfBound) return;
    frame.__cinefexPerfBound = true;
    const connect = () => {
      try { attachDocument(frame.contentDocument); }
      catch { recordEvent('cross-origin-frame', { src: frame.getAttribute('src') || null }); }
    };
    frame.addEventListener('load', connect);
    connect();
  }

  attachDocument(document);
  const issueUrl = location.origin + location.pathname;
  recordEvent('collector-start', { issueUrl });

  function buildReport() {
    const frameSnapshots = [];
    for (const [url, item] of frames) frameSnapshots.push(snapshotDocument(item.doc, url));
    const nav = performance.getEntriesByType('navigation')[0];
    return {
      schema: 'cinefex-passive-session-v1',
      startedAt,
      exportedAt: new Date().toISOString(),
      issueUrl,
      elapsedMs: now(),
      navigation: nav ? {
        duration: nav.duration, domContentLoadedEventEnd: nav.domContentLoadedEventEnd,
        loadEventEnd: nav.loadEventEnd, domInteractive: nav.domInteractive,
        transferSize: nav.transferSize, type: nav.type
      } : null,
      summary: {
        framesObserved: frameSnapshots.length,
        imagesInFinalSnapshot: frameSnapshots.reduce((n, f) => n + f.imageCount, 0),
        loadedImages: frameSnapshots.reduce((n, f) => n + f.loadedImages, 0),
        failedImages: frameSnapshots.reduce((n, f) => n + f.failedImages, 0),
        resourceEntries: resources.length,
        actionEvents: events.filter(e => e.type === 'action').length,
        pageChanges: events.filter(e => e.type === 'page-change').length
      },
      frames: frameSnapshots, events, imageChanges, resources
    };
  }

  function exportReport() {
    const report = buildReport();
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'cinefex-session-' + new Date().toISOString().replace(/[:.]/g, '-') + '.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    console.info('Rilevazione esportata:', report.summary);
    return report;
  }

  window.__cinefexPerf = {
    get active() { return !stopped; },
    snapshot: buildReport,
    export: exportReport,
    stop() {
      if (stopped) return;
      stopped = true;
      for (const observer of observers) observer.disconnect();
      recordEvent('collector-stop');
      console.info('Raccoglitore fermato. Puoi ancora esportare con __cinefexPerf.export().');
    }
  };
  console.info('Raccoglitore Cinefex attivo. Naviga normalmente; alla fine esegui __cinefexPerf.export().');
})();
