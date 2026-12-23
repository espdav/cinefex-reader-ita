'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),{readBoundedBody}=require('../transfer-core.js');
function response(chunks){let cancelled=false,index=0;return{headers:{get:()=> 'image/jpeg'},body:{getReader:()=>({read:async()=>index<chunks.length?{done:false,value:new Uint8Array(chunks[index++])}:{done:true},cancel:async()=>{cancelled=true}})},wasCancelled:()=>cancelled}}
test('bounded reader assembles one expected resource and preserves MIME',async()=>{const r=response([[1,2],[3]]),blob=await readBoundedBody(r,4,3);assert.equal(blob.size,3);assert.equal(blob.type,'image/jpeg')});
test('bounded reader cancels immediately after crossing the byte limit',async()=>{const r=response([[1,2],[3,4]]);await assert.rejects(readBoundedBody(r,3,4),{memoryLimit:true});assert.equal(r.wasCancelled(),true)});
test('bounded reader rejects an unexpected final length',async()=>{await assert.rejects(readBoundedBody(response([[1,2]]),4,3),/Unexpected stream length/)});
test('bounded reader rejects missing streaming support',async()=>{await assert.rejects(readBoundedBody({body:null},4,3),/Streaming unavailable/)});
