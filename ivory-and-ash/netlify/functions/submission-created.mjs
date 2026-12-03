// Runs when Netlify accepts a form submission (the written form, the voice concierge or a
// phone enquiry) and wakes the office's lead pickup straight away, so a new enquiry is filed
// within minutes instead of waiting for the next hourly check. The hourly check still runs,
// so nothing is lost if this is switched off or fails.
// Netlify calls a function with this file name by itself; it has no public address.
// To switch it on, add two environment variables in Netlify (Site configuration, Environment
// variables), both from the routine's API trigger panel on claude.ai:
//   OFFICE_FIRE_URL    the routine's Fire URL
//   OFFICE_FIRE_TOKEN  the token generated there (shown once; keep it only in Netlify)
// Without both it does nothing. No enquiry details are sent, only which form was used.

const FORMS = new Set(['consultation', 'concierge-enquiry', 'phone-enquiry']);
const TEST = /\btest\b|please ignore/i;

export const handler = async (event) => {
  const url = (process.env.OFFICE_FIRE_URL || '').trim();
  const token = (process.env.OFFICE_FIRE_TOKEN || '').trim();
  if (!url || !token) return { statusCode: 200, body: 'not configured' };

  let sub = {};
  try { sub = (JSON.parse(event.body || '{}').payload) || {}; } catch { /* treated as unknown below */ }
  const form = String(sub.form_name || (sub.data && sub.data['form-name']) || '');
  if (!FORMS.has(form)) return { statusCode: 200, body: 'not an enquiry form' };
  const d = sub.data || {};
  if (TEST.test(`${d.name || ''} ${d.message || ''} ${d.notes || ''}`)) return { statusCode: 200, body: 'test submission' };

  try {
    const res = await fetch(url, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
        'anthropic-version': '2023-06-01',
        'anthropic-beta': 'experimental-cc-routine-2026-04-01',
      },
      body: JSON.stringify({ text: `A new enquiry has just arrived on the website (form: ${form}). Run the lead pickup now.` }),
      signal: AbortSignal.timeout(8000),
    });
    if (!res.ok) console.error('office wake-up refused', res.status, (await res.text()).slice(0, 200));
    return { statusCode: 200, body: res.ok ? 'office woken' : 'office not woken' };
  } catch (err) {
    console.error('office wake-up failed', String((err && err.message) || err).slice(0, 120));
    return { statusCode: 200, body: 'office not woken' };
  }
};
