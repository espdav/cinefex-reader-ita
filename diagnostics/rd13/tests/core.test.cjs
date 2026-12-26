'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {createScheduler}=require('../core.js');
const manifest=[{url:'a',issues:[1]},{url:'b',issues:[1]},{url:'c',issues:[2]},{url:'d',issues:[1]},{url:'e',issues:[2]},{url:'f',issues:[1]}];
test('global queue starts only after explicit start',()=>{const s=createScheduler(manifest);assert.equal(s.state,'not_started');assert.equal(s.nextItem(),null);s.startGlobal();assert.equal(s.state,'running');assert.equal(s.nextItem().item.url,'a')});
test('on-demand promotion works independently and is deduplicated',()=>{const s=createScheduler(manifest);s.promoteIssue(1);assert.equal(s.state,'not_started');assert.equal(s.nextItem().item.url,'a');assert.equal(s.snapshot().priorityPending,3);s.promoteIssue(1);assert.equal(s.snapshot().priorityPending,3)});
test('pause blocks only global queue; priority work continues',()=>{const s=createScheduler(manifest);s.startGlobal();s.pauseGlobal();s.promoteIssue(2);const first=s.nextItem();assert.equal(first.item.url,'c');s.finish(first.item.url);const second=s.nextItem();assert.equal(second.item.url,'e');s.finish(second.item.url);assert.equal(s.nextItem(),null);assert.equal(s.state,'paused')});
test('stop cancels only global intent and preserves priority queue',()=>{const s=createScheduler(manifest);s.startGlobal();s.promoteIssue(2);s.stopGlobal();assert.equal(s.state,'stopped');const first=s.nextItem();assert.equal(first.item.url,'c');s.finish(first.item.url);const second=s.nextItem();assert.equal(second.item.url,'e');s.finish(second.item.url);assert.equal(s.nextItem(),null);assert.equal(s.snapshot().globalPending,0)});
test('a later explicit start reconstructs stopped global work without duplicates',()=>{const s=createScheduler(manifest);s.startGlobal();s.stopGlobal();s.startGlobal();assert.equal(s.nextItem().item.url,'a');assert.equal(s.snapshot().globalPending,5)});
test('restore preserves the saved global state after navigation policy is applied by the runtime',()=>{const s=createScheduler(manifest);assert.equal(s.restore({state:'running'}),'running');assert.equal(s.nextItem().item.url,'a')});
test('restore preserves paused and stopped states',()=>{const p=createScheduler(manifest);assert.equal(p.restore({state:'paused'}),'paused');assert.equal(p.nextItem(),null);const s=createScheduler(manifest);assert.equal(s.restore({state:'stopped'}),'stopped');assert.equal(s.nextItem(),null)});
test('completed and active URLs are never enqueued twice',()=>{const s=createScheduler(manifest,['a']);s.startGlobal();const first=s.nextItem();assert.equal(first.item.url,'b');s.promoteIssue(1);assert.equal(s.snapshot().priorityPending,2);s.markCompleted('b');s.enqueueGlobal();assert.equal(s.snapshot().completed,2)});
test('failed global resource is checkpointed at the head for explicit retry',()=>{const s=createScheduler(manifest);s.startGlobal();const first=s.nextItem();s.deferGlobal(first.item);s.finish(first.item.url);s.pauseGlobal();assert.equal(s.state,'paused');assert.equal(s.snapshot().globalPending,6);s.resumeGlobal();assert.equal(s.nextItem().item.url,'a')});
test('strict priority never lets global work pass a pending Prefetch queue',()=>{const s=createScheduler(manifest);s.startGlobal();s.promoteIssue(1);for(let i=0;i<4;i++){const n=s.nextItem();assert.equal(n.source,'priority');s.finish(n.item.url)}assert.equal(s.nextItem().source,'global')});

test('scheduler never admits more than one active transfer',()=>{const s=createScheduler(manifest);s.startGlobal();const first=s.nextItem();assert.ok(first);assert.equal(s.nextItem(),null);s.finish(first.item.url);assert.ok(s.nextItem())});

test('disabling prefetch clears only the priority queue and preserves global work',()=>{const s=createScheduler(manifest);s.startGlobal();s.promoteIssue(1);s.clearPriority();assert.equal(s.snapshot().priorityPending,0);assert.equal(s.snapshot().globalPending,6);assert.equal(s.nextItem().source,'global')});

test('disabling prefetch moves pending priority items back to the active global queue',()=>{const s=createScheduler(manifest);s.startGlobal();s.promoteIssue(1);s.clearPriority();assert.equal(s.snapshot().priorityPending,0);assert.equal(s.snapshot().globalPending,6);assert.equal(s.nextItem().source,'global')});

