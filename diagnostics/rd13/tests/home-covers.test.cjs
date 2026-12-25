'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'../../..');
const home=JSON.parse(fs.readFileSync(path.join(root,'diagnostics/rd13/home-covers-manifest.json'),'utf8'));
const parseAssigned=source=>JSON.parse(source.slice(source.indexOf('=')+1).replace(/;\s*$/,''));
const catalog=parseAssigned(fs.readFileSync(path.join(root,'assets/data/catalog.js'),'utf8'));
const runtime=fs.readFileSync(path.join(root,'diagnostics/rd13/reader-cache.js'),'utf8');
const core=fs.readFileSync(path.join(root,'diagnostics/rd13/core.js'),'utf8');
const loader=fs.readFileSync(path.join(root,'diagnostics/rd13/reader-cache-loader.js'),'utf8');
const library=fs.readFileSync(path.join(root,'assets/js/library.js'),'utf8');
const search=fs.readFileSync(path.join(root,'assets/js/search.js'),'utf8');
const reader=fs.readFileSync(path.join(root,'assets/js/reader.js'),'utf8');
test('cover manifest includes every app cover used by home, Browse, Search and issue sidepanels',()=>{
 assert.equal(home.schemaVersion,1);assert.equal(home.count,172);assert.equal(home.assets.length,172);assert.equal(catalog.length,172);
 assert.equal(new Set(home.assets.map(x=>x.url)).size,172);
 assert.deepEqual(home.assets.map(x=>x.url).sort(),catalog.map(x=>x.cover).sort());
 assert.match(library,/CinefexBrowse\.image\(img,issue\.cover\)/);
 assert.match(search,/catalog\[group\.n\]\?\.cover/);assert.match(search,/catalog\[hit\.n\]\?\.cover/);
 assert.match(reader,/CinefexSources\.image\(cover,data\.cover\)/);
 for(const issue of catalog){
  const source=fs.readFileSync(path.join(root,'issues',String(issue.issue),'data.js'),'utf8');
  const data=parseAssigned(source);assert.equal(data.issue,issue.issue);assert.equal(data.cover,issue.cover,'Sidepanel cover mismatch for issue '+issue.issue);
 }
 assert.equal(home.totalBytes,home.assets.reduce((n,x)=>n+x.size,0));
});
test('all application covers have valid image integrity metadata and fit the transfer ceiling',()=>{
 for(const item of home.assets){assert.equal(item.home,true);assert.equal(item.type,'image');assert.ok(item.url.startsWith('https://archive.org/'));assert.ok(Number.isSafeInteger(item.size)&&item.size>0&&item.size<=10*1024*1024);assert.ok(Number.isSafeInteger(item.crc32));assert.equal(item.issues.length,1);assert.ok(item.issues[0]>=1&&item.issues[0]<=172)}
});
test('cover option label and integer toggle anchors stay fixed when the adjacent divider changes',()=>{
 assert.match(runtime,/home-covers-manifest\.json/);assert.match(runtime,/homeCoversOn=pref\('homeCovers','0'\)/);
 assert.match(runtime,/Precaricamento copertine<\/label><input id="rd13HomeCovers"/);
 assert.ok(runtime.includes('</div><p id="rd13HomeCoverCount" class="rd13-muted rd13-cover-count"'));
 assert.match(runtime,/rd13-cover-count\{font-size:12px;margin:8px 0 14px;text-align:left\}/);
 assert.ok(runtime.includes("#readerInfo .rd13-toggle{display:grid;grid-template-columns:minmax(0,1fr) 18px;column-gap:12px;align-items:center;box-sizing:border-box;width:100%;height:42px;min-height:42px;max-height:42px;overflow:hidden;border-bottom:1px solid"));
 assert.ok(runtime.includes("#readerInfo .rd13-toggle>label{display:block;min-width:0;margin:0;padding:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font:inherit;line-height:20px"));
 assert.ok(runtime.includes("#readerInfo .rd13-toggle>input{appearance:none;-webkit-appearance:none;box-sizing:border-box;display:block;position:static;width:18px;height:18px;margin:0;padding:0"));
 assert.ok(runtime.includes("#readerInfo .rd13-toggle:has(+ .rd13-cover-count:not([hidden])),#readerInfo .rd13-toggle:has(+ #rd13Budget:not([hidden])),#readerInfo .rd13-toggle:has(+ .rd13-diagnostics:not([hidden])){border-bottom-color:transparent}"));
 assert.match(runtime,/if\(localMode\|\|local\(\)\)return original\(url,expected\)/);
 assert.match(runtime,/async function count\(\)\{const a=await rows\(\),byUrl=new Map\(manifest\.map\(item=>\[item\.url,item\]\)\),verified=a\.filter/);
 assert.match(runtime,/row\.blobSize===item\.size/);
 assert.match(runtime,/Resources already downloaded/);
 assert.match(runtime,/c\.n\+' \/ '\+manifest\.length/);
 assert.equal(new Set([...JSON.parse(fs.readFileSync(path.join(root,'diagnostics/rd13/pilot-manifest.json'),'utf8')).assets.map(x=>x.url),...home.assets.map(x=>x.url)]).size,1258);
});

test('disabling covers retains verified cache entries and reactivation refreshes count from IndexedDB',()=>{
 assert.match(runtime,/async function queueHomeCovers\(refresh=false\).*const token=\+\+homeQueueRefresh,stored=await rows\(\)/);
 assert.match(runtime,/if\(homeCoversOn&&!wasHome\)queueHomeCovers\(true\)/);
 assert.match(runtime,/if\(homeCoversOn\)queueHomeCovers\(true\);else\{homeQueueRefresh\+\+/);
 assert.match(runtime,/const token=\+\+homeQueueRefresh,stored=await rows\(\);if\(token!==homeQueueRefresh/);
 assert.match(runtime,/homeQueueRefresh\+\+;homeCoverSuppressed=true/);
 assert.match(runtime,/scheduler\.setCompleted\(completed\)\}if\(!homeCoversOn\|\|homeCoverSuppressed/);
 assert.match(runtime,/next\.source==='home-cover'&&homeCoversOn&&!folderBlocked&&e\.name==='AbortError'\)scheduler\.deferHomeCover\(next\.item\)/);
 assert.match(runtime,/if\(homeCoverUrls\.has\(m\.url\)\)\{completed\.add\(m\.url\);scheduler\?\.setCompleted\(completed\)\}/);
 assert.match(runtime,/else if\(!homeCoversOn&&wasHome\)\{homeQueueRefresh\+\+;scheduler\.clearHomeCoverQueue\(\);if\(active\?\.source==='home-cover'\)controller\?\.abort\(\)\}/);
});
test('prototype loader and entry pages invalidate the shared runtime cache',()=>{
 assert.match(loader,/rd13-pilot-39/);
 for(const file of ['index.html','issues/1/index.html','issues/12/index.html','issues/132/index.html'])assert.match(fs.readFileSync(path.join(root,file),'utf8'),/reader-cache-loader\.js\?v=rd13-pilot-39/);
});
test('all cover, Reader, Prefetch and global transfers use the shared single-slot scheduler',()=>{
 assert.match(runtime,/if\(pumping\|\|localMode\|\|local\(\)\)return;pumping=true/);
 assert.match(runtime,/if\(pumping\|\|leasePending\|\|localMode\|\|local\(\)\|\|!coordinator\)return/);
 assert.match(runtime,/heartbeat=setInterval\(\(\)=>\{coordinator\.renew\(\)/);
 assert.match(runtime,/const next=scheduler\.nextItem\(\)/);
 assert.match(core,/if\(active\.size>=1\)return null/);
});
