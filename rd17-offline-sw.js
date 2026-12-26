/* RD-15 in the RD-17 prototype, «Modalità offline». It must be in this folder to see the requests of the whole site, but it
   answers for the prototype only (?rd17-prototype=1), and only when the network does not. Registered and removed by
   diagnostics/rd17/offline.js. */
'use strict';
importScripts('diagnostics/rd17/offline-core.js' + new URL(location.href).search);
const Core = CinefexOfflineCore, base = registration.scope;
addEventListener('install', () => skipWaiting());
addEventListener('activate', event => event.waitUntil(clients.claim()));

async function stored(request, kind) {
  if (!await caches.has(Core.CACHE)) return null; // Turned off.
  if (kind !== 'page' && kind !== 'file' && !(await clients.matchAll({ type: 'window', includeUncontrolled: true })).some(c => Core.prototype(c.url))) return null;
  const cache = await caches.open(Core.CACHE);
  if (kind === 'font') return await cache.match(request.url) || null;
  const found = await Core.read(cache, base, Core.fileOf(request.url, base));
  return found || (kind === 'page' && request.destination === 'document' && await Core.ready(cache, base) ? missing() : null);
}
function missing() {
  const link = (path, text) => `<li><a href="${base}${path}?rd17-prototype=1">${text}</a></li>`;
  return new Response(`<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cinefex Reader</title><style>:root{color-scheme:light dark}body{font:16px/1.6 Arial,sans-serif;max-width:34rem;margin:0 auto;padding:2rem 1.2rem}h1{font:normal 28px/1.2 Georgia,serif}a{color:#b13c2b}li{margin:.6rem 0}</style><h1>Pagina non disponibile offline</h1><p>Sei senza connessione. Nel prototipo la modalità offline comprende queste pagine:</p><ul>${link('', 'Home')}${Core.ISSUES.map(n => link(`issues/${n}/`, 'Fascicolo ' + n)).join('')}</ul></html>`, { headers: { 'content-type': 'text/html; charset=utf-8' } });
}
addEventListener('fetch', event => {
  const { request } = event, kind = Core.mine({ url: request.url, method: request.method, mode: request.mode, referrer: request.referrer, range: request.headers.has('range') }, base);
  if (!kind) return;
  const saved = () => stored(request, kind).catch(() => null);
  event.respondWith((async () => {
    if (navigator.onLine === false) { const found = await saved(); if (found) return found; }
    try { return await fetch(request); } catch (error) { const found = await saved(); if (found) return found; throw error; }
  })());
});
