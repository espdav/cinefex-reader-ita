/* RD-17: runs on Cloudflare Pages (as _worker.js) before every file of the archive, and gives it only to who has the code.
   The code is the secret READER_CODE of the Pages project: never in this repository. Without it everything is refused. */
const CORS = { 'access-control-allow-origin': '*', 'access-control-expose-headers': 'Content-Range, Content-Length', 'x-robots-tag': 'noindex' };
const plain = code => String(code || '').toLowerCase().replace(/[\s-]/g, '');
const digest = async text => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)));
const refuse = (status, reason) => new Response(reason, { status, headers: { ...CORS, 'cache-control': 'no-store', 'content-type': 'text/plain; charset=utf-8' } });

async function allowed(given, expected) {
  if (plain(expected).length < 20) return false; // Missing or too easy to guess.
  const [a, b] = await Promise.all([digest(plain(given)), digest(plain(expected))]);
  return a.reduce((difference, byte, i) => difference | byte ^ b[i], 0) === 0;
}

export default {
  async fetch(request, env) {
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: { ...CORS, 'access-control-allow-methods': 'GET, HEAD', 'access-control-allow-headers': 'Range' } });
    if (request.method !== 'GET' && request.method !== 'HEAD') return refuse(405, 'Method not allowed');
    const url = new URL(request.url);
    if (!await allowed(url.searchParams.get('k'), env.READER_CODE)) return refuse(403, 'Private archive');
    url.search = '';
    const file = await env.ASSETS.fetch(new Request(url, request)), headers = new Headers(file.headers);
    // For a missing file Pages answers with the home page.
    if (file.status === 200 && /\.(bin|json|png)$/.test(url.pathname) && /text\/html/.test(headers.get('content-type') || '')) return refuse(404, 'Not found');
    for (const [name, value] of Object.entries(CORS)) headers.set(name, value);
    // Kept by the browser that has the code, never by shared caches.
    headers.set('cache-control', /\.(bin|png)$/.test(url.pathname) && file.ok ? 'private, max-age=31536000, immutable' : 'private, no-cache');
    return new Response(file.body, { status: file.status, headers });
  },
};
