// Shows a client their quote or change order at a private link and records their acceptance.
// An invoice is
// shown the same way, with what is due and how to pay in place of the Accept panel.
//   GET  /q/<token>          the quote, with an Accept panel (or who accepted it, and when)
//   GET  /q/<token>/pdf      the same quote as a PDF to keep
//   POST /q/<token>/accept   the client's name and their agreement
// The office puts each approved quote in this site's "quotes" store under a long random token,
// and reads acceptances back from it. This function can only read a quote and add an acceptance
// beside it: it cannot publish, change or withdraw one, and there is no address that lists them.
// The link is the key, so every answer is marked not-to-be-indexed and never cached.
import { getStore } from '@netlify/blobs';

const TOKEN = /^[a-f0-9]{32}$/;
const WINDOW_MS = 10 * 60 * 1000;
const MAX_PER_WINDOW = 12;
const hits = new Map();

function limited(ip) {
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter((t) => now - t < WINDOW_MS);
  if (recent.length >= MAX_PER_WINDOW) { hits.set(ip, recent); return true; }
  recent.push(now);
  hits.set(ip, recent);
  if (hits.size > 5000) hits.clear();
  return false;
}

const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const HEADERS = {
  'Cache-Control': 'private, no-store',
  'X-Robots-Tag': 'noindex, nofollow, noarchive',
  'Referrer-Policy': 'no-referrer',
  'X-Frame-Options': 'DENY',
};
const CSP = "default-src 'none'; style-src 'unsafe-inline'; font-src data:; img-src data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'";
const html = (status, body) => new Response(body, { status, headers: { ...HEADERS, 'Content-Type': 'text/html; charset=utf-8', 'Content-Security-Policy': CSP } });

// Calgary is UTC-6 all year, so dates and times are shown that way.
const localDate = (d) => new Date(d.getTime() - 6 * 3600 * 1000).toISOString().slice(0, 10);
const longWhen = (iso) => new Intl.DateTimeFormat('en-CA', { timeZone: 'Etc/GMT+6', dateStyle: 'long', timeStyle: 'short' }).format(new Date(iso));

