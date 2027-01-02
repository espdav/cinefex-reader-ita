/* RD-15, «Modalità offline». It is in this folder to see the requests of the whole site. It answers with the stored copy only
   when the network does not, and never for images and videos. Registered and removed by assets/js/offline.js. */
'use strict';
importScripts('assets/js/offline-core.js' + new URL(location.href).search);
const Core = CinefexOfflineCore, base = registration.scope;
addEventListener('install', () => skipWaiting());
addEventListener('activate', event => event.waitUntil(Promise.all([clients.claim(), registration.navigationPreload?.enable().catch(() => {})])));

async function stored(request, kind) {
  if (!await caches.has(Core.CACHE)) return null; // Turned off.
  const cache = await caches.open(Core.CACHE);
  if (kind === 'font') return await cache.match(request.url) || null;
  const file = Core.fileOf(request.url, base), found = await Core.read(cache, base, file);
  if (found || kind !== 'page' || !/^(?:[a-z]+\.html|issues\/\d+\/index\.html)$/.test(file)) return found;
  return await Core.ready(cache, base) ? missing() : null;
}
function missing() {
  return new Response(`<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cinefex Reader</title><style>:root{color-scheme:light dark}body{font:16px/1.6 Arial,sans-serif;max-width:34rem;margin:0 auto;padding:2rem 1.2rem}h1{font:normal 28px/1.2 Georgia,serif}a{color:#b13c2b}</style><h1>Pagina non ancora disponibile offline</h1><p>La preparazione della modalità offline non è finita: riprende da sola con la connessione.</p><p lang="en">This page is not available offline yet. Preparing goes on by itself when you are connected.</p><p><a href="${base}index.html">Home</a></p></html>`, { headers: { 'content-type': 'text/html; charset=utf-8' } });
}
addEventListener('fetch', event => {
  const { request } = event, kind = Core.mine({ url: request.url, method: request.method, mode: request.mode, range: request.headers.has('range') }, base);
  if (!kind) return;
  const saved = () => stored(request, kind).catch(() => null);
  event.respondWith((async () => {
    if (navigator.onLine === false) { const found = await saved(); if (found) return found; }
    try { return (kind === 'page' && await event.preloadResponse) || await fetch(request); } catch (error) { const found = await saved(); if (found) return found; throw error; }
  })());
});
