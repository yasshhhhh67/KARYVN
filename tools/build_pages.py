#!/usr/bin/env python3
"""Builds the KARYVN pages from one source, so the head, bar and footer stay the same everywhere.

Edit the text and details in this file, then run from the project folder:

    python3 tools/build_pages.py

It overwrites index.html, services/, products/, about/, contact/index.html and 404.html.
Change those pages here, not in the HTML files, or the next run will undo the change.
"""
import hashlib, json, pathlib, sys
from urllib.parse import quote

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
SITE = "https://karyvn.tech"

EMAIL = "contact@karyvn.tech"
HR = "hr@karyvn.tech"
PHONE = "+91 70962 00343"
TEL = "+917096200343"
STREET = "GF 44, Sunrise Commercial Complex"
CITY, REGION, COUNTRY = "Surat", "Gujarat", "India"
FOUNDED = "2025"
MAPS = "https://www.google.com/maps/search/?api=1&query=" + quote(f"{STREET}, {CITY}, {REGION}")



def version(rel):
    """Short content hash, added to asset links so caches (Cloudflare, browsers) fetch each new version."""
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()[:10]


CSS_V = version("assets/css/site.css")
JS_V = version("assets/js/site.js")

ARROW = '<svg class="cap__arrow" aria-hidden="true"><use href="#arrow"/></svg>'
ORG_ID = SITE + "/#org"

# ---------------------------------------------------------------- shared parts

def head(title, desc, path, graph):
    url = SITE + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    ld = "\n".join("  " + l for l in ld.splitlines())
    return f"""<!doctype html>
<html lang="en-IN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#FAF9F6">

  <meta property="og:type" content="website">
  <meta property="og:locale" content="en_IN">
  <meta property="og:site_name" content="KARYVN Technologies">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/img/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="kāryavān, KARYVN Technologies">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{SITE}/assets/img/og.png">

  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow:wght@300;400;500&family=IBM+Plex+Mono:wght@400;500&family=Tiro+Devanagari+Hindi&display=swap" rel="stylesheet">

  <link rel="stylesheet" href="/assets/css/site.css?v={CSS_V}">
  <script src="/assets/js/site.js?v={JS_V}" defer></script>
  <noscript><style>@media (max-width: 760px) {{ .bar__menu {{ display: none !important; }} .menu[hidden] {{ display: grid; }} }}</style></noscript>

  <script type="application/ld+json">
{ld}
  </script>
"""


ORG = {
    "@type": "ProfessionalService",
    "@id": ORG_ID,
    "name": "KARYVN Technologies",
    "alternateName": ["Kāryavān", "KARYVN"],
    "description": "A hybrid technology company in Surat, Gujarat: technology services for businesses, and SaaS products of our own.",
    "url": SITE + "/",
    "logo": SITE + "/assets/img/logo.png",
    "image": SITE + "/assets/img/og.png",
    "email": EMAIL,
    "telephone": TEL,
    "foundingDate": FOUNDED,
    "address": {
        "@type": "PostalAddress",
        "streetAddress": STREET,
        "addressLocality": CITY,
        "addressRegion": REGION,
        "addressCountry": "IN",
    },
    "contactPoint": [
        {"@type": "ContactPoint", "contactType": "sales", "email": EMAIL, "telephone": TEL},
        {"@type": "ContactPoint", "contactType": "careers", "email": HR},
    ],
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
           "name": "KARYVN Technologies", "alternateName": "Kāryavān", "publisher": {"@id": ORG_ID}}


def page_ld(kind, path, name):
    return [
        {"@type": kind, "@id": SITE + path + "#page", "url": SITE + path, "name": name,
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": ORG_ID}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": SITE + path}]},
    ]


NAV = [("/services/", "Services"), ("/products/", "Products"), ("/about/", "About")]


def bar(active):
    def cur(href):
        return ' aria-current="page"' if href == active else ""
    links = "\n        ".join(f'<a class="bar__link" href="{h}"{cur(h)}>{l}</a>' for h, l in NAV)
    menu = "\n      ".join(f'<a href="{h}"{cur(h)}>{l}</a>' for h, l in [("/", "Home")] + NAV + [("/contact/", "Contact")])
    return f"""</head>
<body>
  <!-- Thin drawn arrow used in captions and links -->
  <svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
    <symbol id="arrow" viewBox="0 0 28 10">
      <path d="M0 5h26M22 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1"/>
    </symbol>
  </svg>

  <a class="skip" href="#main">Skip to content</a>

  <header class="bar">
    <nav class="bar__inner" aria-label="Main">
      <a class="wordmark" href="/" aria-label="kāryavān, KARYVN Technologies home">kāryavān</a>
      <div class="bar__links">
        {links}
      </div>
      <a class="btn btn--primary btn--sm bar__cta" href="/contact/"{cur('/contact/')}>Start a project</a>
      <button class="bar__menu" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
    </nav>
    <nav id="menu" class="menu" aria-label="Menu" hidden>
      {menu}
      <a class="btn btn--primary" href="/contact/">Start a project</a>
    </nav>
  </header>
"""


