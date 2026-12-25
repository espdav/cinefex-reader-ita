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

for(const issue of [12,132]){
 test(`issue ${issue} manifest matches every remote image in localAssets and excludes non-image assets`,()=>{
  const dataSource=fs.readFileSync(path.join(root,`issues/${issue}/data.js`),'utf8');
  const data=JSON.parse(dataSource.slice(dataSource.indexOf('=')+1).replace(/;\\s*$/,''));
  const current=JSON.parse(fs.readFileSync(path.join(root,`diagnostics/rd13/issue-${issue}-manifest.json`),'utf8'));
  const expected=Object.entries(data.localAssets||{}).filter(([url])=>/^https:\\/\\//.test(url)&&/\\.(?:jpe?g|png|gif|webp|avif)$/i.test(url));
  const actual=new Map(current.assets.map(item=>[item.url,item]));
  assert.equal(current.issue,issue);
  assert.equal(current.count,current.assets.length);
  assert.equal(actual.size,current.assets.length);
  assert.equal(current.assets.every(item=>item.type==='image'),true);
  assert.equal(expected.length,current.assets.length);
  assert.deepEqual([...expected].filter(([url])=>!actual.has(url)).map(([url])=>url),[]);
  assert.deepEqual([...actual.keys()].filter(url=>!expected.some(([expectedUrl])=>expectedUrl===url)),[]);
  for(const [url,metadata] of expected){
   const item=actual.get(url);
   assert.equal(item.size,metadata.size,url);
   assert.equal(item.crc32,metadata.crc,url);
   assert.ok(Number.isInteger(item.size)&&item.size>0,url);
   assert.ok(Number.isInteger(item.crc32),url);
  }
 });
}
