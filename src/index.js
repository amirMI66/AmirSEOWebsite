import { sendLeadAlert } from "./notify.js";

// Amir SEO website: serves the static site from /public and handles the contact form.
// POST /api/contact  ->  validates the lead and stores it in the D1 database (binding: DB).

const MAX = { name: 120, email: 200, company: 160, website: 200, service: 80, message: 4000, phone: 25 };
// Lead-source fields filled by the page from the ad/campaign URL (UTMs + Google click ID).
const SOURCE_FIELDS = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "landing_page"];
const PHONE_RE = /^[+()\d\s.\-]{7,25}$/;
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  });
}

function clean(value, max) {
  return String(value ?? "").trim().slice(0, max);
}

async function handleContact(request, env, ctx) {
  let data;
  try {
    data = await request.json();
  } catch {
    return json({ error: "Please submit the form again." }, 400);
  }

  // Honeypot: real visitors never fill this hidden field, bots usually do.
  if (clean(data.company_url, 200)) return json({ ok: true });

  const lead = {
    name: clean(data.name, MAX.name),
    email: clean(data.email, MAX.email),
    company: clean(data.company, MAX.company),
    website: clean(data.website, MAX.website),
    service: clean(data.service, MAX.service),
    message: clean(data.message, MAX.message),
    phone: clean(data.phone, MAX.phone),
    consent: data.consent === "yes" ? 1 : 0,
    page: clean(data.page, 200),
  };
  for (const k of SOURCE_FIELDS) lead[k] = clean(data[k], 300);

  if (!lead.name || !lead.message) return json({ error: "Please add your name and your goals." }, 400);
  if (!EMAIL_RE.test(lead.email)) return json({ error: "Please enter a valid email address." }, 400);
  if (lead.phone && !PHONE_RE.test(lead.phone)) return json({ error: "Please check your phone number, or leave it blank." }, 400);

  const base = [
    lead.name,
    lead.email,
    lead.company || null,
    lead.website || null,
    lead.service || null,
    lead.message,
    request.cf?.country ?? null,
    clean(request.headers.get("User-Agent"), 300) || null,
  ];
  try {
    await env.DB.prepare(
      `INSERT INTO leads (name, email, company, website, service, message, country, user_agent,
         phone, consent, consent_at, utm_source, utm_medium, utm_campaign, utm_term, utm_content, gclid, landing_page, form_page)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
    )
      .bind(
        ...base,
        lead.phone || null,
        lead.consent,
        lead.consent ? new Date().toISOString() : null,
        ...SOURCE_FIELDS.map((k) => lead[k] || null),
        lead.page || null
      )
      .run();
  } catch (err) {
    // Database not migrated yet (new columns missing): save the core lead so no inquiry is lost.
    // The email alert below still carries the phone, consent and lead-source details.
    console.error("full insert failed, saving core fields", err);
    await env.DB.prepare(
      `INSERT INTO leads (name, email, company, website, service, message, country, user_agent)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`
    )
      .bind(...base)
      .run();
  }

  // Email alert to Amir; the lead is already saved, so a failed email never breaks the form.
  ctx.waitUntil(
    sendLeadAlert(env, lead, request.cf?.country).catch((err) => console.error("lead email failed", err))
  );

  return json({ ok: true });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // Google Search Console verification file (served by the Worker so it isn't redirected).
    if (url.pathname === "/google9f222dfd10a66626.html") {
      return new Response("google-site-verification: google9f222dfd10a66626.html", {
        headers: { "Content-Type": "text/html; charset=utf-8" },
      });
    }

    if (url.pathname === "/api/contact") {
      if (request.method !== "POST") return json({ error: "Method not allowed" }, 405);
      try {
        return await handleContact(request, env, ctx);
      } catch (err) {
        console.error("contact form error", err);
        return json({ error: "Your request could not be sent. Please try again in a moment." }, 500);
      }
    }

    return env.ASSETS.fetch(request);
  },
};