FOOT = f"""
  <footer class="foot">
    <div class="foot__inner">
      <div class="foot__top">
        <div class="foot__brand">
          <p class="foot__mark">kāryavān</p>
          <p class="foot__name">KARYVN Technologies</p>
          <p class="foot__tag">Technology services and SaaS products, built in {CITY} since {FOUNDED}.</p>
        </div>
        <nav class="foot__col" aria-label="Footer">
          <p class="foot__h label">Company</p>
          <ul>
            <li><a href="/services/">Services</a></li>
            <li><a href="/products/">Products</a></li>
            <li><a href="/about/">About</a></li>
            <li><a href="/contact/">Contact</a></li>
          </ul>
        </nav>
        <div class="foot__col">
          <p class="foot__h label">Get in touch</p>
          <ul>
            <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
            <li><a href="tel:{TEL}">{PHONE}</a></li>
            <li>Careers: <a href="mailto:{HR}">{HR}</a></li>
          </ul>
        </div>
        <div class="foot__col">
          <p class="foot__h label">Office</p>
          <address>{STREET}<br>{CITY}, {REGION}, {COUNTRY}</address>
        </div>
      </div>
      <p class="foot__legal">&copy; <span data-year>2026</span> KARYVN Technologies</p>
    </div>
  </footer>
</body>
</html>
"""

CONTACT_PANEL = f"""
    <section class="panel panel--haldi panel--contact" aria-labelledby="cta-title">
      <span class="panel__bg" lang="hi" aria-hidden="true">लिखिए</span>
      <div class="panel__body">
        <h2 id="cta-title" class="panel__title">Tell us what you're building.</h2>
        <p class="panel__en">Write to us with a few lines about your project or idea.</p>
        <a class="panel__mail" href="mailto:{EMAIL}">{EMAIL}</a>
        <a class="panel__sub" href="tel:{TEL}">or call {PHONE}</a>
      </div>
      <a class="cap cap--left" href="/contact/">Contact page {ARROW}</a>
    </section>
"""

# ---------------------------------------------------------------- content

ICONS = {
    "web": '<rect x="2" y="4" width="15" height="11" rx="1.5"/><path d="M7 19h5M9.5 15v4"/><rect x="17.5" y="9" width="4.5" height="11" rx="1"/>',
    "software": '<path d="M8 6l-6 6 6 6M16 6l6 6-6 6M14 4l-4 16"/>',
    "design": '<path d="M12 3l7 8-7 10-7-10z"/><circle cx="12" cy="11" r="2"/>',
    "cloud": '<path d="M7 18h10a4 4 0 0 0 .6-7.96A6 6 0 0 0 6.2 9.6 4.2 4.2 0 0 0 7 18z"/>',
    "ai": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/><circle cx="12" cy="12" r="2.5"/>',
    "consulting": '<path d="M4 5h16v10H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
}


def icon(key):
    return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{ICONS[key]}</svg>'


SERVICES = [
    ("web", "Web and mobile apps",
     "Websites, web applications and mobile apps, designed and built around how your business actually works.",
     ["Business websites", "Web applications", "iOS and Android apps", "E-commerce"]),
    ("software", "Custom software and SaaS",
     "Internal tools, customer portals and multi-tenant SaaS platforms, from first version to scale.",
     ["Internal tools and dashboards", "Customer portals", "Multi-tenant SaaS", "APIs and integrations"]),
    ("design", "Product design",
     "Research, UX and interface design that make software easy to learn and pleasant to use.",
     ["User research", "UX flows and wireframes", "UI design and design systems", "Clickable prototypes"]),
    ("cloud", "Cloud and DevOps",
     "Hosting, deployment pipelines, monitoring and infrastructure that stay up and stay affordable.",
     ["Cloud setup and migration", "CI/CD pipelines", "Monitoring and alerts", "Cost reviews"]),
    ("ai", "AI and automation",
     "Practical AI features and workflow automation that take repetitive work off your team.",
     ["AI chat and search", "Document processing", "Workflow automation", "LLM integrations"]),
    ("consulting", "Technology consulting",
     "Help choosing a stack, planning a build, or getting a stalled project moving again.",
     ["Architecture and stack choices", "Project planning and estimates", "Code reviews", "Project rescue"]),
]

