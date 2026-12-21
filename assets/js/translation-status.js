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
    const element = document.createElement('span');
    element.className = 'translation-badge';
    element.textContent = 'Non Tradotto';
    element.title = 'Cinefex ' + issue;
    element.setAttribute('aria-label', 'Cinefex ' + issue + ': Non Tradotto');
    element.dataset.translationIssue = issue;
    return element;
  }
  window.CinefexTranslationStatus = { load, isTranslated, badge };
})();
