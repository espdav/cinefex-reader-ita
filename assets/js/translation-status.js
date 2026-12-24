'use strict';
(() => {
  let promise;
  let refreshPromise;
  let issues = {};
  let monitorStarted = false;

  async function refresh() {
    if (refreshPromise) return refreshPromise;
    refreshPromise = fetch('content/it/manifest.json', { cache: 'no-cache' })
      .then(response => {
        if (!response.ok) throw new Error('Translation status unavailable');
        return response.json();
      })
      .then(manifest => {
        const next = manifest && manifest.issues && typeof manifest.issues === 'object'
          ? manifest.issues : {};
        const changed = JSON.stringify(next) !== JSON.stringify(issues);
        issues = next;
        if (changed) window.dispatchEvent(new Event('cinefextranslationstatuschange'));
        return issues;
      })
      .catch(() => issues)
      .finally(() => { refreshPromise = null; });
    return refreshPromise;
  }

  function startMonitor() {
    if (monitorStarted) return;
    monitorStarted = true;
    window.setInterval(() => {
      if (document.visibilityState !== 'hidden') refresh();
    }, 60000);
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') refresh();
    });
  }

  async function load() {
    if (!promise) promise = refresh().then(result => { startMonitor(); return result; });
    return promise;
  }

  function isTranslated(issue) {
    return issues[String(issue)]?.translation_complete === true;
  }

  function badge(issue) {
    let language = document.documentElement.lang;
    try { language = localStorage.getItem('cinefex-language') || language; } catch {}
    if (language !== 'it' || isTranslated(issue)) return null;

    const entry = issues[String(issue)];
    const inProgress = entry?.status === 'in_progress' ||
      (Array.isArray(entry?.translated_pages) && entry.translated_pages.length > 0);
    const label = inProgress ? 'Traduzione in corso' : 'Non Tradotto';
    const element = document.createElement('span');
    element.className = 'translation-badge ' +
      (inProgress ? 'translation-badge--in-progress' : 'translation-badge--not-started');
    element.textContent = label;
    element.title = 'Cinefex ' + issue + ': ' + label;
    element.setAttribute('aria-label', 'Cinefex ' + issue + ': ' + label);
    element.dataset.translationIssue = issue;
    element.dataset.translationStatus = inProgress ? 'in-progress' : 'not-started';
    return element;
  }

  window.CinefexTranslationStatus = { load, refresh, isTranslated, badge };
})();
