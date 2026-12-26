'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {issueShardKey,partitionAssets}=require('../build-sharded-manifests.mjs');

test('issue shard boundaries cover all 172 issues in blocks of 16',()=>{
  assert.equal(issueShardKey(1),'001-016');
  assert.equal(issueShardKey(16),'001-016');
  assert.equal(issueShardKey(17),'017-032');
  assert.equal(issueShardKey(160),'145-160');
  assert.equal(issueShardKey(161),'161-172');
  assert.equal(issueShardKey(172),'161-172');
  assert.throws(()=>issueShardKey(0),RangeError);
  assert.throws(()=>issueShardKey(173),RangeError);
});

test('assets shared by issues in different blocks are included in each required shard',()=>{
  const shared={url:'https://archive.org/shared.jpg',type:'image',size:10,crc32:1,issues:[1,17,172]};
  const single={url:'https://archive.org/one.jpg',type:'image',size:5,crc32:2,issues:[2]};
  const shards=partitionAssets([shared,single]);
  assert.deepEqual(shards.get('001-016').assets.map(x=>x.url),[shared.url,single.url].sort());
  assert.deepEqual(shards.get('017-032').assets.map(x=>x.url),[shared.url]);
  assert.deepEqual(shards.get('161-172').assets.map(x=>x.url),[shared.url]);
});

test('partitioning rejects assets without valid issue attribution',()=>{
  assert.throws(()=>partitionAssets([{url:'x',issues:[]}]),/Invalid/);
  assert.throws(()=>partitionAssets([{url:'x',issues:[173]}]),RangeError);
});
