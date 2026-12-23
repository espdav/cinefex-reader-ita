'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),Gate=require('../local-gate-core.js'),root=path.resolve(__dirname,'../../..');
const cache=fs.readFileSync(path.join(__dirname,'..','reader-cache.js'),'utf8'),local=fs.readFileSync(path.join(root,'assets/js/local-source.js'),'utf8');
for(const [label,status] of [['connected',{connected:true,needsPermission:false}],['permission-pending',{connected:false,needsPermission:true}]]){
 test('local gate blocks all RD-13 side effects when folder is '+label,()=>{const calls={lookup:0,enqueue:0,fetch:0,write:0,evict:0,commit:0};for(const action of Object.keys(calls)){const result=Gate.run(status,()=>{calls[action]++;return action});assert.equal(result.allowed,false);assert.equal(result.value,undefined)}assert.deepEqual(calls,{lookup:0,enqueue:0,fetch:0,write:0,evict:0,commit:0})});
}
test('remote mode permits a guarded operation',()=>{let calls=0;const result=Gate.run({connected:false,needsPermission:false},()=>++calls);assert.equal(result.allowed,true);assert.equal(result.value,1);assert.equal(calls,1)});
test('reader runtime gates asset lookup, queue promotion, fetch, LRU eviction and commit',()=>{assert.match(cache,/function gate\(action\)\{return Gate\.run\(localMode\?\{connected:true\}:src\.status\(\),action\)\}/);assert.match(cache,/const lookup=gate\(\(\)=>readReq\(db\.transaction\('assets','readonly'\)/);assert.match(cache,/const result=gate\(\(\)=>\{/);assert.match(cache,/const request=gate\(\(\)=>fetch\(item\.url/);assert.match(cache,/const eviction=gate\(\(\)=>/);assert.match(cache,/const commit=gate\(\(\)=>S\.commitAsset/);assert.match(cache,/async function trim\(\)\{if\(local\(\)\)return/);assert.match(cache,/function priority\(\)\{if\(!prefetchOn\)return;const result=gate/);});
test('folder activation aborts the active transfer without writing cache metadata',()=>{const start=cache.indexOf('function localChanged()'),end=cache.indexOf('async function transfer',start),handler=cache.slice(start,end);assert.match(handler,/controller\?\.abort\(\)/);assert.match(handler,/evictionTx\?\.abort\(\)/);assert.match(handler,/scheduler\.pauseGlobal\(\)/);assert.doesNotMatch(handler,/setMeta\(/);assert.match(cache,/async function setMeta\(v\)\{if\(local\(\)\)return false;const d=await openDB\(\);if\(local\(\)\)return false/);});
test('local source resolves the folder first, skips RD-13 for both local states, then returns null for direct Archive.org fallback',()=>{const start=local.indexOf('async function resolve('),end=local.indexOf('const imageURLs',start),resolver=local.slice(start,end);assert.ok(start>=0&&end>start);assert.ok(resolver.indexOf('if(root&&index&&expected)')<resolver.indexOf('if(state.connected||state.needsPermission)return null;'));assert.ok(resolver.indexOf('if(state.connected||state.needsPermission)return null;')<resolver.indexOf('return rd13Blob(url,expected)'));assert.match(local,/else im\.src=url/);});
test('local folder transition is rechecked after count and before eviction/commit',()=>{assert.match(cache,/const used=await count\(\);if\(local\(\)\|\|ac\.signal\.aborted\)/);assert.match(cache,/gen,undefined,\(\)=>!localMode&&!local\(\)/);assert.match(cache,/const commit=gate\(\(\)=>S\.commitAsset/);assert.match(cache,/await eviction\.value\.done;if\(local\(\)\|\|ac\.signal\.aborted\)/);assert.match(cache,/tx=evictionTx=db\.transaction/);});
function extractAsyncResolve(source){
 const marker='async function resolve(url,expected){',start=source.indexOf(marker);
 if(start<0)throw new Error('Resolver non trovato');
 const open=source.indexOf('{',start);let depth=0,quote='',escape=false;
 for(let i=open;i<source.length;i++){const ch=source[i];if(quote){if(escape)escape=false;else if(ch==='\\\\')escape=true;else if(ch===quote)quote='';continue}if(ch==='\"'||ch===\"'\"){quote=ch;continue}if(ch==='{')depth++;else if(ch==='}'&&--depth===0)return source.slice(start,i+1)}
 throw new Error('Resolver non bilanciato');
}
test('missing local asset bypasses RD-13 and falls through to the original Archive.org URL',async()=>{
 const fn=extractAsyncResolve(local),runtime=new Function('ready','root','index','blobs','inflight','generation','fileAt','extract','key','crc','state','rd13Blob','LIMIT','Blob','return ('+fn+')');
 for(const state of [{connected:true,needsPermission:false},{connected:false,needsPermission:true}]){
  let localReads=0,rd13Calls=0;
  const resolve=runtime(Promise.resolve(),{}, {zip:{k:[{path:'missing.zip'}]},paths:{},loose:{}},new Map(),new Map(),0,async()=>{localReads++;return {size:100}},async()=>{throw Error('asset missing')},()=> 'k',async()=>0,state,async()=>{rd13Calls++;return new Blob(['unexpected'])},1024,Blob);
  const result=await resolve('https://archive.org/download/cinefex/absent.jpg',{size:100,crc:123,name:'absent.jpg',path:'absent.jpg'});
  assert.equal(result,null);
  assert.equal(localReads,1,'la cartella locale viene consultata per prima');
  assert.equal(rd13Calls,0,'RD-13 non viene consultato con cartella collegata o permessi pendenti');
 }
 assert.match(local,/else im\\.src=url/,'il chiamante usa direttamente l’URL originale quando il resolver restituisce null');
});
