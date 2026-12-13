"""Builds /thank-you and /call-booked from the contact page's shell (head styles, header, footer).

Run from the repo root after any change to public/contact.html: python3 tools/build_confirm_pages.py
"""
import re
from pathlib import Path

PUB = Path("public")
src = (PUB / "contact.html").read_text()

head_end = src.index("<style>")
body_start = src.index("<main id=\"top\">")
body_end = src.index("</main>") + len("</main>")
style = src[head_end:src.index("</head>")]
before_main = src[src.index("</head>"):body_start]
after_main = src[body_end:]
# The contact page's own inline scripts are not needed here; keep the footer and the shared script.
after_main = re.sub(r"<script>\n\(function\(\)\{\n  var mb=.*?</script>\n", "", after_main, flags=re.S)
before_main = before_main.replace(' aria-current="page" style="color:var(--ink);font-weight:600"', "").replace('href="#audit"', 'href="/contact#audit"')

FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700;800&family=Figtree:wght@400;500;600;700&display=swap">
"""

PAGE_CSS = """
/* --- confirmation pages --- */
.ty-hero{padding-block:clamp(44px,7vw,80px) clamp(24px,4vw,40px);background:radial-gradient(40rem 26rem at 90% 10%,color-mix(in srgb,var(--green) 16%,transparent),transparent 70%),radial-gradient(28rem 20rem at 0% 0%,color-mix(in srgb,var(--yellow) 18%,transparent),transparent 70%)}
.ty-hero .wrap{display:grid;grid-template-columns:1.25fr .75fr;gap:clamp(24px,4vw,48px);align-items:center}
@media (max-width:860px){.ty-hero .wrap{grid-template-columns:1fr}}
.ty-copy{display:flex;flex-direction:column;gap:16px;min-width:0}
.ty-check{width:56px;height:56px;border-radius:16px;display:grid;place-items:center;background:var(--green);color:#fff;box-shadow:0 12px 24px -14px var(--green)}
.ty-hero h1{font-size:clamp(2rem,4.4vw,3rem)}
.ty-hero h1 em{font-style:normal;background:linear-gradient(transparent 62%,var(--mark) 62%)}
.ty-hero .lede{font-size:1.1rem;max-width:56ch}
.ty-promise{display:inline-flex;align-items:center;gap:0;white-space:pre;align-self:flex-start;background:#ffffff;border:1px solid var(--line);border-radius:999px;padding:10px 16px;font-weight:600}
.ty-promise b{color:var(--green)}
.me{display:flex;flex-direction:column;align-items:flex-start;gap:12px;background:#ffffff;border:1px solid var(--line);border-radius:20px;padding:24px;min-width:0}
.me .photo{width:88px;height:88px;border-radius:50%;overflow:hidden;flex:none;background:#111114;display:grid;place-items:center}
.me .photo img{width:100%;height:100%;object-fit:cover}
.me .photo svg{width:58%;height:58%}
.me strong{font-family:var(--display);font-size:1.25rem}
.me .role{color:var(--muted);font-size:.95rem;margin-top:-6px}
.me p{color:var(--muted);font-size:.95rem}
.ty-book{padding-block:8px clamp(56px,8vw,96px)}
.ty-book .sec-head{margin-bottom:20px}
.ty-book .cal-embed{border:1px solid var(--line);max-width:1000px}
.prep{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
@media (max-width:640px){.prep{grid-template-columns:1fr}}
.prep li{display:flex;gap:12px;align-items:flex-start;background:#ffffff;border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.prep li::before{content:"✓";flex:none;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--green) 16%,#ffffff);color:var(--green);font-weight:800;font-size:.85rem}
.ty-more{padding-block:8px clamp(56px,8vw,96px)}
.ty-more .sec-head{margin-bottom:18px}
.next.three ol{grid-template-columns:repeat(3,minmax(0,1fr))}
@media (max-width:640px){.next.three ol{grid-template-columns:1fr}}
.ty-links{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}
"""

MARK = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M13.5 36.5 24 11.5l10.5 25" fill="none" stroke="#fff" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M15.5 30.5l5.2-4.4 4 3 8.3-8.6" fill="none" stroke="#ffd23f" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M28.4 20.3h4.9v4.9" fill="none" stroke="#ffd23f" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
# Swap MARK for <img src="/assets/amir.jpg" alt="Amir"> once a photo is added.
PHOTO = MARK
CHECK = '<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'
CAL = "https://calendly.com/amir-mirsaeed/free-consultation"


def me_card(line):
    return f"""      <aside class="me" aria-label="About Amir">
        <span class="photo">{PHOTO}</span>
        <strong>Amir</strong>
        <span class="role">SEO &amp; AI Search Consultant</span>
        <p>{line}</p>
      </aside>"""


def page(path, title, main):
    head = f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, follow">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<title>{title} | Amir</title>
{FONTS}"""
    css = style.replace("</style>\n", PAGE_CSS + "</style>\n") if style.endswith("</style>\n") else style + PAGE_CSS
    html = head + css.rstrip() + "\n" + before_main + main + after_main
    (PUB / path).write_text(html)


thank_you = f"""<main id="top">
  <section class="ty-hero">
    <div class="wrap">
      <div class="ty-copy">
        <span class="ty-check">{CHECK}</span>
        <h1>Thanks, your audit request <em>is in</em>.</h1>
        <p class="lede">I'll review your site personally and email you the biggest opportunities I see. Keep an eye on your inbox, and check your spam folder just in case.</p>
        <span class="ty-promise">Reply within <b>24 hours</b></span>
      </div>
{me_card("I read and answer every request myself, from the first look at your site to the final recommendations.")}
    </div>
  </section>

  <section class="next three">
    <div class="wrap">
      <span class="eyebrow" style="--sec:var(--orange)">What happens next</span>
      <h2>Three simple steps</h2>
      <ol>
          <li><span class="ico"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6"/><path d="m20 20-5-5"/></svg></span><h3>I review your site</h3><p>Rankings, technical health, local search and AI visibility.</p></li>
          <li><span class="ico"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg></span><h3>You get my findings</h3><p>A clear email with your biggest opportunities, within 24 hours.</p></li>
          <li><span class="ico"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3"/></svg></span><h3>We talk it through</h3><p>A free 30-minute call, if you'd like. No contracts, no pressure.</p></li>
      </ol>
    </div>
  </section>

  <section class="ty-book">
    <div class="wrap">
      <div class="sec-head">
        <span class="eyebrow" style="--sec:var(--green)">Optional</span>
        <h2>Want to skip the wait? Book a call.</h2>
        <p style="color:var(--muted);margin-top:8px">Pick a time and we'll go through your site together.</p>
      </div>
      <div class="cal-embed" aria-label="Book a free 30-minute call"><div class="cal-wait">Loading the calendar…<a href="{CAL}" target="_blank" rel="noopener">Open the booking page</a></div></div>
    </div>
  </section>
</main>"""

call_booked = f"""<main id="top">
  <section class="ty-hero">
    <div class="wrap">
      <div class="ty-copy">
        <span class="ty-check">{CHECK}</span>
        <h1>You're booked. <em>Talk soon.</em></h1>
        <p class="lede">Your call is confirmed. A calendar invite with the meeting details is on its way to your email.</p>
        <span class="ty-promise">Free <b>30-minute</b> call</span>
      </div>
{me_card("I'll take a look at your site before we talk, so we can spend the call on what matters most.")}
    </div>
  </section>

  <section class="ty-more">
    <div class="wrap">
      <div class="sec-head">
        <span class="eyebrow" style="--sec:var(--blue)">Before the call</span>
        <h2>To get the most out of it, have these handy</h2>
      </div>
      <ul class="prep">
        <li>Your website address</li>
        <li>The searches you want to show up for</li>
        <li>Any recent changes in traffic or leads</li>
        <li>Google Search Console access, if you have it (optional)</li>
      </ul>
      <div class="ty-links">
        <a class="btn" href="/blog/how-ai-recommends-local-businesses">Read my latest AI search study</a>
        <a class="btn ghost" href="/">Back to the homepage</a>
      </div>
    </div>
  </section>
</main>"""

page("thank-you.html", "Thank you", thank_you)
page("call-booked.html", "Call booked", call_booked)
print("built")