test('current Reader page always precedes Prefetch and global queues',()=>{const s=createScheduler(manifest);s.startGlobal();s.promoteIssue(1);s.setReaderPriority(['d','b'],'priority');const first=s.nextItem();assert.equal(first.source,'reader');assert.equal(first.item.url,'d');s.finish(first.item.url);assert.equal(s.nextItem().source,'reader');});
test('changing Reader page demotes the previous page without duplicates',()=>{const s=createScheduler(manifest);s.startGlobal();s.promoteIssue(1);s.setReaderPriority(['a','b'],'priority');assert.equal(s.nextItem().item.url,'a');s.finish('a');s.setReaderPriority(['d'],'priority');assert.equal(s.snapshot().readerPending,1);assert.equal(s.snapshot().priorityPending,2);assert.equal(s.nextItem().item.url,'d');s.finish('d');assert.equal(s.nextItem().item.url,'f');s.finish('f');assert.equal(s.nextItem().item.url,'b');});
test('Reader page promotion removes duplicate entries from both lower queues',()=>{const s=createScheduler(manifest);s.startGlobal();s.promoteIssue(1);s.setReaderPriority(['a','f'],'priority');assert.equal(s.snapshot().readerPending,2);assert.equal(s.snapshot().priorityPending,2);assert.equal(s.snapshot().globalPending,2);s.setReaderPriority(['a','f'],'priority');assert.equal(s.snapshot().readerPending,2);});
test('Reader priority queue demotes to global without violating a paused session',()=>{const s=createScheduler(manifest);s.startGlobal();s.pauseGlobal();s.setReaderPriority(['c'],'global');const n=s.nextItem();assert.equal(n.source,'reader');assert.equal(n.item.url,'c');s.finish('c');s.markCompleted('c');s.setReaderPriority([],'global');assert.equal(s.snapshot().readerPending,0);assert.equal(s.snapshot().globalPending,5);assert.equal(s.nextItem(),null);});
test('Reader priority queue remains sequential',()=>{const s=createScheduler(manifest);s.setReaderPriority(['a','b'],'none');const first=s.nextItem();assert.equal(first.item.url,'a');assert.equal(s.nextItem(),null);s.finish('a');assert.equal(s.nextItem().item.url,'b');});

test('pausing global demotes Reader work back to the paused queue and resume promotes the current page again',()=>{const s=createScheduler(manifest);s.startGlobal();s.setReaderPriority(['a'],'global');s.pauseGlobal();s.setReaderPriority([],'global');assert.equal(s.snapshot().readerPending,0);assert.equal(s.snapshot().globalPending,6);assert.equal(s.nextItem(),null);assert.equal(s.resumeGlobal(),true);s.setReaderPriority(['a'],'global');const n=s.nextItem();assert.equal(n.source,'reader');assert.equal(n.item.url,'a');});

const homeManifest=[...manifest,{url:'cover-1',issues:[1],home:true},{url:'cover-2',issues:[2],home:true}];
test('home-cover queue is opt-in and excluded from global catalogue downloads',()=>{const s=createScheduler(homeManifest);s.startGlobal();assert.equal(s.snapshot().globalPending,6);s.setHomeCoverQueue(['cover-1','cover-2']);assert.equal(s.snapshot().homeCoverPending,2);const first=s.nextItem();assert.equal(first.source,'home-cover');assert.equal(first.item.url,'cover-1');s.finish(first.item.url);s.markCompleted(first.item.url);const second=s.nextItem();assert.equal(second.source,'home-cover');assert.equal(second.item.url,'cover-2');s.finish(second.item.url);s.markCompleted(second.item.url);assert.equal(s.snapshot().homeCoverPending,0);assert.equal(s.snapshot().globalPending,6)});
test('Reader page remains above Prefetch, which remains above home covers and global',()=>{const s=createScheduler([{url:'priority-1',issues:[1]},{url:'cover-1',issues:[1],home:true},{url:'reader-1',issues:[1]},{url:'global-1',issues:[2]}]);s.startGlobal();s.promoteIssue(1);s.setHomeCoverQueue(['cover-1']);s.setReaderPriority(['reader-1'],'none');const reader=s.nextItem();assert.equal(reader.source,'reader');s.finish(reader.item.url);const priority=s.nextItem();assert.equal(priority.source,'priority');s.finish(priority.item.url);const cover=s.nextItem();assert.equal(cover.source,'home-cover');s.finish(cover.item.url);const global=s.nextItem();assert.equal(global.source,'global')});