const plain = (title, text, co) => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(title)}</title>
<style>body{margin:0;background:#f5f0e6;color:#2a2927;font:400 16px/1.7 "Jost","Helvetica Neue",Arial,sans-serif}main{max-width:34rem;margin:18vh auto 0;padding:0 1.5rem;text-align:center}
h1{font:400 2.4rem/1.1 Cormorant,"Cormorant Garamond",Georgia,serif;margin:0 0 1rem}p{color:#5d5953;margin:0 0 1rem}a{color:#8a6c3f}</style></head>
<body><main><h1>${esc(title)}</h1><p>${esc(text)}</p>${co ? `<p>${[co.phone, co.email].filter(Boolean).map(esc).join(' &nbsp;·&nbsp; ')}</p>` : ''}</main></body></html>`;

const PANEL_CSS = `
.qa{max-width:816px;margin:0 auto 48px;background:var(--paper,#fbf8f2);padding:34px 72px 40px;border-top:1px solid var(--hair,#e4dccb);box-shadow:0 12px 40px rgba(42,41,39,.08)}
.qa h2{font:400 30px/1.15 var(--serif,Georgia,serif);margin:6px 0 10px}
.qa p{margin:0 0 14px;color:var(--soft,#5d5953)}
.qa .lbl{margin-bottom:4px}
.qa label{display:block;font-size:13px;color:var(--soft,#5d5953);margin:0 0 6px}
.qa input[type=text]{width:100%;max-width:26rem;font:400 16px/1.4 var(--sans,Arial,sans-serif);color:var(--ink,#2a2927);padding:11px 12px;border:1px solid var(--ink,#2a2927);border-radius:0;background:#fff}
.qa .ck{display:flex;gap:10px;align-items:flex-start;margin:16px 0 20px;color:var(--ink,#2a2927);font-size:14px;max-width:34rem}
.qa .ck input{margin:4px 0 0;width:16px;height:16px;flex:none;accent-color:var(--ink,#2a2927)}
.qa button{font:500 12px/1 var(--sans,Arial,sans-serif);letter-spacing:.24em;text-transform:uppercase;background:var(--ink,#2a2927);color:#f5f0e6;border:1px solid var(--ink,#2a2927);border-radius:0;padding:16px 26px;cursor:pointer}
.qa button:hover{background:var(--paper,#fbf8f2);color:var(--ink,#2a2927)}
.qa .row{display:flex;flex-wrap:wrap;gap:14px 26px;align-items:center}
.qa a{color:var(--b,#8a6c3f)}
.qa .err{color:#8a2c1f}
.qa .done{font:italic 400 21px/1.45 var(--serif,Georgia,serif);color:var(--ink,#2a2927)}
@media screen{.page{margin-bottom:0!important}.sign{display:none}}
@media print{.qa{display:none}}
@media(max-width:640px){.qa{padding:26px 22px 30px}}
`;

function panel(doc, token, accepted, problem) {
  const co = doc.company || {};
  const pdf = doc.pdf ? `<a href="/q/${token}/pdf">Download a PDF copy</a>` : '';
  const ask = `Questions first? Call ${esc(co.phone || 'us')}${co.email ? ` or write to ${esc(co.email)}` : ''}.`;
  if (doc.kind === 'invoice') {
    if (doc.paid_in_full) return `<section class="qa"><div class="lbl">Paid</div><p class="done">This invoice is paid in full. Thank you.</p><p class="row">${pdf}</p></section>`;
    return `<section class="qa"><div class="lbl">Payment</div><h2>${esc(doc.balance || doc.total || '')} due${doc.due_long ? ` by ${esc(doc.due_long)}` : ''}</h2>
${doc.how_to_pay ? `<p>${esc(doc.how_to_pay)}</p>` : ''}<p class="row">${pdf}</p><p style="margin-top:18px">${ask.replace('Questions first?', 'Questions?')}</p></section>`;
  }
  const change = doc.kind === 'change_order';
  if (accepted && change) {
    return `<section class="qa"><div class="lbl">Approved</div><p class="done">Approved by ${esc(accepted.name)} on ${esc(longWhen(accepted.at))}</p>
<p>Thank you. This change is now part of your agreement, and we will carry on with the work.</p><p class="row">${pdf}</p></section>`;
  }
  if (accepted) {
    return `<section class="qa"><div class="lbl">Accepted</div><p class="done">Accepted by ${esc(accepted.name)} on ${esc(longWhen(accepted.at))}</p>
<p>Thank you. We will be in touch to confirm your start date${doc.deposit ? `, and your deposit invoice for ${esc(doc.deposit)} will follow by email` : ''}.</p><p class="row">${pdf}</p></section>`;
  }
  if (doc.valid_until && localDate(new Date()) > doc.valid_until) {
    return `<section class="qa"><div class="lbl">This quote has expired</div><p>The price was held until ${esc(doc.valid_until_long || doc.valid_until)}. We would be glad to refresh it for you.</p><p>${ask}</p><p class="row">${pdf}</p></section>`;
  }
  if (change) {
    return `<section class="qa"><div class="lbl">Approval</div><h2>Approve this change?</h2>
<p>Approving here is the same as signing the change order. It becomes part of your agreement${doc.days ? `, and adds ${esc(doc.days)} working day${Number(doc.days) === 1 ? '' : 's'} to the completion date` : ''}. This work starts once it is approved.</p>
${problem ? `<p class="err">${esc(problem)}</p>` : ''}
<form method="POST" action="/q/${token}/accept">
<label for="qa-name">Your full name</label><input id="qa-name" type="text" name="name" required minlength="3" maxlength="120" autocomplete="name">
<label class="ck"><input type="checkbox" name="agree" value="yes" required><span>I approve this change order as written, for the total of ${esc(doc.total || '')}${doc.tax_included ? `, ${esc(doc.tax_included)} included` : ''}.</span></label>
<div class="row"><button type="submit">Approve this change</button>${pdf}</div>
</form><p style="margin-top:18px">${ask}</p></section>`;
  }
  return `<section class="qa"><div class="lbl">Acceptance</div><h2>Ready to go ahead?</h2>
<p>Accepting here is the same as signing the quote. ${doc.deposit ? `Your deposit invoice for ${esc(doc.deposit)} follows by email, and the deposit confirms your place on the schedule.` : 'We will be in touch to confirm your start date.'}</p>
${problem ? `<p class="err">${esc(problem)}</p>` : ''}
<form method="POST" action="/q/${token}/accept">
<label for="qa-name">Your full name</label><input id="qa-name" type="text" name="name" required minlength="3" maxlength="120" autocomplete="name">
<label class="ck"><input type="checkbox" name="agree" value="yes" required><span>I accept this quote as written, for the total of ${esc(doc.total || '')}${doc.tax_included ? `, ${esc(doc.tax_included)} included` : ''}.</span></label>
<div class="row"><button type="submit">Accept this quote</button>${pdf}</div>
</form><p style="margin-top:18px">${ask}</p></section>`;
}

function page(doc, token, accepted, problem) {
  let out = String(doc.html || '');
  out = out.replace('</style>', `${PANEL_CSS}</style>`);
  // The office's own "draft / approved" badge is for the owner, not the client.
  out = out.replace(/<div class="draft">[^<]*<\/div>/, '');
  return out.replace('</body>', `${panel(doc, token, accepted, problem)}</body>`);
}

// Tells the office straight away, the same way a new enquiry does. Optional: the office also
// looks for acceptances on its hourly round. No client details are sent.
async function wakeOffice() {
  const url = (process.env.OFFICE_FIRE_URL || '').trim();
  const token = (process.env.OFFICE_FIRE_TOKEN || '').trim();
  if (!url || !token) return;
  try {
    const res = await fetch(url, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json', 'anthropic-version': '2023-06-01', 'anthropic-beta': 'experimental-cc-routine-2026-04-01' },
      body: JSON.stringify({ text: 'A client has just accepted a quote or approved a change order on the website (form: quote-acceptance). Run the lead pickup now.' }),
      signal: AbortSignal.timeout(8000),
    });
    if (!res.ok) console.error('office wake-up refused', res.status);
  } catch (err) {
    console.error('office wake-up failed', String((err && err.message) || err).slice(0, 120));
  }
}

export default async (req, context) => {
  const { token, action } = context.params || {};
  const gone = () => html(404, plain('This link is not active', 'The page at this address is no longer available. If you were expecting one, please get in touch and we will send it again.'));
  if (!TOKEN.test(token || '')) return gone();

  const ip = context.ip || req.headers.get('x-nf-client-connection-ip') || 'unknown';
  if (limited(ip)) return html(429, plain('One moment', 'Too many requests from this connection. Please try again in a few minutes.'));

  const store = getStore({ name: 'quotes', consistency: 'strong' });
  const doc = await store.get(`doc/${token}`, { type: 'json' });
  if (!doc) return gone();
  if (doc.withdrawn) return html(410, plain('This page has been replaced', 'We have updated this document. Please use the link in our most recent email, or get in touch and we will send it again.', doc.company));
  const accepted = doc.kind === 'invoice' ? null : await store.get(`accepted/${token}`, { type: 'json' });

  if (!action && req.method === 'GET') return html(200, page(doc, token, accepted));

  if (action === 'pdf' && req.method === 'GET') {
    if (!doc.pdf) return gone();
    return new Response(Buffer.from(doc.pdf, 'base64'), { status: 200, headers: { ...HEADERS, 'Content-Type': 'application/pdf', 'Content-Disposition': `inline; filename="${String(doc.id || 'quote').replace(/[^A-Za-z0-9-]/g, '')}.pdf"` } });
  }

  if (action === 'accept' && req.method === 'POST') {
    const back = new Response(null, { status: 303, headers: { ...HEADERS, Location: `/q/${token}` } });
    if (accepted || doc.kind === 'invoice') return back;
    if (doc.valid_until && localDate(new Date()) > doc.valid_until) return back;
    let form;
    try { form = new URLSearchParams((await req.text()).slice(0, 4000)); } catch { form = new URLSearchParams(); }
    const name = String(form.get('name') || '').replace(/\s+/g, ' ').trim().slice(0, 120);
    if (name.length < 3 || !/\p{L}/u.test(name)) return html(400, page(doc, token, null, 'Please type your full name.'));
    if (form.get('agree') !== 'yes') return html(400, page(doc, token, null, doc.kind === 'change_order' ? 'Please tick the box to approve the change.' : 'Please tick the box to accept the quote.'));
    // Written only if nobody accepted in the meantime, so the first acceptance stands.
    const record = { quote: doc.id, version: doc.version || 1, total: doc.total || '', name, at: new Date().toISOString(), ip, agent: String(req.headers.get('user-agent') || '').slice(0, 200) };
    await store.setJSON(`accepted/${token}`, record, { onlyIfNew: true });
    context.waitUntil?.(wakeOffice());
    return back;
  }

  return new Response('Method not allowed', { status: 405, headers: HEADERS });
};

export const config = { path: ['/q/:token', '/q/:token/:action'] };
