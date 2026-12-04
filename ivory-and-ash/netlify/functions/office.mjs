// Shows the owner's office dashboard at a private link, for a browser or an office screen.
//   GET  /office/<token>   the dashboard as the office last published it
//   POST /office/<token>   the passcode, when one is set
// The office writes the page into this site's "quotes" store under a long random token
// (key board/<token>). This function only reads it: nothing here can change the office, and
// there is no address that lists anything. Every answer is marked not-to-be-indexed and never
// cached. Setting OFFICE_PASSCODE on the site adds a passcode on top of the link.
import { getStore } from '@netlify/blobs';
import { createHash, timingSafeEqual } from 'node:crypto';

const TOKEN = /^[a-f0-9]{32}$/;
const WINDOW_MS = 10 * 60 * 1000;
const hits = new Map();
function limited(key, max) {
  const now = Date.now();
  const recent = (hits.get(key) || []).filter((t) => now - t < WINDOW_MS);
  if (recent.length >= max) { hits.set(key, recent); return true; }
  recent.push(now); hits.set(key, recent);
  if (hits.size > 5000) hits.clear();
  return false;
}

const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const HEADERS = { 'Cache-Control': 'private, no-store', 'X-Robots-Tag': 'noindex, nofollow, noarchive', 'Referrer-Policy': 'no-referrer', 'X-Frame-Options': 'DENY' };
const CSP = "default-src 'none'; style-src 'unsafe-inline'; font-src data:; img-src data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'";
const html = (status, body, extra) => new Response(body, { status, headers: { ...HEADERS, 'Content-Type': 'text/html; charset=utf-8', 'Content-Security-Policy': CSP, ...(extra || {}) } });
const shell = (title, inner) => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(title)}</title>
<style>body{margin:0;background:#f5f0e6;color:#2a2927;font:400 16px/1.7 "Jost","Helvetica Neue",Arial,sans-serif}main{max-width:26rem;margin:18vh auto 0;padding:0 1.5rem;text-align:center}
h1{font:400 2.2rem/1.1 Cormorant,"Cormorant Garamond",Georgia,serif;margin:0 0 1rem}p{color:#5d5953;margin:0 0 1rem}.err{color:#8a2c1f}
input{width:100%;font:400 16px/1.4 inherit;padding:11px 12px;border:1px solid #2a2927;border-radius:0;background:#fff;text-align:center}
button{margin-top:14px;font:500 12px/1 inherit;letter-spacing:.24em;text-transform:uppercase;background:#2a2927;color:#f5f0e6;border:1px solid #2a2927;padding:15px 26px;cursor:pointer}</style></head>
<body><main>${inner}</main></body></html>`;
const plain = (title, text) => shell(title, `<h1>${esc(title)}</h1><p>${esc(text)}</p>`);
const ask = (token, problem) => shell('Office', `<h1>Office</h1><p>Enter the passcode to open the dashboard.</p>${problem ? `<p class="err">${esc(problem)}</p>` : ''}
<form method="POST" action="/office/${token}"><input type="password" name="passcode" required maxlength="200" autocomplete="current-password" aria-label="Passcode" autofocus><button type="submit">Open</button></form>`);

const digest = (token, passcode) => createHash('sha256').update(`${token}:${passcode}`).digest('hex');
const same = (a, b) => { const x = Buffer.from(String(a)); const y = Buffer.from(String(b)); return x.length === y.length && timingSafeEqual(x, y); };
const cookie = (req) => { const m = /(?:^|;\s*)ob=([a-f0-9]{64})/.exec(req.headers.get('cookie') || ''); return m ? m[1] : ''; };

export default async (req, context) => {
  const { token } = context.params || {};
  const gone = () => html(404, plain('This link is not active', 'The page at this address is not available.'));
  if (!TOKEN.test(token || '')) return gone();
  const ip = context.ip || req.headers.get('x-nf-client-connection-ip') || 'unknown';
  if (limited(`v:${ip}`, 120)) return html(429, plain('One moment', 'Too many requests from this connection. Please try again in a few minutes.'));

  const store = getStore({ name: 'quotes', consistency: 'strong' });
  const board = await store.get(`board/${token}`, { type: 'json' });
  if (!board || !board.html) return gone();

  const passcode = (process.env.OFFICE_PASSCODE || '').trim();
  if (req.method === 'POST') {
    if (!passcode) return new Response(null, { status: 303, headers: { ...HEADERS, Location: `/office/${token}` } });
    if (limited(`p:${ip}`, 8)) return html(429, plain('One moment', 'Too many tries from this connection. Please try again in a few minutes.'));
    let form;
    try { form = new URLSearchParams((await req.text()).slice(0, 1000)); } catch { form = new URLSearchParams(); }
    if (!same(digest(token, String(form.get('passcode') || '').trim()), digest(token, passcode))) return html(401, ask(token, 'That passcode is not right.'));
    return new Response(null, { status: 303, headers: { ...HEADERS, Location: `/office/${token}`, 'Set-Cookie': `ob=${digest(token, passcode)}; Path=/office/; Max-Age=2592000; HttpOnly; Secure; SameSite=Strict` } });
  }
  if (req.method !== 'GET') return new Response('Method not allowed', { status: 405, headers: HEADERS });
  if (passcode && !same(cookie(req), digest(token, passcode))) return html(401, ask(token));
  return html(200, String(board.html));
};

export const config = { path: '/office/:token' };
