"""Builds service pages from the homepage shell (head styles, header, footer, booking section).

Run from the repo root after changing public/index.html: python3 tools/build_service_pages.py
Pages: /ai-search-consultant/
"""
import html
import json
import re
from pathlib import Path

PUB = Path("public")
SITE = "https://amirmirsaeid.ca"
CAL = "https://calendly.com/amir-mirsaeed/free-consultation"
CAL_A = f'href="{CAL}" target="_blank" rel="noopener"'
STUDY = "/blog/how-ai-recommends-local-businesses"

home = (PUB / "index.html").read_text()

# ---------- shell pieces taken from the homepage ----------
head_all = home[: home.index("</head>")]
style = head_all[head_all.index("<style>"): head_all.rindex("</style>") + len("</style>")]
gtm_head = re.search(r"<!-- Google Tag Manager -->.*?<!-- End Google Tag Manager -->\n", home, re.S).group(0)
body_to_main = home[home.index("<body"): home.index('<main id="top">')]
body_to_main = (body_to_main.replace('href="#services"', 'href="/#services"')
                .replace('<body class="has-sticky">', '<body class="has-sticky">'))
after_main = home[home.index("</main>") + len("</main>"):]
contact_section = home[home.index('  <section id="contact" data-hide-sticky>'): home.index("</main>")]

FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700;800&family=Figtree:wght@400;500;600;700&display=swap">
"""

PAGE_CSS = """
/* --- service page: AI search consulting --- */
.sp-hero{background:#0f1012;color:#f2f2ef;position:relative;overflow:hidden;padding-block:clamp(40px,6vw,76px) clamp(48px,7vw,88px)}
.sp-hero::before{content:"";position:absolute;inset:-30% -10% auto auto;width:46rem;height:46rem;background:radial-gradient(closest-side,color-mix(in srgb,var(--green) 30%,transparent),transparent 70%);pointer-events:none}
.sp-hero .wrap{position:relative;display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(28px,4vw,56px);align-items:center}
@media (max-width:900px){.sp-hero .wrap{grid-template-columns:1fr}}
.crumbs{font-size:.88rem;color:#a9aaa4;margin-bottom:18px}
.crumbs a{color:#d9dad5;text-decoration:none}
.crumbs a:hover{text-decoration:underline}
.sp-hero h1{font:800 clamp(1rem,1.5vw,1.15rem)/1.3 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:#4fd39a;text-wrap:wrap}
.sp-hero .sp-title{font-family:var(--display);font-weight:800;font-size:clamp(2.2rem,4.4vw,3.4rem);line-height:1.08;letter-spacing:-.02em;margin:14px 0 18px;color:#ffffff}
.sp-hero .sp-title em{font-style:normal;color:#4fd39a}
.sp-hero p{color:#c9cac4;font-size:1.06rem;line-height:1.7;max-width:58ch}
.sp-hero p+p{margin-top:12px}
.sp-hero .cta-row{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.sp-hero .btn{background:#4fd39a;color:#0f1012}
.sp-hero .btn:hover{background:#6fe0ae;color:#0f1012}
.sp-hero .btn.ghost{background:transparent;color:#ffffff;border:1.5px solid #4a4b47}
.sp-hero .btn.ghost:hover{border-color:#ffffff}
.sp-hero .trust{color:#a9aaa4}
.platforms{background:#17181b;border:1px solid #2a2b2e;border-radius:20px;padding:24px;display:flex;flex-direction:column;gap:14px}
.platforms .plabel{font:700 .78rem/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:#8d8e88}
.platforms ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.platforms li{display:flex;align-items:center;justify-content:space-between;gap:12px;background:#1f2023;border:1px solid #2c2d30;border-radius:12px;padding:13px 16px;font-weight:600;color:#f2f2ef}
.platforms li span{font:500 .78rem/1 var(--mono);color:#4fd39a;background:color-mix(in srgb,#4fd39a 14%,transparent);padding:6px 9px;border-radius:999px;white-space:nowrap}
.platforms .pnote{font-size:.85rem;color:#8d8e88;margin:0}
.sp{padding-block:clamp(56px,8vw,96px)}
.sp .sec-head{margin-bottom:32px}
.sp .sec-head p{color:var(--muted);font-size:1.05rem;line-height:1.7;max-width:62ch}
.sp-check{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(24px,4vw,48px);align-items:start}
@media (max-width:900px){.sp-check{grid-template-columns:1fr}}
.qlist{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.qlist li{display:flex;gap:12px;align-items:flex-start;background:#ffffff;border:1px solid var(--line);border-radius:14px;padding:15px 18px;font-size:1.02rem}
.qlist li::before{content:"?";flex:none;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--green) 15%,#ffffff);color:var(--green);font-weight:800;font-size:.9rem}
.statcard{background:#0f1012;color:#f2f2ef;border-radius:20px;padding:28px;display:flex;flex-direction:column;gap:12px}
.statcard b{font:800 clamp(2.8rem,6vw,4rem)/1 var(--display);color:#4fd39a}
.statcard p{color:#c9cac4;line-height:1.6}
.statcard a{color:#ffffff;font-weight:600}
.svc6{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
@media (max-width:760px){.svc6{grid-template-columns:1fr}}
.svc6 article{background:#ffffff;border:1px solid var(--line);border-top:4px solid var(--green);border-radius:18px;padding:26px;display:flex;flex-direction:column;gap:10px}
.svc6 .num{font:700 .8rem/1 var(--mono);color:var(--green);letter-spacing:.08em}
.svc6 h3{font-size:1.2rem}
.svc6 p{color:var(--muted);line-height:1.65}
.aisteps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;counter-reset:s}
@media (max-width:980px){.aisteps{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:560px){.aisteps{grid-template-columns:1fr}}
.aisteps li{background:#ffffff;border:1px solid var(--line);border-radius:16px;padding:20px;display:flex;flex-direction:column;gap:8px}
.aisteps .sn{font:800 1.6rem/1 var(--display);color:var(--green)}
.aisteps h3{font-size:1.08rem}
.aisteps p{color:var(--muted);font-size:.95rem;line-height:1.6}
.research{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,4vw,48px);align-items:center}
@media (max-width:900px){.research{grid-template-columns:1fr}}
.research p{color:var(--muted);font-size:1.05rem;line-height:1.7}
.research p+p{margin-top:12px}
.research .rlink{display:inline-block;margin-top:18px;font-weight:700;color:var(--ink)}
.rstats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
@media (max-width:560px){.rstats{grid-template-columns:1fr}}
.rstats div{background:#ffffff;border:1px solid var(--line);border-radius:16px;padding:20px;display:flex;flex-direction:column;gap:8px}
.rstats b{font:800 2rem/1 var(--display);color:var(--green)}
.rstats span{color:var(--muted);font-size:.92rem;line-height:1.45}
.who{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.who li{background:#ffffff;border:1px solid var(--line);border-radius:999px;padding:12px 18px;font-weight:600}
.sp-faq .faq{max-width:52rem}
.sp-faq .faq summary .faq-q{font:inherit;letter-spacing:normal;margin:0;text-wrap:wrap}
"""

ICON_ARROW = "&rarr;"


def esc(t):
    return html.escape(t, quote=False)


# ---------------- AI search consulting page ----------------
SLUG = "ai-search-consultant"
URL = f"{SITE}/{SLUG}/"
TITLE = "AI SEO & GEO Consultant in Toronto | Amir Mirsaeid"
DESC = ("AI SEO and GEO consulting in Toronto. Get your business found and recommended in ChatGPT, "
        "Google AI Overviews, Gemini and Perplexity. Book a free call.")

services = [
    ("AI Visibility Audit",
     "Understand how your business currently appears across major AI search platforms. I evaluate brand mentions, "
     "citations, relevant prompts, competitor visibility and potential optimization opportunities."),
    ("Generative Engine Optimization (GEO)",
     "Develop a strategy to improve your brand’s discoverability and potential inclusion in AI-generated answers "
     "through useful content, clear information architecture and credible supporting sources."),
    ("Answer Engine Optimization (AEO)",
     "Optimize your website to provide clear, accurate and accessible answers to the questions your potential "
     "customers are asking."),
    ("Technical SEO for AI Search",
     "Identify technical barriers that may prevent search engines and relevant AI crawlers from discovering and "
     "understanding your website. This includes crawlability, indexability, internal linking, structured data and "
     "content accessibility."),
    ("Brand and Entity Optimization",
     "Strengthen the consistency and clarity of your business information across your website and relevant "
     "third-party sources to help search systems understand who you are, what you offer and whom you serve."),
    ("AI Search Performance Tracking",
     "Establish a measurement framework for monitoring AI-generated brand mentions, citations, referral traffic, "
     "competitor visibility and changes in search performance."),
]

steps = [
    ("Discover", "Understand your business, customers, competitors and existing organic search performance."),
    ("Audit", "Evaluate your current visibility across relevant AI search platforms using a documented set of representative prompts."),
    ("Strategize", "Build a prioritized roadmap covering technical SEO, content, brand authority and AI visibility opportunities."),
    ("Optimize", "Implement or recommend improvements based on the audit findings and your business objectives."),
    ("Measure", "Track changes in organic search performance, AI visibility and referral traffic over time."),
]

faqs = [
    ("What is AI SEO?",
     "AI SEO is the practice of making your business easier for AI-powered search platforms such as ChatGPT, "
     "Google AI Overviews, Gemini and Perplexity to find, understand and recommend. It builds on traditional SEO "
     "and includes Generative Engine Optimization (GEO) and Answer Engine Optimization (AEO)."),
    ("What is Generative Engine Optimization (GEO)?",
     "GEO is the practice of improving a brand’s visibility and potential inclusion in responses generated by "
     "AI-powered search systems."),
    ("What is the difference between SEO, GEO and AEO?",
     "SEO focuses on organic search visibility. GEO focuses on visibility within generative AI responses, while AEO "
     "focuses on making content useful and accessible for systems that provide direct answers. These approaches "
     "overlap and can complement each other."),
    ("Can you guarantee my business will appear in ChatGPT?",
     "No. AI-generated recommendations depend on numerous factors outside any consultant’s control. My approach "
     "focuses on measurable improvements to content quality, accessibility, authority and discoverability."),
    ("How long does AI search optimization take?",
     "An initial audit can identify opportunities relatively quickly, but meaningful improvements may take weeks or "
     "months. Results vary depending on your website, competition and the platforms being evaluated."),
    ("Do I still need traditional SEO?",
     "Yes. Technical SEO, high-quality content, relevant backlinks and a strong website remain important foundations "
     "for organic visibility and can support AI search discoverability."),
    ("Do you work with businesses outside Toronto?",
     "I am based in Toronto and offer remote AI search consulting to businesses outside the city."),
]

svc_html = "\n".join(
    f"""        <article><span class="num">{i:02d}</span><h3>{esc(n)}</h3><p>{esc(d)}</p></article>"""
    for i, (n, d) in enumerate(services, 1))
steps_html = "\n".join(
    f"""        <li><span class="sn">{i:02d}</span><h3>{esc(n)}</h3><p>{esc(d)}</p></li>"""
    for i, (n, d) in enumerate(steps, 1))
faq_html = "\n".join(
    f"""        <details{' open' if i == 0 else ''}><summary><h3 class="faq-q">{esc(q)}</h3></summary><p>{esc(a)}</p></details>"""
    for i, (q, a) in enumerate(faqs))

contact = (contact_section
           .replace("<h2>Let's see where your site stands.</h2>", "<h2>Ready to improve your AI search visibility?</h2>")
           .replace("Book a free 30-minute call, or tell me about your business and I'll review your site and reply within 24 hours with the biggest opportunities I see.",
                    "Discover how your business currently appears across AI-powered search platforms and identify opportunities to strengthen your visibility. Book a free 30-minute consultation, or request an AI visibility audit and I'll reply within 24 hours.")
           .replace("<h3>Or request a free audit</h3>", "<h3>Or request an AI visibility audit</h3>")
           .replace("<option>AI &amp; LLM Visibility</option>", "<option selected>AI &amp; LLM Visibility</option>"))
assert "Ready to improve your AI search visibility?" in contact and "<option selected>" in contact

main = f"""<main id="top">
  <section class="sp-hero">
    <div class="wrap">
      <div>
        <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span aria-current="page">AI Search Consulting</span></nav>
        <h1>AI Search &amp; GEO Consultant in Toronto</h1>
        <p class="sp-title">Be the business <em>AI recommends.</em></p>
        <p>Search is evolving. Customers are no longer relying exclusively on traditional Google results to discover businesses, compare services and make purchasing decisions. They are also asking AI-powered platforms for recommendations.</p>
        <p>I help businesses improve their visibility across ChatGPT, Google AI Overviews, Gemini and Perplexity through technical SEO, Generative Engine Optimization (GEO), Answer Engine Optimization (AEO) and data-driven content strategies.</p>
        <div class="cta-row" data-hide-sticky>
          <a class="btn" href="#contact">Get an AI Visibility Audit</a>
          <a class="btn ghost" {CAL_A}>Book a Free Consultation</a>
        </div>
        <ul class="trust"><li>No contracts required</li><li>Reply within 24 hours</li><li>Toronto-based, working remotely</li></ul>
      </div>
      <aside class="platforms" aria-label="AI search platforms covered">
        <span class="plabel">Where your customers ask</span>
        <ul>
          <li>ChatGPT <span>AI answers</span></li>
          <li>Google AI Overviews <span>AI in search</span></li>
          <li>Gemini <span>AI assistant</span></li>
          <li>Perplexity <span>AI search</span></li>
          <li>Google Search &amp; Maps <span>Classic SEO</span></li>
        </ul>
        <p class="pnote">One strategy for traditional search and AI-generated recommendations.</p>
      </aside>
    </div>
  </section>

  <section class="sp">
    <div class="wrap sp-check">
      <div>
        <div class="sec-head">
          <h2>Is your business visible in AI search?</h2>
          <p>Ranking on Google does not necessarily mean your business will be recommended by AI platforms. Understanding how AI systems discover, interpret and reference your brand requires a broader approach to search optimization.</p>
          <p>My AI search consulting services help you answer important questions:</p>
        </div>
        <ul class="qlist">
          <li>Is your business appearing in relevant AI-generated recommendations?</li>
          <li>Which competitors are being mentioned instead?</li>
          <li>Which sources are AI platforms referencing?</li>
          <li>Can search engines and AI crawlers access your content?</li>
          <li>What opportunities exist to improve your brand visibility?</li>
        </ul>
      </div>
      <aside class="statcard">
        <b>15%</b>
        <p>of the businesses ChatGPT recommended were also in Google's local map pack, in my study of 30 local searches. Ranking on Google and being recommended by AI are two different things.</p>
        <a href="{STUDY}">Read the study {ICON_ARROW}</a>
      </aside>
    </div>
  </section>

  <section class="sp band tint-mint" id="ai-seo-services">
    <div class="wrap">
      <div class="sec-head">
        <h2>AI Search Optimization Services</h2>
        <p>AI SEO services that cover every part of how AI platforms find, understand and recommend your business, from technical access to measurement.</p>
      </div>
      <div class="svc6">
{svc_html}
      </div>
    </div>
  </section>

  <section class="sp">
    <div class="wrap">
      <div class="sec-head">
        <h2>My AI Search Optimization Process</h2>
        <p>A clear, documented process, so you know what is being tested, what changes and why.</p>
      </div>
      <ol class="aisteps">
{steps_html}
      </ol>
    </div>
  </section>

  <section class="sp band tint-mint">
    <div class="wrap research">
      <div>
        <h2>AI Search Optimization Backed by Research</h2>
        <p style="margin-top:14px">AI-generated recommendations can vary across platforms, prompts, locations and repeated searches. Rather than relying on assumptions, I use structured testing and documented observations to understand how businesses appear in AI-generated responses.</p>
        <p>Explore my research comparing <a href="{STUDY}">how Google and ChatGPT recommend local businesses</a> to understand the differences between traditional search and AI-powered discovery.</p>
        <a class="rlink" href="{STUDY}">ChatGPT vs Google: How Local Businesses Get Recommended {ICON_ARROW}</a>
      </div>
      <div class="rstats">
        <div><b>15%</b><span>of ChatGPT's picks were also in Google's map pack</span></div>
        <div><b>29%</b><span>of ChatGPT's picks repeated when the question was reworded</span></div>
        <div><b>100%</b><span>of searches showed a Google AI Overview</span></div>
      </div>
    </div>
  </section>

  <section class="sp">
    <div class="wrap">
      <div class="sec-head">
        <h2>Who Can Benefit From AI Search Consulting?</h2>
        <p>Businesses whose customers compare options before they call, book or buy.</p>
      </div>
      <ul class="who">
        <li>Local businesses</li>
        <li>Automotive dealerships and automotive businesses</li>
        <li>E-commerce brands</li>
        <li>Professional service businesses</li>
        <li>B2B companies building online authority</li>
      </ul>
      <p style="margin-top:22px;color:var(--muted)">Looking for traditional search help too? See my services as an <a href="/" style="color:var(--ink);font-weight:600">SEO consultant in Toronto</a>.</p>
    </div>
  </section>

  <section class="sp band tint-warm sp-faq" id="faq">
    <div class="wrap">
      <div class="sec-head">
        <h2>AI Search Consulting FAQs</h2>
      </div>
      <div class="faq">
{faq_html}
      </div>
    </div>
  </section>

{contact}</main>"""

ld = [
    {
        "@context": "https://schema.org",
        "@type": "Service",
        "@id": f"{URL}#service",
        "name": "AI Search & GEO Consulting",
        "serviceType": "AI search optimization, Generative Engine Optimization (GEO) and Answer Engine Optimization (AEO)",
        "description": DESC,
        "url": URL,
        "provider": {"@id": f"{SITE}/#business"},
        "areaServed": [{"@type": "City", "name": "Toronto"}, {"@type": "Country", "name": "Canada"}],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "AI Search Optimization Services",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": d}}
                                for n, d in services],
        },
    },
    {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "AI Search Consulting", "item": URL},
        ],
    },
    {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs],
    },
]

head = f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
{gtm_head}<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<title>{TITLE.replace('&', '&amp;')}</title>
<meta name="description" content="{html.escape(DESC)}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_CA">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{html.escape(TITLE)}">
<meta property="og:description" content="{html.escape(DESC)}">
<meta property="og:image" content="{SITE}/blog/images/chatgpt-vs-google-local-businesses.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
{FONTS}"""

css = style.replace("</style>", PAGE_CSS + "</style>")
out = head + css + "\n</head>\n" + body_to_main + main + after_main
d = PUB / SLUG
d.mkdir(exist_ok=True)
(d / "index.html").write_text(out)
print("built", d / "index.html", len(out))