WAYS = [
    ("Fixed-scope project", "A defined piece of work with an agreed scope, timeline and cost.",
     "a new website, app or the first version of a product."),
    ("Dedicated team", "Our designers and engineers work as an extension of your team, month to month.",
     "ongoing product development with changing priorities."),
    ("Ongoing support", "Hosting, monitoring, fixes and small improvements after launch.",
     "software that's live and needs looking after."),
]

STEPS = [
    ("Understand", "We learn your business, your users and what success looks like before we suggest anything.",
     "A short written brief of goals, users and constraints"),
    ("Plan", "We turn the brief into a clear scope, timeline and cost, written in plain language.",
     "Scope, timeline, cost and a first design direction"),
    ("Build", "We work in short cycles and show you working software as we go, not only at the end.",
     "Regular demos of working software you can try"),
    ("Run", "After launch we can host, monitor and keep improving what we built.",
     "Hosting, monitoring and a plan for what comes next"),
]

STACK = [
    ("Frontend", "TypeScript, React, Next.js"),
    ("Backend", "Node.js, Python"),
    ("Mobile", "React Native, Flutter"),
    ("Databases", "PostgreSQL, MongoDB, Redis"),
    ("Cloud and DevOps", "AWS, Google Cloud, Docker"),
    ("AI", "LLM APIs, vector search"),
]

TICKER = ["Websites", "Web apps", "Mobile apps", "SaaS platforms", "Dashboards", "Customer portals",
          "APIs", "AI assistants", "Workflow automation", "Cloud infrastructure"]

FAQ = [
    ("What does “hybrid technology company” mean?",
     "We do two kinds of work. We build software for clients, and we're building SaaS products of our own. The same team does both, so we build client software the way we want our own to be built: to keep working long after launch."),
    ("What kinds of projects do you take on?",
     "Websites, web and mobile apps, custom platforms, cloud setup and AI features. If you're not sure whether your project fits, write to us and ask."),
    ("How is a project priced?",
     "Once we understand what you need, we send a written scope with a timeline and cost. Nothing starts until you've agreed to it."),
    ("Can you look after the software after launch?",
     "Yes. We can host, monitor and keep improving what we build, or hand it over to your own team with documentation."),
    ("Where are you based?",
     f"Our office is at {STREET}, {CITY}, {REGION}. We work with clients in {CITY} and anywhere else over email and video calls."),
    ("When will your own products be available?",
     "Lekha, Sahayak and Kosh are in development. Ask for early access and we'll tell you when you can try them."),
    ("How do we get started?",
     f'Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{TEL}">{PHONE}</a> with a few lines about your project. We\'ll reply to set up a first conversation.'),
]


def mock_lekha(sm=False):
    rows = [("INV-1042", "Patel Hardware", "₹18,400", "ok", "Paid"),
            ("INV-1041", "Mehta & Sons", "₹6,250", "due", "Due"),
            ("INV-1040", "Shree Agencies", "₹32,900", "ok", "Paid"),
            ("INV-1039", "Rao Electricals", "₹9,780", "late", "Overdue")]
    if sm:
        rows = rows[:3]
    r = "".join(f'<div class="mock__row"><span>{a}</span><span>{b}</span><span>{c}</span><i class="tag tag--{d}">{e}</i></div>' for a, b, c, d, e in rows)
    return (f'<div class="mock{" mock--sm" if sm else ""}" role="img" aria-label="Illustration of Lekha showing a list of invoices and their payment status">'
            f'<div class="mock__top"><i></i><i></i><i></i><b>Invoices</b><span class="mock__app">Lekha</span></div>{r}'
            f'<div class="mock__sum"><span>GST this month</span><span>₹42,310</span></div></div>')


def mock_sahayak(sm=False):
    msgs = [("", "Do you deliver to Ahmedabad?"),
            ("bot", "Yes, orders reach Ahmedabad in 2–3 days. Shall I check stock for you?"),
            ("", "Yes, the steel water bottle."),
            ("bot", "We have 46 in stock. Here's the link to order.")]
    if sm:
        msgs = msgs[:2]
    m = "".join(f'<p class="mock__bubble{" mock__bubble--bot" if k else ""}">{t}</p>' for k, t in msgs)
    note = "" if sm else '<p class="mock__note">Sahayak can hand the chat to your team at any point</p>'
    return (f'<div class="mock{" mock--sm" if sm else ""}" role="img" aria-label="Illustration of Sahayak answering a customer question in a chat">'
            f'<div class="mock__top"><i></i><i></i><i></i><b>Website chat</b><span class="mock__app">Sahayak</span></div>{m}{note}</div>')


