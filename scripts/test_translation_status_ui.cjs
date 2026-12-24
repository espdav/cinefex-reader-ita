'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

function harness(initialManifest) {
  let manifest = initialManifest;
  let intervalCallback;
  let visibilityCallback;
  let fetchCount = 0;
  const events = [];
  const window = {
    dispatchEvent(event) { events.push(event.type); },
    setInterval(callback, delay) {
      assert.equal(delay, 60000);
      intervalCallback = callback;
      return 1;
    }
  };
  const document = {
    documentElement: { lang: 'it' },
    visibilityState: 'visible',
    addEventListener(type, callback) {
      if (type === 'visibilitychange') visibilityCallback = callback;
    },
    createElement(tag) {
      return {
        tagName: tag, dataset: {}, attributes: {},
        setAttribute(name, value) { this.attributes[name] = value; }
      };
    }
  };
  const context = {
    window, document,
    localStorage: { getItem: key => key === 'cinefex-language' ? 'it' : null },
    Event: class { constructor(type) { this.type = type; } },
    fetch: async (_url, options) => {
      fetchCount++;
      assert.equal(options.cache, 'no-cache');
      return { ok: true, json: async () => manifest };
    }
  };
  vm.runInNewContext(fs.readFileSync('assets/js/translation-status.js', 'utf8'), context);
  return {
    api: window.CinefexTranslationStatus, events,
    setManifest(value) { manifest = value; },
    tick() { intervalCallback(); },
    setHidden() { document.visibilityState = 'hidden'; },
    showPage() { document.visibilityState = 'visible'; visibilityCallback(); },
    get fetchCount() { return fetchCount; }
  };
}

test('translation_complete hides badge before Reader verification', async () => {
  const app = harness({ issues: {
    3: { status: 'in_progress', verified: false, translation_complete: true, translated_pages: ['4'] }
  }});
  await app.api.load();
  assert.equal(app.api.isTranslated(3), true);
  assert.equal(app.api.badge(3), null);
});

test('in-progress badge is shown for an issue with translated pages', async () => {
  const app = harness({ issues: {
    3: { status: 'in_progress', verified: false, translation_complete: false, translated_pages: ['4'] }
  }});
  await app.api.load();
  const badge = app.api.badge(3);
  assert.equal(badge.textContent, 'Traduzione in corso');
  assert.equal(badge.className, 'translation-badge translation-badge--in-progress');
});

test('not-translated badge is shown when no page has been translated', async () => {
  const app = harness({ issues: {
    4: { status: 'not_started', verified: false, translation_complete: false, translated_pages: [] }
  }});
  await app.api.load();
  const badge = app.api.badge(4);
  assert.equal(badge.textContent, 'Non Tradotto');
  assert.equal(badge.className, 'translation-badge translation-badge--not-started');
});

test('partial records show in-progress even if manifest status is stale', async () => {
  const app = harness({ issues: {
    11: { status: 'not_started', verified: false, translation_complete: false, translated_pages: ['5'] }
  }});
  await app.api.load();
  assert.equal(app.api.badge(11).textContent, 'Traduzione in corso');
});

test('home can hide a badge immediately after agent updates the manifest', async () => {
  const app = harness({ issues: {
    3: { status: 'in_progress', verified: false, translation_complete: false, translated_pages: ['4'] }
  }});
  await app.api.load();
  assert.equal(app.api.badge(3).textContent, 'Traduzione in corso');
  app.setManifest({ issues: {
    3: { status: 'in_progress', verified: false, translation_complete: true, translated_pages: ['4'] }
  }});
  await app.api.refresh();
  assert.equal(app.api.badge(3), null);
  assert.ok(app.events.includes('cinefextranslationstatuschange'));
});

test('periodic refresh pauses in hidden tabs and visibility return refreshes', async () => {
  const app = harness({ issues: {} });
  await app.api.load();
  const before = app.fetchCount;
  app.setHidden();
  app.tick();
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(app.fetchCount, before);
  app.showPage();
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(app.fetchCount, before + 1);
});
