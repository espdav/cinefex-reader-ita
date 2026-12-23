'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'../../..');
const html=fs.readFileSync(path.join(root,'diagnostics/rd13/prototype.html'),'utf8');
const readingSource=fs.readFileSync(path.join(root,'issues/1/reading.js'),'utf8');
const manifest=JSON.parse(html.match(/const MANIFEST=(\[[\s\S]*?\]);\nconst DB_NAME/)[1]);
const reading=JSON.parse(readingSource.slice(readingSource.indexOf('=')+1).replace(/;\s*$/,''));
test('pilot manifest contains every image referenced by every native article in issue 1',()=>{const expected=new Set(reading.articles.flatMap(article=>Object.values(article.images||{}).map(image=>image.url)));const actual=new Set(manifest.filter(item=>item.type==='image').map(item=>item.url));assert.equal(reading.articles.length,2);assert.equal(expected.size,90);assert.equal(actual.size,154);assert.deepEqual([...expected].filter(url=>!actual.has(url)),[])});
test('pilot manifest has four shared fonts and no video resources',()=>{assert.equal(manifest.filter(item=>item.type==='font').length,4);assert.equal(manifest.length,158);assert.ok(manifest.every(item=>item.type==='image'||item.type==='font'))});
test('manifest URLs are unique and have usable integrity metadata',()=>{assert.equal(new Set(manifest.map(item=>item.url)).size,manifest.length);for(const item of manifest){assert.ok(item.url.startsWith('https://archive.org/'));assert.ok(Number.isInteger(item.size)&&item.size>0);assert.ok(Number.isInteger(item.crc32))}});

test('all pilot resources fit the explicit per-asset RAM transfer ceiling',()=>{assert.ok(manifest.every(item=>item.size<=10*1024*1024))});
