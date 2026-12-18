"""Header navigation with a Services dropdown, applied to the hand-edited pages.

Run from the repo root: python3 tools/nav.py
then rebuild generated pages: python3 tools/build_confirm_pages.py && python3 tools/build_service_pages.py
"""
import re
from pathlib import Path

PUB = Path("public")
CHEV = ('<svg class="dd-chev" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" '
        'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')


def dropdown(home_prefix):
    s = home_prefix  # "" on the homepage, "/" elsewhere
    return f"""<div class="dd">
          <button class="dd-btn" type="button" aria-expanded="false" aria-controls="dd-services">Services {CHEV}</button>
          <div class="dd-menu" id="dd-services">
            <a href="/ai-search-consultant/">AI Search &amp; GEO Consulting<span>ChatGPT, AI Overviews, GEO and AEO</span></a>
            <a href="{s}#services">Local SEO<span>Google Maps and local search</span></a>
            <a href="{s}#services">Technical SEO<span>Crawling, speed and site structure</span></a>
            <a href="{s}#services">Ecommerce &amp; Marketplace SEO<span>Product and category pages</span></a>
            <a class="dd-all" href="{s}#services">All services &rarr;</a>
          </div>
        </div>"""


CSS = """
/* --- header: services dropdown --- */
.dd{position:relative}
.dd-btn{display:inline-flex;align-items:center;gap:5px;background:none;border:0;padding:0;font:inherit;color:var(--muted);cursor:pointer}
.dd-btn:hover,.dd.open .dd-btn{color:var(--ink)}
.dd-chev{transition:transform .2s ease}
.dd.open .dd-chev{transform:rotate(180deg)}
.dd-menu{display:none;position:absolute;top:calc(100% + 14px);left:50%;transform:translateX(-50%);min-width:300px;background:#ffffff;border:1px solid var(--line);border-radius:16px;box-shadow:0 22px 40px -20px rgba(0,0,0,.3);padding:8px;z-index:30}
.dd-menu::before{content:"";position:absolute;left:0;right:0;top:-16px;height:16px}
.dd.open .dd-menu{display:block}
@media (hover:hover) and (min-width:721px){.dd:hover .dd-menu{display:block}.dd:hover .dd-chev{transform:rotate(180deg)}.dd:hover .dd-btn{color:var(--ink)}}
.dd-menu a{display:flex;flex-direction:column;gap:2px;padding:10px 12px;border-radius:10px;color:var(--ink);font-weight:600;text-decoration:none}
.dd-menu a span{font-weight:400;font-size:.85rem;color:var(--muted)}
.dd-menu a:hover{background:color-mix(in srgb,var(--ink) 5%,#ffffff);color:var(--ink)}
.dd-menu .dd-all{flex-direction:row;font-weight:700;border-top:1px solid var(--line);border-radius:0 0 10px 10px;margin-top:4px;padding-top:12px}
@media (max-width:720px){
  .dd{border-bottom:1px solid var(--line)}
  .dd-btn{width:100%;justify-content:space-between;padding:15px 4px;color:var(--ink);font-size:1.05rem;font-weight:500}
  .dd-menu{position:static;transform:none;min-width:0;border:0;box-shadow:none;padding:0 0 10px 8px;background:transparent}
  .dd-menu::before{display:none}
  .links .dd-menu a{padding:10px 4px;border-bottom:0;font-size:1rem}
  .dd-menu .dd-all{border-top:0;margin-top:0}
}
"""

for p, prefix in [(PUB / "index.html", ""), (PUB / "contact.html", "/"), (PUB / "blog" / "index.html", "/"),
                  (PUB / "blog" / "how-ai-recommends-local-businesses.html", "/")]:
    s = p.read_text()
    i = s.index('<div class="links" id="nav-links">')
    j = s.index("</div>", i) if '<div class="dd">' not in s[i:i + 400] else s.index("</div>\n        </div>", i) + len("</div>\n        </div>")
    block = s[i:j]
    if '<div class="dd">' in block:
        block = re.sub(r'<div class="dd">.*?</div>\n        </div>', dropdown(prefix), block, flags=re.S)
    else:
        block, n = re.subn(r'<a href="/?#services">Services</a>', dropdown(prefix), block)
        assert n == 1, p
    s = s[:i] + block + s[j:]
    if "/* --- header: services dropdown --- */" not in s:
        k = s.index("/* --- conversion: booking, trust, sticky bar --- */")
        s = s[:k] + CSS.lstrip("\n") + "\n" + s[k:]
    p.write_text(s)
    print("nav", p)