def mock_kosh(sm=False):
    items = [("Steel water bottles", 46, 46, False), ("USB-C cables", 124, 90, False),
             ("A5 notebooks", 12, 12, True), ("Desk lamps", 31, 31, False)]
    if sm:
        items = items[:3]
    rows = "".join(
        f'<div class="mock__stock"><span>{n}</span><span>{"<i class=\"tag tag--late\">Low</i> " if low else ""}{q}</span>'
        f'<div class="mock__bar{" mock__bar--low" if low else ""}"><span style="width:{w}%"></span></div></div>'
        for n, q, w, low in items)
    return (f'<div class="mock{" mock--sm" if sm else ""}" role="img" aria-label="Illustration of Kosh showing stock levels, with one item running low">'
            f'<div class="mock__top"><i></i><i></i><i></i><b>Stock: all locations</b><span class="mock__app">Kosh</span></div>{rows}</div>')


PRODUCTS = [
    ("lekha", "Lekha", "लेखा", "panel--neel", mock_lekha,
     "Billing and GST invoicing for small businesses.",
     "Lekha brings invoices, payments and GST into one simple workflow, so owners spend less time on paperwork and always know who owes what.",
     "small businesses, shops and freelancers who bill customers every week.",
     ["GST-ready invoices", "Payment reminders by email and WhatsApp", "Simple reports for your accountant", "Works on phone and desktop"]),
    ("sahayak", "Sahayak", "सहायक", "panel--deep", mock_sahayak,
     "An AI assistant that answers your customers.",
     "Sahayak learns from your documents, catalogue and past conversations, then answers customer questions on your website and WhatsApp, and hands over to a person when it should.",
     "businesses that answer the same customer questions every day.",
     ["Trained on your own content", "Website chat and WhatsApp", "Hands over to your team when needed", "Answers in English and Hindi"]),
    ("kosh", "Kosh", "कोष", "panel--neel", mock_kosh,
     "Inventory and stock tracking across locations.",
     "Kosh keeps stock counts right across stores and warehouses, warns you before items run out, and shows what is actually selling.",
     "retailers and distributors with stock in more than one place.",
     ["Stock across stores and warehouses", "Low-stock alerts", "Barcode scanning from a phone", "Sales and movement reports"]),
]


def steps_html():
    return "\n".join(f"""        <li class="step">
          <h3 class="step__title"><span class="step__num">{i}</span> {t}</h3>
          <p>{d}</p>
          <p class="step__get"><span class="label">You get</span>{g}</p>
        </li>""" for i, (t, d, g) in enumerate(STEPS, 1))


def chips(items):
    """Pill links or facts in a page head."""
    out = []
    for href, text in items:
        out.append(f'<a href="{href}">{text}</a>' if href else f"<span>{text}</span>")
    return '<p class="chips">' + "".join(out) + "</p>"


def stack_html():
    return "\n".join(f"""        <div><dt>{a}</dt><dd>{t}</dd></div>""" for a, t in STACK)


def ways_html():
    return "\n".join(f"""        <div class="value">
          <h3>{t}</h3>
          <p>{d}</p>
          <p class="value__best"><b>Best for:</b> {b}</p>
        </div>""" for t, d, b in WAYS)

# ---------------------------------------------------------------- pages

