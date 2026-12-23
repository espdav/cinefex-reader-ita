'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../../..');
const local=fs.readFileSync(path.join(root,'assets/js/local-source.js'),'utf8'),remote=fs.readFileSync(path.join(root,'assets/js/remote-media.js'),'utf8');
test('media resolver accepts and returns one URL per message, never a 100-Blob batch',()=>{assert.match(local,/const url=e\.data\.urls\[0\]/);assert.doesNotMatch(local,/Promise\.all\(e\.data\.urls\.slice\(0,100\)/);assert.match(local,/entries:\[\{url,blob\}\]/)});
test('Reader media are requested and applied sequentially',()=>{assert.match(remote,/for\(const url of urls\)await applyOne\(url,remoteLoads\)/);assert.doesNotMatch(remote,/const sources=await resolve\(\),jobs=\[\]/);assert.doesNotMatch(remote,/objects=\[\]/)});
test('temporary object URLs are revoked after image load',()=>{assert.match(local,/im\.addEventListener\('load',release/);assert.match(remote,/finally\{if\(objectUrl\)URL\.revokeObjectURL\(objectUrl\)\}/)});
test('cache resolver keeps legacy fallback for absent or invalid records',()=>{assert.match(local,/if\(!record\?\.complete\|\|!record\.blob\|\|record\.blob\.size!==record\.size/);assert.match(local,/return rd13Blob\(url,expected\)/);assert.match(local,/localStorage\.getItem\('cinefex-rd13-enabled'\)!=='1'/)});
test('video handling is not added to the media resolver',()=>{assert.doesNotMatch(remote,/video\.src|cinefexVideo|Range/);assert.doesNotMatch(local,/cinefexResolveVideo/)});
