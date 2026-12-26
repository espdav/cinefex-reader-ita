/* RD-17 prototype: stores the packs that the browser has downloaded, even with the Reader closed.
   Its scope is this folder only: it controls no page of the Reader and answers no request. */
'use strict';
const version = new URL(location.href).search;
importScripts('../../assets/js/media-cache/storage.js' + version, '../../assets/js/media-cache/engine.js' + version, 'precache-core.js' + version);
const Core = CinefexRD17PrecacheCore, Storage = CinefexMediaCacheStorage, Engine = CinefexMediaCacheEngine;
addEventListener('install', () => skipWaiting());
async function finish(event, result) {
  if (event.registration.id !== Core.ID) return;
  const db = await Storage.open('cinefex-rd17-prototype-v1');
  try {
    const out = await Core.settle({ registration: event.registration, result, records: Core.records(db), store: Storage.create(db), crc32: Engine.crc32 });
    if (out && result === 'success') await event.updateUI?.({ title: 'Cinefex Reader: pre-caching ✓' }).catch(() => {});
  } finally { db.close(); }
  for (const client of await clients.matchAll({ type: 'window', includeUncontrolled: true })) client.postMessage({ cinefexPrecache: result });
}
addEventListener('backgroundfetchsuccess', event => event.waitUntil(finish(event, 'success')));
addEventListener('backgroundfetchfail', event => event.waitUntil(finish(event, 'failed')));
addEventListener('backgroundfetchabort', event => event.waitUntil(finish(event, 'aborted')));
addEventListener('backgroundfetchclick', event => event.waitUntil(clients.openWindow('../../?rd17-prototype=1')));
