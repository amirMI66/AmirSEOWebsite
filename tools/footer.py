"""Site-wide footer: business details (NAP), services, company links. Matches the Google Business Profile.

Run from the repo root: python3 tools/footer.py
then rebuild generated pages: python3 tools/build_confirm_pages.py && python3 tools/build_service_pages.py
"""
import re
from pathlib import Path

PUB = Path("public")
NAME = "Amir Mirsaeid"
STREET = "55 Smooth Rose Crt"
CITY = "North York"
REGION = "ON"
POSTAL = "M2J 0G7"
PHONE_DISPLAY = "(236) 512-4590"
PHONE_TEL = "+12365124590"
EMAIL = "contact@amirmirsaeid.ca"
LINKEDIN = "https://www.linkedin.com/in/amir-mirsaeid-1b048aa2/"
CAL = "https://calendly.com/amir-mirsaeed/free-consultation"
MAPS = "https://www.google.com/maps/search/?api=1&query=55+Smooth+Rose+Crt+North+York+ON+M2J+0G7"
LOGO = ('<svg viewBox="0 0 48 48" width="34" height="34" aria-hidden="true"><rect width="48" height="48" rx="12" fill="#ffffff"/>'
        '<path d="M13.5 36.5 24 11.5l10.5 25" fill="none" stroke="#111114" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M15.5 30.5l5.2-4.4 4 3 8.3-8.6" fill="none" stroke="#e0a800" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M28.4 20.3h4.9v4.9" fill="none" stroke="#e0a800" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

FOOTER = f"""<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <nav class="foot-col" aria-label="Services">
        <h2>Services</h2>
        <a href="/ai-search-consultant/">AI Search &amp; GEO Consulting</a>
        <a href="/#services">Local SEO</a>
        <a href="/#services">Technical SEO</a>
        <a href="/#services">Ecommerce &amp; Marketplace SEO</a>
      </nav>
      <nav class="foot-col" aria-label="Company">
        <h2>Company</h2>
        <a href="/#about">About</a>
        <a href="/blog/">Blog &amp; research</a>
        <a href="/contact">Contact</a>
        <a href="/privacy">Privacy policy</a>
      </nav>
      <div class="foot-col foot-nap">
        <h2>Contact</h2>
        <address>
          <strong>{NAME}</strong><br>
          <a href="{MAPS}" target="_blank" rel="noopener">{STREET}<br>{CITY}, {REGION} {POSTAL}</a><br>
          <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><br>
          <a href="mailto:{EMAIL}">{EMAIL}</a><br>
          <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>
        </address>
        <p class="foot-area">Serving Toronto and the GTA, and businesses across Canada remotely.</p>
      </div>
    </div>
    <div class="foot-bar">
      <span>© 2026 {NAME}. All rights reserved.</span>
      <span>SEO &amp; AI Search Consultant · North York, Toronto, Ontario</span>
    </div>
  </div>
</footer>"""

CSS = """
/* --- site footer --- */
footer.site-foot{background:#0f1012;color:#c9cac4;padding-block:clamp(44px,6vw,64px) 28px;font-size:.95rem;margin-top:0}
footer.site-foot .wrap{display:block}
.foot-grid{display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:32px 28px}
@media (max-width:760px){.foot-grid{grid-template-columns:1fr 1fr}}
@media (max-width:760px){.foot-nap{grid-column:1/-1}}
@media (max-width:520px){.foot-grid{grid-template-columns:1fr}}
.foot-brand{display:flex;flex-direction:column;align-items:flex-start;gap:14px}
.foot-logo{display:inline-flex;align-items:center;gap:10px;color:#ffffff;text-decoration:none;font:800 1.15rem/1 var(--display)}
.foot-brand p{line-height:1.6;max-width:32ch;margin:0}
.foot-cta{display:inline-block;background:#ffffff;color:#0f1012;font-weight:700;text-decoration:none;padding:11px 18px;border-radius:999px}
.foot-cta:hover{background:#ffd23f}
.foot-social{display:inline-flex;align-items:center;gap:8px;color:#ffffff;text-decoration:none;font-weight:600}
.foot-col{display:flex;flex-direction:column;gap:10px}
.foot-col h2{font:700 .78rem/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:#8d8e88;margin:0 0 4px}
.site-foot a{color:#e6e6e2;text-decoration:none}
.site-foot a:hover{color:#ffffff;text-decoration:underline}
.foot-nap address{font-style:normal;line-height:1.75}
.foot-nap strong{color:#ffffff}
.foot-area{font-size:.88rem;color:#8d8e88;line-height:1.5;margin:4px 0 0}
.foot-bar{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px 20px;margin-top:40px;padding-top:20px;border-top:1px solid #26272a;font-size:.85rem;color:#8d8e88}
.foot-cta,.foot-social{text-decoration:none!important}
.site-foot nav.foot-col{align-items:flex-start;justify-content:flex-start;text-align:left;flex-wrap:nowrap}
.site-foot .foot-cta,.site-foot .foot-cta:hover{color:#0f1012}
"""

OLD = re.compile(r"<footer>\n  <div class=\"wrap\">\n.*?</footer>", re.S)
for p in [PUB / "index.html", PUB / "contact.html", PUB / "blog" / "index.html",
          PUB / "blog" / "how-ai-recommends-local-businesses.html"]:
    s = p.read_text()
    if 'class="site-foot"' in s:
        s = re.sub(r'<footer class="site-foot">.*?</footer>', FOOTER, s, flags=re.S)
    else:
        s, n = OLD.subn(FOOTER, s)
        assert n == 1, p
    if "/* --- site footer --- */" in s:
        s = re.sub(r"\n/\* --- site footer --- \*/.*?(?=</style>)", CSS, s, count=1, flags=re.S)
    else:
        i = s.index("</style>\n</head>") if "</style>\n</head>" in s else s.rindex("</style>")
        s = s[:i] + CSS + s[i:]
    p.write_text(s)
    print("footer", p)
