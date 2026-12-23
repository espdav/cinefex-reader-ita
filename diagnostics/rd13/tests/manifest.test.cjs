'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'../../..');
const manifest=JSON.parse(fs.readFileSync(path.join(root,'diagnostics/rd13/issue-1-manifest.json'),'utf8'));
const readingSource=fs.readFileSync(path.join(root,'issues/1/reading.js'),'utf8');
const reading=JSON.parse(readingSource.slice(readingSource.indexOf('=')+1).replace(/;\s*$/,''));
test('pilot manifest contains every image referenced by every native article in issue 1',()=>{const expected=new Set(reading.articles.flatMap(article=>Object.values(article.images||{}).map(image=>image.url)));const actual=new Set(manifest.assets.filter(item=>item.type==='image').map(item=>item.url));assert.equal(reading.articles.length,2);assert.equal(expected.size,90);assert.equal(actual.size,154);assert.deepEqual([...expected].filter(url=>!actual.has(url)),[])});
test('issue 1 pilot manifest contains only images and no video or shared fonts',()=>{assert.equal(manifest.assets.length,154);assert.ok(manifest.assets.every(item=>item.type==='image'));assert.equal(manifest.totalBytes,34471243)});
test('manifest URLs are unique and have usable integrity metadata',()=>{assert.equal(new Set(manifest.assets.map(item=>item.url)).size,manifest.assets.length);for(const item of manifest.assets){assert.ok(item.url.startsWith('https://archive.org/'));assert.ok(Number.isInteger(item.size)&&item.size>0);assert.ok(Number.isInteger(item.crc32))}});

test('all pilot resources fit the explicit per-asset RAM transfer ceiling',()=>{assert.ok(manifest.assets.every(item=>item.size<=10*1024*1024))});
