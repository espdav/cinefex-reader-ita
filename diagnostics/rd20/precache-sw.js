/* RD-20 prototype: stores the packs that the browser has downloaded, even with the Reader closed.
   Its scope is this folder only: it controls no page of the Reader and answers no request. */
'use strict';
const version = new URL(location.href).search;
importScripts('../../assets/js/media-cache/storage.js' + version, '../../assets/js/media-cache/engine.js' + version, 'precache-core.js' + version, 'video-store.js' + version);
const Videos = CinefexRD20VideoStore, Core = CinefexRD20PrecacheCore, Storage = CinefexMediaCacheStorage, Engine = CinefexMediaCacheEngine;
addEventListener('install', () => skipWaiting());
async function finish(event, result) {
  const ids = [Core.IMAGES, Core.VIDEOS].find(k => k.ID === event.registration.id);
  if (!ids) return;
  const db = await Storage.open('cinefex-rd20-private-v1');
  let films = null;
  try {
    const plan = await Core.records(db).get(ids.PLAN);
    if (plan?.packs.some(p => p.video)) films = await Videos.open();
    const out = await Core.settle({ ids, videos: films && Videos.create(films), videoLimit: Videos.LIMIT, registration: event.registration, result, records: Core.records(db), store: Storage.create(db), crc32: Engine.crc32, lock: work => navigator.locks.request(Videos.WRITING, work) });
    if (out && result === 'success') await event.updateUI?.({ title: `Cinefex Reader: ${ids === Core.VIDEOS ? 'video' : 'immagini'} ✓` }).catch(() => {});
  } finally { db.close(); films?.close(); }
  for (const client of await clients.matchAll({ type: 'window', includeUncontrolled: true })) client.postMessage({ cinefexPrecache: result });
}
addEventListener('backgroundfetchsuccess', event => event.waitUntil(finish(event, 'success')));
addEventListener('backgroundfetchfail', event => event.waitUntil(finish(event, 'failed')));
addEventListener('backgroundfetchabort', event => event.waitUntil(finish(event, 'aborted')));
addEventListener('backgroundfetchclick', event => event.waitUntil(clients.openWindow('../../?rd20-prototype=1')));