def home():
    services = "\n".join(
        f"""        <a class="grid3__item" href="/services/#{sid}">
          {icon(sid)}
          <h3>{name}</h3>
          <p>{text}</p>
          <ul class="minitags">{''.join(f'<li>{x}</li>' for x in inc[:3])}</ul>
        </a>""" for sid, name, text, inc in SERVICES)
    products = "\n".join(
        f"""      <a class="panel {cls} panel--third" href="/products/#{pid}">
        <span class="panel__bg panel__bg--sm" lang="hi" aria-hidden="true">{hi}</span>
        <span class="panel__body">
          <span class="panel__title panel__title--sm">{name}</span>
          <span class="panel__en">{tag}</span>
          {mock(True)}
        </span>
        <span class="cap cap--left">In development</span>
        <span class="cap cap--right">Learn more {ARROW}</span>
      </a>""" for pid, name, hi, cls, mock, tag, *_ in PRODUCTS)
    faq = "\n".join(
        f"""        <details>
          <summary>{q}</summary>
          <p>{a}</p>
        </details>""" for q, a in FAQ)
    ticker = "".join(f"<li>{t}</li>" for t in TICKER)
    faq_ld = {"@type": "FAQPage", "@id": SITE + "/#faq", "mainEntity": [
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer", "text": a.replace('<a href="mailto:' + EMAIL + '">', "").replace('<a href="tel:' + TEL + '">', "").replace("</a>", "")}}
        for q, a in FAQ]}

    return (head("KARYVN Technologies | Software Development Company in Surat",
                 "Hybrid technology company in Surat, Gujarat. We build websites, apps, custom software and AI features for businesses, and SaaS products of our own.",
                 "/", [ORG, WEBSITE, faq_ld])
            + bar("/") + f"""
  <main id="main">
    <section class="panel panel--neel hero" aria-labelledby="hero-title">
      <span class="panel__bg" lang="hi" aria-hidden="true">कार्यवान</span>
      <div class="hero__text">
        <h1 id="hero-title" class="hero__title">Software for our clients, and software of our own.</h1>
        <p class="hero__lede">KARYVN Technologies is a hybrid technology company in {CITY}. We design and build websites, apps and platforms for businesses, and we're building SaaS products of our own.</p>
        <div class="hero__actions">
          <a class="btn btn--light" href="/contact/">Start a project</a>
          <a class="btn btn--ghost" href="/products/">See our products</a>
        </div>
      </div>
      <div class="hero__screens">
        {mock_lekha(True)}
        {mock_sahayak(True)}
        {mock_kosh(True)}
      </div>
    </section>

    <div class="ticker" role="region" aria-label="What we build">
      <div class="ticker__track">
        <ul>{ticker}</ul>
        <ul aria-hidden="true">{ticker}</ul>
      </div>
    </div>

    <section class="block" aria-labelledby="sides-title">
      <div class="split split--center">
        <div class="prose">
          <h2 id="sides-title" class="block__title">One team, two kinds of work</h2>
          <p>Client work keeps us close to real problems across many industries. Building our own products makes us think about what it takes to keep software working long after launch. You get a team that thinks about both.</p>
        </div>
        <div class="sides">
          <a class="side" href="/services/">
            <span class="label">For clients</span>
            <span class="side__title">Technology services, from a first website to a full platform.</span>
            <span class="side__more">View services {ARROW}</span>
          </a>
          <a class="side side--dark" href="/products/">
            <span class="label">For ourselves</span>
            <span class="side__title">SaaS products we're building, to own and run ourselves.</span>
            <span class="side__more">View products {ARROW}</span>
          </a>
        </div>
      </div>
    </section>

    <section class="block" aria-labelledby="services-title">
      <div class="block__head">
        <h2 id="services-title" class="block__title">What we do for clients</h2>
        <a class="textlink" href="/services/">All services {ARROW}</a>
      </div>
      <div class="grid3">
{services}
      </div>
    </section>

    <section class="block block--tint" aria-labelledby="tech-title">
      <div class="block__head">
        <h2 id="tech-title" class="block__title">Technology we use</h2>
        <a class="textlink" href="/services/#stack">How we work {ARROW}</a>
      </div>
      <dl class="stack stack--6">
{stack_html()}
      </dl>
    </section>

    <section class="block block--flush" aria-labelledby="products-title">
      <div class="block__head">
        <h2 id="products-title" class="block__title">Products we're building</h2>
        <a class="textlink" href="/products/">All products {ARROW}</a>
      </div>
    </section>
    <div class="trio">
{products}
    </div>

    <section class="block block--tint" aria-labelledby="process-title">
      <h2 id="process-title" class="block__title">How a project runs</h2>
      <ol class="steps">
{steps_html()}
      </ol>
    </section>

    <section class="block" aria-labelledby="ways-title">
      <h2 id="ways-title" class="block__title">Ways to work with us</h2>
      <div class="values">
{ways_html()}
      </div>
    </section>

    <section class="block block--tint" aria-labelledby="faq-title">
      <div class="split">
        <div class="prose">
          <h2 id="faq-title" class="block__title">Questions</h2>
          <p>Don't see yours? Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we'll answer it.</p>
        </div>
        <div class="faq">
{faq}
        </div>
      </div>
    </section>
{CONTACT_PANEL}  </main>
""" + FOOT)


