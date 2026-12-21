'use strict';
(() => {
  let promise;
  let issues = {};
  async function load() {
    if (!promise) promise = fetch('content/it/manifest.json', { cache: 'no-cache' })
      .then(response => { if (!response.ok) throw new Error('Translation status unavailable'); return response.json(); })
      .then(manifest => { issues = manifest.issues || {}; return issues; })
      .catch(() => issues);
    return promise;
  }
  function isTranslated(issue) {
    const entry = issues[String(issue)];
    return entry?.status === 'completed' && entry?.verified === true;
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
    element.className = 'translation-badge ' + (inProgress ? 'translation-badge--in-progress' : 'translation-badge--not-started');
    element.textContent = label;
    element.title = 'Cinefex ' + issue + ': ' + label;
    element.setAttribute('aria-label', 'Cinefex ' + issue + ': ' + label);
    element.dataset.translationIssue = issue;
    element.dataset.translationStatus = inProgress ? 'in-progress' : 'not-started';
    return element;
  }
  window.CinefexTranslationStatus = { load, isTranslated, badge };
})();
