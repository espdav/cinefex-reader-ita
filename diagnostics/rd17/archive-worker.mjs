/* RD-17: runs on Cloudflare Pages (as _worker.js) before every file of the archive, and gives it only to who has the code.
   The code is the secret READER_CODE of the Pages project: never in this repository. Without it everything is refused.
   Videos are not here: /video/<name> sends the browser to a private Backblaze B2 bucket with a permission of a few hours
   (secrets VIDEO_ENDPOINT, VIDEO_BUCKET, VIDEO_KEY_ID and VIDEO_KEY). No video goes through Cloudflare. */
const CORS = { 'access-control-allow-origin': '*', 'access-control-expose-headers': 'Content-Range, Content-Length', 'x-robots-tag': 'noindex' };
const plain = code => String(code || '').toLowerCase().replace(/[\s-]/g, '');
const digest = async text => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)));
const refuse = (status, reason) => new Response(reason, { status, headers: { ...CORS, 'cache-control': 'no-store', 'content-type': 'text/plain; charset=utf-8' } });

async function allowed(given, expected) {
  if (plain(expected).length < 20) return false; // Missing or too easy to guess.
  const [a, b] = await Promise.all([digest(plain(given)), digest(plain(expected))]);
  return a.reduce((difference, byte, i) => difference | byte ^ b[i], 0) === 0;
}

// Address valid for some hours (AWS Signature Version 4, which the S3 interface of Backblaze understands).
async function sign({ host, path, region, id, key, now = new Date(), seconds = 21600 }) {
  const bytes = text => new TextEncoder().encode(text), hex = data => [...data].map(b => b.toString(16).padStart(2, '0')).join('');
  const mac = async (secret, text) => new Uint8Array(await crypto.subtle.sign('HMAC', await crypto.subtle.importKey('raw', secret, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), bytes(text)));
  const time = now.toISOString().replace(/[-:]|\.\d+/g, ''), day = time.slice(0, 8), scope = `${day}/${region}/s3/aws4_request`;
  const query = `X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=${encodeURIComponent(id + '/' + scope)}&X-Amz-Date=${time}&X-Amz-Expires=${seconds}&X-Amz-SignedHeaders=host`;
  const request = `GET\n${path}\n${query}\nhost:${host}\n\nhost\nUNSIGNED-PAYLOAD`;
  let secret = bytes('AWS4' + key);
  for (const step of [day, region, 's3', 'aws4_request']) secret = await mac(secret, step);
  return `https://${host}${path}?${query}&X-Amz-Signature=${hex(await mac(secret, `AWS4-HMAC-SHA256\n${time}\n${scope}\n${hex(await digest(request))}`))}`;
}
async function video(name, env, asText) {
  const [host, bucket, id, key] = [env.VIDEO_ENDPOINT, env.VIDEO_BUCKET, env.VIDEO_KEY_ID, env.VIDEO_KEY].map(v => String(v || '').trim().replace(/^https:\/\/|\/$/g, ''));
  const region = /^s3\.([a-z0-9-]+)\.backblazeb2\.com$/.exec(host)?.[1];
  if (!region || !/^[a-zA-Z0-9-]+$/.test(bucket) || !id || !key) return refuse(503, 'Video archive not configured');
  if (!/^[\w-][\w.-]*\.(mp4|m4v)$/i.test(name)) return refuse(404, 'Not found');
  const location = await sign({ host, path: `/${bucket}/${name}`, region, id, key }), headers = { ...CORS, 'cache-control': 'no-store', 'referrer-policy': 'no-referrer' };
  // As text for downloads: after a redirect to another site the browser would hide who is asking, and the bucket would refuse.
  return asText ? new Response(location, { headers: { ...headers, 'content-type': 'text/plain; charset=utf-8' } }) : new Response(null, { status: 302, headers: { ...headers, location } });
}

export default {
  async fetch(request, env) {
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: { ...CORS, 'access-control-allow-methods': 'GET, HEAD', 'access-control-allow-headers': 'Range' } });
    if (request.method !== 'GET' && request.method !== 'HEAD') return refuse(405, 'Method not allowed');
    const url = new URL(request.url);
    if (!await allowed(url.searchParams.get('k'), env.READER_CODE)) return refuse(403, 'Private archive');
    if (url.pathname.startsWith('/video/')) return video(url.pathname.slice(7), env, url.searchParams.has('link'));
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