def services():
    rows = "\n".join(
        f"""        <div class="row row--lg" id="{sid}">
          <h3 class="row__name">{icon(sid)}{name}</h3>
          <div>
            <p class="row__text">{text}</p>
            <ul class="row__includes" aria-label="{name} includes">
              {''.join(f'<li>{x}</li>' for x in inc)}
            </ul>
          </div>
        </div>""" for sid, name, text, inc in SERVICES)
    svc_ld = [{"@type": "Service", "@id": f"{SITE}/services/#{sid}", "name": name, "description": text,
               "serviceType": name, "provider": {"@id": ORG_ID}, "areaServed": "IN"}
              for sid, name, text, _ in SERVICES]
    return (head("Software Development Services in Surat | KARYVN Technologies",
                 "Web and mobile apps, custom software, product design, cloud and DevOps, AI and automation, and consulting from KARYVN Technologies, Surat.",
                 "/services/", page_ld("WebPage", "/services/", "Services") + svc_ld)
            + bar("/services/") + f"""
  <main id="main">
    <section class="panel panel--neel panel--page" aria-labelledby="page-title">
      <div class="panel__body">
        <h1 id="page-title" class="panel__title panel__title--md">Services</h1>
        <p class="panel__en">We design, build and run software for businesses that need it done properly, from a first website to a full platform.</p>
        {chips([(f"#{sid}", name) for sid, name, *_ in SERVICES])}
      </div>
      <p class="cap cap--left">For clients</p>
      <a class="cap cap--right" href="/contact/">Start a project {ARROW}</a>
    </section>

    <section class="block" aria-labelledby="list-title">
      <h2 id="list-title" class="block__title">What we do</h2>
      <div class="rows">
{rows}
      </div>
    </section>

    <section class="block block--tint" aria-labelledby="ways-title">
      <h2 id="ways-title" class="block__title">Ways to work with us</h2>
      <p class="lede">Pick the arrangement that fits your project. You can move between them as your needs change.</p>
      <div class="values">
{ways_html()}
      </div>
    </section>

    <section class="block" aria-labelledby="process-title">
      <h2 id="process-title" class="block__title">How a project runs</h2>
      <ol class="steps">
{steps_html()}
      </ol>
    </section>

    <section class="block block--tint" id="stack" aria-labelledby="stack-title">
      <h2 id="stack-title" class="block__title">Technology we use</h2>
      <p class="lede">We choose tools for each project, but these are the ones we reach for most.</p>
      <dl class="stack">
{stack_html()}
      </dl>
    </section>
{CONTACT_PANEL}  </main>
""" + FOOT)


def products():
    blocks = "\n".join(
        f"""    <section class="product{' product--flip' if i % 2 else ''}" id="{pid}" aria-labelledby="{pid}-title">
      <div class="panel {cls} product__panel">
        <span class="panel__bg panel__bg--sm" lang="hi" aria-hidden="true">{hi}</span>
        <div class="panel__body">
          <p class="panel__title panel__title--md" aria-hidden="true">{name}</p>
          {mock()}
        </div>
      </div>
      <div class="product__info">
        <p class="status label">In development</p>
        <h2 id="{pid}-title">{name}: {tag[0].lower() + tag[1:]}</h2>
        <p>{desc}</p>
        <p class="product__for"><b>Made for</b> {who}</p>
        <ul class="product__features" aria-label="Planned features of {name}">
          {''.join(f'<li>{f}</li>' for f in feats)}
        </ul>
        <a class="textlink" href="mailto:{EMAIL}?subject=Early%20access%3A%20{name}">Ask for early access to {name} {ARROW}</a>
      </div>
    </section>""" for i, (pid, name, hi, cls, mock, tag, desc, who, feats) in enumerate(PRODUCTS))
    return (head("SaaS Products: Lekha, Sahayak and Kosh | KARYVN Technologies",
                 "Lekha for billing and GST invoicing, Sahayak for AI customer support, and Kosh for inventory: SaaS products in development at KARYVN.",
                 "/products/", page_ld("CollectionPage", "/products/", "Products"))
            + bar("/products/") + f"""
  <main id="main">
    <section class="panel panel--deep panel--page" aria-labelledby="page-title">
      <div class="panel__body">
        <h1 id="page-title" class="panel__title panel__title--md">Products</h1>
        <p class="panel__en">SaaS products we're building, to own and run ourselves. Each one is built by the same people and with the same practices we bring to client work.</p>
        {chips([(f"#{pid}", name) for pid, name, *_ in PRODUCTS])}
      </div>
      <p class="cap cap--left">For ourselves</p>
    </section>

{blocks}

    <section class="block" aria-labelledby="early-title">
      <div class="split">
        <h2 id="early-title" class="block__title">Want to try them first?</h2>
        <div class="prose">
          <p>All three products are in development, and the features above are what we're planning. Tell us which one you're interested in and how you'd use it, and we'll invite you when there's something to try.</p>
          <a class="textlink" href="mailto:{EMAIL}?subject=Early%20access">Ask for early access {ARROW}</a>
        </div>
      </div>
    </section>
  </main>
""" + FOOT)


