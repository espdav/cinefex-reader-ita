'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const root = path.resolve(__dirname, '../../..'), code = fs.readFileSync(path.join(root, 'diagnostics/rd17/video-source.js'), 'utf8');
function setup() {
  const w = { document: { readyState: 'complete' }, clicks: [], folder: false }; w.window = w;
  vm.runInNewContext(fs.readFileSync(path.join(root, 'issues/132/data.js'), 'utf8'), { window: w });
  const video = Object.assign(new EventTarget(), { src: '' });
  w.CinefexRD17 = { folder: () => w.folder };
  w.document.querySelector = () => video;
  w.document.querySelectorAll = () => w.ISSUE.films.map(film => ({ click: () => w.clicks.push(film.file) }));
  w.CinefexRD17VideoStore = require('../video-store.js'); w.CinefexSources = { resolve: async () => null }; w.CinefexRD17Cache = { video: async v => w.stored?.[v.name] || null, dropVideo: async v => { w.dropped = v.name; } };
  const before = JSON.stringify(w.ISSUE.mediaSources); vm.runInNewContext(code, w);
  return { w, video, before, source: name => w.ISSUE.mediaSources['assets/videos/' + name] };
}
test('two clips play directly from the release, the others are unchanged', () => {
  const { w, before, source } = setup();
  for (const name of ['BW-V1.mp4', 'CA-V1.mp4']) { assert.match(source(name).url, /^https:\/\/github\.com\/espdav\/cinefex-reader-ita\/releases\/download\//); assert.equal(source(name).inZip, false); }
  const changed = Object.entries(JSON.parse(before)).filter(([k, v]) => w.ISSUE.mediaSources[k].url !== v.url); assert.equal(changed.length, 2);
});
test('with the personal code they come from the private archive, then from Archive.org', () => {
  const { w, video, source } = setup(); Object.assign(w.CinefexRD17, { code: () => 'c', address: p => 'https://a.test/' + p + '?k=c' });
  assert.equal(source('BW-V1.mp4').url, 'https://a.test/video/neutral-10mb.mp4?k=c'); video.src = source('BW-V1.mp4').url; video.dispatchEvent(new Event('error')); assert.match(source('BW-V1.mp4').url, /archive\.org/);
});
test('the local folder comes first', () => { const { w, source } = setup(); w.folder = true; assert.match(source('BW-V1.mp4').url, /archive\.org/); });
test('if the release fails the same clip opens again from Archive.org, once', () => {
  const { w, video, source } = setup(); video.src = source('CA-V1.mp4').url;
  video.dispatchEvent(new Event('error')); video.dispatchEvent(new Event('error'));
  assert.deepEqual(w.clicks, ['CA-V1.mp4']); assert.match(source('CA-V1.mp4').url, /archive\.org/); assert.match(source('BW-V1.mp4').url, /github/);
});
test('a stored copy is played first; if it cannot be played it is thrown away and the archive is used', async () => {
  const { w, video, source } = setup(), url = source('BW-V1.mp4').url; assert.equal(await w.CinefexSources.resolve(url), null);
  w.stored = { 'BW-V1.mp4': new Blob(['x']) }; assert.equal(await w.CinefexSources.resolve(url), w.stored['BW-V1.mp4']);
  video.src = 'blob:1'; video.dispatchEvent(new Event('error')); assert.deepEqual([w.dropped, w.clicks], ['BW-V1.mp4', ['BW-V1.mp4']]);
  assert.equal(source('BW-V1.mp4').url, url); assert.equal(await w.CinefexSources.resolve(url), null); assert.equal(await w.CinefexSources.resolve('https://archive.org/other.mp4'), null);
});
