'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), Panel = require('../simple-panel.js');
const convert = values => { const map = new Map(Object.entries(values)); Panel.convert({ read: k => map.get(k) ?? null, write: (k, v) => map.set(k, v) }); return map; };
const options = map => ['covers', 'prefetch', 'global'].map(k => map.get(k)).join('');
const snapshot = more => ({ ready: true, clearing: false, skipped: 0, limit: '', coversLimited: false, error: null, folder: { blocked: false }, globalState: 'not_started', completed: 0, coversDone: 172, coversTotal: 172, total: 0, queued: { reader: 0, seen: 0, prefetch: 0, covers: 0, global: 0 }, ...more });
const say = (level, more = {}, s = {}) => Panel.describe({ level, offline: { state: 'ready', done: 0, total: 0 }, ...more, s: snapshot(s) });

test('the separate options become a level once; nothing chosen yet is the suggested level', () => {
  for (const [old, now] of [[{}, '110'], [{ covers: '0', prefetch: '0', global: '0' }, '000'], [{ covers: '1' }, '110'], [{ prefetch: '1' }, '110'], [{ global: '1', globalState: 'running' }, '111']]) assert.equal(options(convert(old)), now, JSON.stringify(old));
  const paused = convert({ global: '1', globalState: 'paused' }); assert.equal(paused.get('held'), '1'); assert.equal(convert({ global: '1', globalState: 'paused', limit: 'budget' }).get('held'), undefined);
  assert.equal(options(convert({ simple: '1', covers: '0', prefetch: '0', global: '0' })), '000');
});
test('the limit follows the free space and is never below what is stored', () => {
  assert.equal(Panel.budget('all', { free: 1e9 }), 8); assert.equal(Panel.budget('issues', { free: 100e9 }), 4); assert.equal(Panel.budget('issues', { free: 8e9 }), 2); assert.equal(Panel.budget('issues', { free: 0 }), 1);
  assert.equal(Panel.budget('issues', { stored: 7.2e9, free: 1e9 }), 8); assert.equal(Panel.budget('texts', { stored: 0 }), 4);
});
test('one sentence for what is happening, with the button that is useful then', () => {
  const issue = { number: 12, total: 72 };
  const cases = [
    [say('issues', { issue }, { queued: { prefetch: 38, covers: 9 } }), /fascicolo 12: 34 file su 72/, 'pause', 34],
    [say('issues', { issue, held: true }, { queued: { prefetch: 38 } }), /In pausa/, 'resume', 0],
    [say('issues', { issue }), /Fascicolo 12 pronto/, null, 0],
    [say('issues', {}, { queued: { prefetch: 0, covers: 100 }, coversDone: 72 }), /copertine: 72 su 172/, 'pause', 72],
    [say('all', {}, { globalState: 'running', completed: 50, total: 200, queued: { global: 9 } }), /tutta la rivista: 50 file su 200/, 'pause', 50],
    [say('all', { metered: true }, { globalState: 'running' }), /In attesa del Wi-Fi/, 'now', 0],
    [say('all', {}, { globalState: 'completed' }), /Tutto pronto/, null, 0],
    [say('all', {}, { globalState: 'paused', limit: 'browser' }), /Spazio esaurito/, 'resume', 0],
    [say('texts'), /Testi pronti/, null, 0],
    [say('texts', { offline: { state: 'preparing', done: 45e6, total: 238e6 } }), /testi: 45 MB su 238/, null, 45e6],
    [say('issues', { offline: { state: 'metered' } }), /Wi-Fi per i testi/, 'now', 0],
    [say('texts', { offline: { state: 'off' } }), /spenta/, null, 0],
    [say('issues', {}, { folder: { blocked: true } }), /cartella locale/, null, 0],
    [say('issues', { trouble: 'denied' }), /non accessibile/, null, 0],
    [say('issues', { issue }, { error: { code: 'NETWORK' }, queued: { prefetch: 3 } }), /Connessione assente/, null, 0],
    [say('issues', { videos: { on: true, state: 'running', done: 3, total: 26 } }), /video: 3 su 26/, 'pause', 3],
    [say('issues', { videos: { on: false, state: 'idle', done: 3, total: 26 } }), /Tutto pronto/, null, 0],
  ];
  for (const [out, title, button, done] of cases) { assert.match(out.title, title); assert.deepEqual([out.button, out.done], [button, done], out.title); }
});
test('it says that the Reader can be closed only when that is true', () => {
  const s = { queued: { prefetch: 3 } }, issue = { number: 1, total: 9 };
  assert.match(say('issues', { issue, background: { state: 'running' } }, s).more, /chiudere il Reader/); assert.doesNotMatch(say('issues', { issue, background: { state: 'slow' } }, s).more, /chiudere/);
});