def about():
    values = [
        ("Ownership", "We treat your product as if we had to run it ourselves, because that's how we're building our own."),
        ("Clarity", "Scopes, estimates and updates in plain language, so you always know where things stand."),
        ("Craft", "Clean code, careful design and tests, because shortcuts come back as bugs."),
        ("Honesty", "If something won't work, or will cost more than it's worth, we say so early."),
        ("Long-term thinking", "We build for the years of use after launch, not just for launch day."),
        ("Curiosity", "We keep learning new tools, and adopt them only when they make things better."),
    ]
    vals = "\n".join(f"""        <div class="value">
          <h3>{t}</h3>
          <p>{d}</p>
        </div>""" for t, d in values)
    return (head("About KARYVN Technologies (Kāryavān) | Surat, Gujarat",
                 f"KARYVN Technologies takes its name from Kāryavān: one who has work to do. Founded in {FOUNDED} in {CITY}, Gujarat. Our story, mission and values.",
                 "/about/", page_ld("AboutPage", "/about/", "About"))
            + bar("/about/") + f"""
  <main id="main">
    <section class="panel panel--neel panel--page" aria-labelledby="page-title">
      <span class="panel__bg" lang="hi" aria-hidden="true">कार्यवान</span>
      <div class="panel__body">
        <h1 id="page-title" class="panel__title panel__title--md">About kāryavān</h1>
        <p class="panel__en">A technology company named for the work itself.</p>
        {chips([("", f"Founded {FOUNDED}"), ("", f"{CITY}, {REGION}, {COUNTRY}"), ("/products/", "3 products in development")])}
      </div>
      <p class="cap cap--left">{CITY}, since {FOUNDED}</p>
    </section>

    <section class="block" aria-labelledby="name-title">
      <div class="split">
        <h2 id="name-title" class="block__title">The name</h2>
        <div class="prose">
          <p>KARYVN is short for Kāryavān, a Sanskrit word for someone who has work to do: a task to carry out, and the purpose to see it through.</p>
          <p>We didn't name the company after the first thing we would build. We named it after the reason we build at all.</p>
        </div>
      </div>
    </section>

    <section class="block" aria-labelledby="glance-title">
      <div class="split">
        <h2 id="glance-title" class="block__title">At a glance</h2>
        <dl class="details">
          <div><dt>Founded</dt><dd>{FOUNDED}</dd></div>
          <div><dt>Based in</dt><dd>{CITY}, {REGION}, {COUNTRY}</dd></div>
          <div><dt>What we do</dt><dd>Technology services for businesses, and SaaS products of our own</dd></div>
          <div><dt>Products</dt><dd><a href="/products/">Lekha, Sahayak and Kosh</a>, in development</dd></div>
        </dl>
      </div>
    </section>

    <section class="block" aria-labelledby="story-title">
      <div class="split">
        <h2 id="story-title" class="block__title">Why hybrid</h2>
        <div class="prose">
          <p>KARYVN Technologies does two kinds of work. We build software for clients, and we're building SaaS products of our own.</p>
          <p>Each side makes the other better. Client projects show us real problems across many industries. Building our own products means living with every technical decision long after launch, not just until handover. Clients get a team that plans for what happens after launch day.</p>
        </div>
      </div>
    </section>

    <section class="block block--tint" aria-labelledby="mission-title">
      <h2 id="mission-title" class="block__title">Vision and mission</h2>
      <div class="values values--2">
        <div class="value">
          <h3>Vision</h3>
          <p>Software that businesses can depend on for years, not months.</p>
        </div>
        <div class="value">
          <h3>Mission</h3>
          <p>Build and run reliable software, for our clients and for ourselves, and give both the same care.</p>
        </div>
      </div>
    </section>

    <section class="block" aria-labelledby="values-title">
      <h2 id="values-title" class="block__title">What we value</h2>
      <div class="values">
{vals}
      </div>
    </section>
{CONTACT_PANEL}  </main>
""" + FOOT)