test('disabling and quickly re-enabling home covers preserves an in-flight item for retry',()=>{const s=createScheduler(homeManifest);s.setHomeCoverQueue(['cover-1','cover-2']);const active=s.nextItem();assert.equal(active.source,'home-cover');s.clearHomeCoverQueue();assert.equal(s.snapshot().homeCoverPending,0);s.setHomeCoverQueue(['cover-1','cover-2']);assert.equal(s.snapshot().homeCoverPending,1);s.finish(active.item.url);s.deferHomeCover(active.item);assert.equal(s.snapshot().homeCoverPending,2);const retry=s.nextItem();assert.equal(retry.item.url,'cover-1');assert.equal(retry.source,'home-cover');s.finish(retry.item.url);s.markCompleted(retry.item.url);assert.equal(s.snapshot().completed,1);});
test('home-cover, Reader, Prefetch and global queues share one active transfer slot',()=>{const s=createScheduler([{url:'reader',issues:[1]},{url:'prefetch',issues:[1]},{url:'global',issues:[2]},{url:'cover',issues:[1],home:true}]);s.startGlobal();s.promoteIssue(1);s.setHomeCoverQueue(['cover']);s.setReaderPriority(['reader'],'none');const first=s.nextItem();assert.equal(first.source,'reader');assert.equal(s.nextItem(),null);s.finish(first.item.url);const second=s.nextItem();assert.equal(second.source,'priority');assert.equal(s.nextItem(),null);s.finish(second.item.url);const third=s.nextItem();assert.equal(third.source,'home-cover');assert.equal(s.nextItem(),null);s.finish(third.item.url);assert.equal(s.nextItem().source,'global')});

test('home-cover queue can be deferred across navigation and explicitly cleared',()=>{const s=createScheduler(homeManifest);s.setHomeCoverQueue(['cover-1','cover-2']);const first=s.nextItem();s.deferHomeCover(first.item);s.finish(first.item.url);assert.equal(s.snapshot().homeCoverPending,2);assert.equal(s.nextItem().item.url,'cover-1');s.clearHomeCoverQueue();assert.equal(s.snapshot().homeCoverPending,0);s.finish('cover-1');assert.equal(s.nextItem(),null)});

test('Reader always preempts the selection order ahead of Prefetch, covers and global',()=>{const s=createScheduler([{url:'reader',issues:[1]},{url:'prefetch',issues:[1]},{url:'cover',home:true},{url:'global',issues:[2]}]);s.startGlobal();s.promoteIssue(1);s.setHomeCoverQueue(['cover']);s.setReaderPriority(['reader'],'none');const order=[];for(let i=0;i<4;i++){const n=s.nextItem();order.push(n.source);s.finish(n.item.url)}assert.deepEqual(order,['reader','priority','home-cover','global'])});

test('preempted Prefetch resource is requeued at the head without duplication',()=>{const s=createScheduler(manifest);s.promoteIssue(1);const first=s.nextItem();assert.equal(first.source,'priority');s.deferPriority(first.item);s.finish(first.item.url);assert.equal(s.nextItem().item.url,first.item.url);assert.equal(s.snapshot().priorityPending,3)});


test('manifest shards append incrementally and deduplicate shared URLs',()=>{const s=createScheduler([{url:'a',issues:[1]}]);assert.equal(s.appendAssets([{url:'b',issues:[2]},{url:'a',issues:[3]}]),1);s.startGlobal();assert.equal(s.snapshot().globalPending,2);assert.equal(s.nextItem().item.url,'a');s.finish('a');assert.equal(s.nextItem().item.url,'b');});
test('manifest append rejects conflicting metadata without mutating the catalogue',()=>{const s=createScheduler([{url:'a',type:'image',size:10,crc32:1,issues:[1]}]);assert.throws(()=>s.appendAssets([{url:'a',type:'image',size:11,crc32:1,issues:[2]}]),/Conflicting/);s.startGlobal();assert.equal(s.snapshot().globalPending,1);});
test('new shards join a running global queue without duplicating prior assets',()=>{const s=createScheduler([{url:'a',issues:[1]}]);s.startGlobal();assert.equal(s.snapshot().globalPending,1);assert.equal(s.appendAssets([{url:'b',issues:[2]},{url:'b',issues:[3]}]),1);assert.equal(s.snapshot().globalPending,2);});

test('pruning removes inactive shard entries from every queue but preserves completion checkpoints',()=>{
  const s=createScheduler([{url:'a',issues:[1]},{url:'b',issues:[2]},{url:'c',issues:[3],home:true}]);
  s.startGlobal();
  assert.equal(s.snapshot().globalPending,2);
  assert.equal(s.removeAssets(['a','c']),2);
  assert.equal(s.snapshot().globalPending,1);
  assert.equal(s.snapshot().homeCoverPending,0);
  assert.equal(s.nextItem().item.url,'b');
  s.markCompleted('b');
  s.finish('b');
  assert.equal(s.removeAssets(['b']),1);
  assert.equal(s.appendAssets([{url:'b',issues:[2]}]),1);
  assert.equal(s.snapshot().globalPending,0);
  assert.equal(s.snapshot().completed,1);
});

test('pruning never removes an asset while its transfer slot is active',()=>{
  const s=createScheduler([{url:'active',issues:[1]},{url:'queued',issues:[1]}]);
  s.startGlobal();
  const active=s.nextItem();
  assert.equal(active.item.url,'active');
  assert.equal(s.removeAssets(['active','queued']),1);
  assert.equal(s.snapshot().active,1);
  assert.equal(s.snapshot().globalPending,0);
  s.finish('active');
  assert.equal(s.removeAssets(['active']),1);
});
