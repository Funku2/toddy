// Shows the owner's office dashboard at a private link, for a browser or an office screen.
//   GET  /office/<token>   the dashboard as the office last published it
//   POST /office/<token>   the passcode, when one is set
// The office writes the page into this site's "quotes" store under a long random token
// (key board/<token>). This function only reads it: nothing here can change the office, and
// there is no address that lists anything. Every answer is marked not-to-be-indexed and never
// cached. Setting OFFICE_PASSCODE on the site adds a passcode on top of the link (a page the
// office marks as its demonstration, which holds only made-up data, opens without it).
// Three things are worked out fresh each time the page opens, because the office only writes
// the page when something changes: the greeting, the date, and whether each routine the office
// lists under "watch" has missed its last turn.
import { getStore } from '@netlify/blobs';
import { createHash, randomBytes, timingSafeEqual } from 'node:crypto';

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
// The demonstration page runs one small script of its own (named by a one-time nonce) that asks this
// same address for a newer copy every few seconds. Nothing else gets to run.
const LIVE_CSP = (nonce) => `default-src 'none'; style-src 'unsafe-inline'; font-src data:; img-src data:; script-src 'nonce-${nonce}'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'`;
// The 3D view (?view=world) also loads the drawing library from this site and draws on a canvas.
const WORLD_CSP = (nonce) => `default-src 'none'; style-src 'unsafe-inline'; font-src data:; img-src data: blob:; script-src 'nonce-${nonce}'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'`;
const html = (status, body, extra, csp) => new Response(body, { status, headers: { ...HEADERS, 'Content-Type': 'text/html; charset=utf-8', 'Content-Security-Policy': csp || CSP, ...(extra || {}) } });
const shell = (title, inner) => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(title)}</title>
<style>body{margin:0;background:#f5f0e6;color:#2a2927;font:400 16px/1.7 "Jost","Helvetica Neue",Arial,sans-serif}main{max-width:26rem;margin:18vh auto 0;padding:0 1.5rem;text-align:center}
h1{font:400 2.2rem/1.1 Cormorant,"Cormorant Garamond",Georgia,serif;margin:0 0 1rem}p{color:#5d5953;margin:0 0 1rem}.err{color:#8a2c1f}
input{width:100%;font:400 16px/1.4 inherit;padding:11px 12px;border:1px solid #2a2927;border-radius:0;background:#fff;text-align:center}
button{margin-top:14px;font:500 12px/1 inherit;letter-spacing:.24em;text-transform:uppercase;background:#2a2927;color:#f5f0e6;border:1px solid #2a2927;padding:15px 26px;cursor:pointer}</style></head>
<body><main>${inner}</main></body></html>`;
const plain = (title, text) => shell(title, `<h1>${esc(title)}</h1><p>${esc(text)}</p>`);
const ask = (token, problem) => shell('Office', `<h1>Office</h1><p>Enter the passcode to open the dashboard.</p>${problem ? `<p class="err">${esc(problem)}</p>` : ''}
<form method="POST" action="/office/${token}"><input type="password" name="passcode" required maxlength="200" autocomplete="current-password" aria-label="Passcode" autofocus><button type="submit">Open</button></form>`);

// Calgary is UTC-6 all year.
const HOUR = 3600 * 1000;
// The time by which a routine should last have run, or 0 when that cannot be told.
//  hourly { from, to }: every hour while the Calgary clock reads from:00 to to:59. Whatever minute
//    of the hour it runs at, a run is never more than 100 minutes behind the one before it.
//  daily { hour, minute, days }: once on each listed weekday; it gets 45 minutes to finish.
function lastDue(w, now) {
  const at = (t) => new Date(t - 6 * HOUR);
  if (w.kind === 'hourly') {
    const from = Number(w.from); const to = Number(w.to);
    if (!Number.isFinite(from) || !Number.isFinite(to) || from > to) return 0;
    const x = now - 100 * 60000;
    if (at(x).getUTCHours() >= from && at(x).getUTCHours() <= to) return x;
    // Outside its hours: the last run of the most recent day, some time in the hour "to".
    let t = Math.floor((x - 6 * HOUR) / HOUR) * HOUR;
    for (let i = 0; i < 48; i++, t -= HOUR) if (new Date(t).getUTCHours() === to) return t + 6 * HOUR - 5 * 60000;
    return 0;
  }
  if (w.kind === 'daily') {
    const hour = Number(w.hour); const minute = Number(w.minute);
    const days = Array.isArray(w.days) ? w.days.map(Number) : [0, 1, 2, 3, 4, 5, 6];
    if (!Number.isFinite(hour) || !Number.isFinite(minute)) return 0;
    const lt = at(now - 45 * 60000);
    for (let i = 0; i < 8; i++) {
      const t = Date.UTC(lt.getUTCFullYear(), lt.getUTCMonth(), lt.getUTCDate() - i, hour, minute);
      if (t <= lt.getTime() && days.includes(new Date(t).getUTCDay())) return t + 6 * HOUR - 5 * 60000;
    }
  }
  return 0;
}
function fresh(board, now, view, nonce, page) {
  const lt = new Date(now - 6 * HOUR); const h = lt.getUTCHours();
  const greet = h < 5 ? 'Working late' : h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening';
  const date = lt.toLocaleDateString('en-CA', { timeZone: 'UTC', weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' });
  let out = String(page || board.html).split('%%GREET%%').join(greet).split('%%DATE%%').join(esc(date));
  out = out.split('%%VIEW%%').join(view).split('%%REV%%').join(esc(String(board.updated || '0').replace(/[^0-9A-Za-z:.+-]/g, ''))).split('%%NONCE%%').join(nonce);
  for (const w of Array.isArray(board.watch) ? board.watch.slice(0, 12) : []) {
    const id = String((w && w.id) || '').replace(/[^a-z]/g, ''); if (!id) continue;
    const last = Date.parse(w.last || ''); const due = lastDue(w, now);
    const state = !(last > 0) ? ['', 'No run seen yet'] : due && last < due ? ['ia-late', w.late_note || 'Missed its last run'] : ['ia-ok', w.ok_note || 'On schedule'];
    out = out.split(`%%H_${id}%%`).join(state[0]).split(`%%N_${id}%%`).join(esc(state[1]));
  }
  return out;
}

const digest = (token, passcode) => createHash('sha256').update(`${token}:${passcode}`).digest('hex');
const same = (a, b) => { const x = Buffer.from(String(a)); const y = Buffer.from(String(b)); return x.length === y.length && timingSafeEqual(x, y); };
const cookie = (req) => { const m = /(?:^|;\s*)ob=([a-f0-9]{64})/.exec(req.headers.get('cookie') || ''); return m ? m[1] : ''; };

export default async (req, context) => {
  const { token } = context.params || {};
  const gone = () => html(404, plain('This link is not active', 'The page at this address is not available.'));
  if (!TOKEN.test(token || '')) return gone();
  const ip = context.ip || req.headers.get('x-nf-client-connection-ip') || 'unknown';
  const liveAsk = req.method === 'GET' && req.headers.get('x-live') === '1';
  if (liveAsk ? limited(`l:${ip}`, 400) : limited(`v:${ip}`, 120)) return html(429, plain('One moment', 'Too many requests from this connection. Please try again in a few minutes.'));

  const store = getStore({ name: 'quotes', consistency: 'strong' });
  const board = await store.get(`board/${token}`, { type: 'json' });
  if (!board || !board.html) return gone();

  const passcode = board.demo === true ? '' : (process.env.OFFICE_PASSCODE || '').trim();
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
  const v = new URL(req.url).searchParams.get('view');
  // The 3D view (?view=world). It comes after the passcode check above, so a real office's town is as private as its dashboard.
  if (v === 'world' && board.world && board.world.html) {
    // The open page asks for newer figures every few seconds; it gets them as data, not as a whole page.
    if (liveAsk) return new Response(JSON.stringify({ rev: String(board.updated || '0'), data: board.world.data || null }), { status: 200, headers: { ...HEADERS, 'Content-Type': 'application/json; charset=utf-8' } });
    const nonce = randomBytes(16).toString('base64');
    return html(200, fresh(board, Date.now(), 'world', nonce, board.world.html), null, WORLD_CSP(nonce));
  }
  if (board.demo === true) {
    const view = v === 'wide' || v === 'tall' ? v : 'full';
    const nonce = randomBytes(16).toString('base64');
    return html(200, fresh(board, Date.now(), view, nonce), null, LIVE_CSP(nonce));
  }
  return html(200, fresh(board, Date.now(), 'full', ''));
};

export const config = { path: '/office/:token' };