def contact():
    return (head("Contact KARYVN Technologies | Surat, Gujarat",
                 f"Contact KARYVN Technologies in {CITY}: email {EMAIL}, call {PHONE}, or visit us at {STREET}, {CITY}.",
                 "/contact/", page_ld("ContactPage", "/contact/", "Contact"))
            + bar("/contact/") + f"""
  <main id="main">
    <section class="panel panel--deep panel--page" aria-labelledby="page-title">
      <span class="panel__bg" lang="hi" aria-hidden="true">लिखिए</span>
      <div class="panel__body">
        <h1 id="page-title" class="panel__title panel__title--md">Contact</h1>
        <p class="panel__en">Start a project, ask about our products, or just say hello.</p>
        {chips([(f"mailto:{EMAIL}", EMAIL), (f"tel:{TEL}", PHONE)])}
      </div>
      <p class="cap cap--left">{CITY}, {REGION}</p>
    </section>

    <section class="block" aria-labelledby="reach-title">
      <div class="split">
        <h2 id="reach-title" class="block__title">Reach us</h2>
        <dl class="details details--wide">
          <div><dt>Projects and questions</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
          <div><dt>Phone</dt><dd><a href="tel:{TEL}">{PHONE}</a></dd></div>
          <div><dt>Careers</dt><dd><a href="mailto:{HR}">{HR}</a></dd></div>
          <div>
            <dt>Office</dt>
            <dd>
              <address>{STREET}<br>{CITY}, {REGION}, {COUNTRY}</address>
              <a class="textlink" href="{MAPS}" target="_blank" rel="noopener">Open in Google Maps {ARROW}</a>
            </dd>
          </div>
        </dl>
      </div>
    </section>

    <section class="block block--tint" aria-labelledby="include-title">
      <div class="split">
        <h2 id="include-title" class="block__title">What to include</h2>
        <ul class="checklist">
          <li>What you want to build, in a few lines</li>
          <li>Who it's for</li>
          <li>When you need it</li>
          <li>A budget range, if you have one</li>
          <li>Links to anything that already exists</li>
        </ul>
      </div>
    </section>

    <section class="block" aria-labelledby="careers-title">
      <div class="split">
        <h2 id="careers-title" class="block__title">Work with us</h2>
        <div class="prose">
          <p>Interested in joining KARYVN? Send your CV and a short note about the kind of work you'd like to do.</p>
          <a class="textlink" href="mailto:{HR}?subject=Careers">Write to {HR} {ARROW}</a>
        </div>
      </div>
    </section>

    <section class="block" aria-labelledby="next-title">
      <h2 id="next-title" class="block__title">What happens next</h2>
      <ol class="steps">
        <li class="step">
          <h3 class="step__title"><span class="step__num">1</span> We reply</h3>
          <p>We reply by email to set up a first conversation.</p>
        </li>
        <li class="step">
          <h3 class="step__title"><span class="step__num">2</span> We talk</h3>
          <p>A short call or a visit to our {CITY} office, to understand your business and what success looks like.</p>
        </li>
        <li class="step">
          <h3 class="step__title"><span class="step__num">3</span> You get a scope</h3>
          <p>A written plan with timeline and cost. Nothing starts until you agree to it.</p>
        </li>
        <li class="step">
          <h3 class="step__title"><span class="step__num">4</span> We build</h3>
          <p>Short cycles, working software as we go, and you see progress throughout.</p>
        </li>
      </ol>
    </section>
  </main>
""" + FOOT)


def not_found():
    html = (head("Page not found | KARYVN Technologies", "This page doesn't exist.", "/404.html", [ORG])
            .replace('<meta name="robots" content="index, follow">', '<meta name="robots" content="noindex">')
            .replace(f'  <link rel="canonical" href="{SITE}/404.html">\n', "")
            + bar("").replace("<body>", '<body class="page-404">') + f"""
  <main id="main" class="panel panel--neel">
    <div class="panel__body">
      <h1 class="panel__title panel__title--md">This page doesn't exist.</h1>
      <p class="panel__en">The link may be old or mistyped. Try one of these instead.</p>
      <p class="panel__en"><a href="/">Home</a> &nbsp; <a href="/services/">Services</a> &nbsp; <a href="/products/">Products</a> &nbsp; <a href="/about/">About</a> &nbsp; <a href="/contact/">Contact</a></p>
    </div>
  </main>
""" + FOOT)
    return html


PAGES = {"index.html": home, "services/index.html": services, "products/index.html": products,
         "about/index.html": about, "contact/index.html": contact, "404.html": not_found}

for rel, fn in PAGES.items():
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(fn(), encoding="utf-8")
    print("wrote", out.relative_to(ROOT))
