// Receives an enquiry taken by the telephone concierge (a Grok Voice agent) and files it in
// the site's "phone-enquiry" form, where the office picks it up alongside website enquiries.
// It accepts no more than the public consultation form does, and is limited the same way.

const WINDOW_MS = 10 * 60 * 1000;
const MAX_PER_WINDOW = 10;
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

const json = (status, body) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

const LIMITS = { name: 120, phone: 40, email: 160, address: 200, neighbourhood: 120, project: 600, timeline: 200, notes: 2000, transcript: 6000 };

export default async (req, context) => {
  if (req.method !== 'POST') return json(405, { status: 'failed', error: 'method_not_allowed' });

  const ip = context?.ip || req.headers.get('x-nf-client-connection-ip') || 'unknown';
  if (limited(ip)) return json(429, { status: 'failed', error: 'too_many_requests' });

  let data;
  try { data = await req.json(); } catch { return json(400, { status: 'failed', error: 'send_json' }); }
  if (!data || typeof data !== 'object') return json(400, { status: 'failed', error: 'send_json' });

  const fields = {};
  for (const [k, max] of Object.entries(LIMITS)) fields[k] = String(data[k] ?? '').trim().slice(0, max);
  // The phone system can pass the number the call came from; use it when the caller gave none.
  const callerNumber = String(data.caller_number ?? '').trim().slice(0, 40);
  if (!fields.phone && callerNumber) fields.phone = callerNumber;
  else if (callerNumber && callerNumber.replace(/\D/g, '').slice(-10) !== fields.phone.replace(/\D/g, '').slice(-10))
    fields.notes = `${fields.notes}${fields.notes ? ' ' : ''}(Called from ${callerNumber}.)`.slice(0, LIMITS.notes);

  if (!fields.name) return json(400, { status: 'failed', error: 'name_required', advice: 'Ask for the caller\'s name, then try again.' });
  if (!fields.phone && !fields.email) return json(400, { status: 'failed', error: 'contact_required', advice: 'Ask for a phone number or an email address, then try again.' });

  try {
    const res = await fetch(new URL('/', req.url), {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ 'form-name': 'phone-enquiry', ...fields }),
    });
    if (!res.ok) throw new Error(String(res.status));
    return json(200, { status: 'received' });
  } catch (err) {
    console.error('phone enquiry could not be filed', err);
    return json(502, { status: 'failed', advice: 'Tell the caller the team will call them back, and confirm their number.' });
  }
};

export const config = { path: '/api/phone-lead' };
