#!/usr/bin/env python3
"""Builds the KARYVN brand kit into brand/: logo SVGs and the guidelines page (brand/index.html).

The logo is the one on the website, outlined from Barlow so the files don't need the font:

    python3 tools/build_brand.py path/to/Barlow-Regular.ttf

Barlow-Regular.ttf is free (OFL) from github.com/google/fonts (ofl/barlow); it isn't kept here.
PNG exports and social images are rendered in a browser from these SVGs and saved into brand/.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import brand_marks as m  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "brand"
if len(sys.argv) < 2:
    sys.exit("usage: python3 tools/build_brand.py path/to/Barlow-Regular.ttf")
m.load(sys.argv[1])

NEEL, DEEP, PAPER, INK, HALDI, GERU = "#1F2A66", "#151C45", "#FAF9F6", "#17171A", "#D9A21B", "#9A3B24"
ON_DARK = "#F7F5F0"

LOGOS = {
    "karyavan-wordmark-ink.svg": m.wordmark(INK),        # as in the website's top bar
    "karyavan-wordmark-white.svg": m.wordmark(ON_DARK),  # as in the website's footer
    "karyvn-symbol.svg": m.symbol(NEEL, ON_DARK),        # the website's favicon
}

COLOURS = [
    ("Neel", "Indigo", NEEL, "Signature colour. Page heads, headings, buttons, the symbol tile.", True),
    ("Neel deep", "Deep indigo", DEEP, "Footer and depth behind indigo. Never next to black.", True),
    ("Paper", "Off-white", PAPER, "Page background. Use instead of pure white.", False),
    ("Ink", "Near-black", INK, "Body text on Paper.", True),
    ("Haldi", "Turmeric", HALDI, "Accent. One call-to-action band per page. Ink text only on it.", False),
    ("Geru", "Red ochre", GERU, "Small accents: icons, labels, step numbers. Not for large areas.", True),
]
NEUTRALS = [("Ink soft", "#5D5D63", "Secondary text"), ("Rule", "#DEDCD6", "Hairlines"),
            ("Tint", "#F1EFE9", "Alternate sections"), ("Leaf", "#2F6B4F", "Success states in product UI only")]


def rgb(h):
    h = h.lstrip("#")
    return ", ".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def lum(h):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    r, g, b = (int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return .2126 * ch(r) + .7152 * ch(g) + .0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


def page():
    swatches = "\n".join(
        f"""      <div class="sw">
        <div class="sw__chip" style="background:{hx};color:{ON_DARK if dark else INK}"><span>{name}</span></div>
        <dl><dt>{alt}</dt><dd><code>{hx}</code></dd><dd><code>RGB {rgb(hx)}</code></dd></dl>
        <p>{use}</p>
      </div>""" for name, alt, hx, use, dark in COLOURS)
    neutrals = "\n".join(
        f'<li><i style="background:{hx}"></i><b>{n}</b> <code>{hx}</code> {u}</li>' for n, hx, u in NEUTRALS)
    pairs = [("Paper text on Neel", ON_DARK, NEEL), ("Ink on Paper", INK, PAPER), ("Neel on Paper", NEEL, PAPER),
             ("Ink on Haldi", INK, HALDI), ("Paper on Geru", ON_DARK, GERU), ("White on Haldi", "#FFFFFF", HALDI)]
    pair_rows = "\n".join(
        f'<tr><td><span class="pair" style="background:{bg};color:{fg}">Aa</span> {label}</td>'
        f'<td>{contrast(fg, bg):.1f}:1</td><td>{"Body text" if contrast(fg, bg) >= 4.5 else "Avoid"}</td></tr>'
        for label, fg, bg in pairs)
    files = "\n".join(f'<li><a href="logo/{f}" download>{f}</a></li>' for f in LOGOS)

    return f"""<!doctype html>
<html lang="en-IN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Brand guidelines | KARYVN Technologies</title>
  <meta name="robots" content="noindex">
  <link rel="icon" href="logo/karyvn-symbol.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow:wght@300;400;500&family=IBM+Plex+Mono:wght@400;500&family=Tiro+Devanagari+Hindi&display=swap" rel="stylesheet">
  <style>
    :root {{ --neel:{NEEL}; --deep:{DEEP}; --paper:{PAPER}; --ink:{INK}; --soft:#5D5D63; --rule:#DEDCD6; --tint:#F1EFE9; --haldi:{HALDI}; --geru:{GERU}; --on:{ON_DARK};
      --en:"Barlow",Helvetica,Arial,sans-serif; --mono:"IBM Plex Mono",ui-monospace,Menlo,monospace; --hi:"Tiro Devanagari Hindi",serif; --edge:clamp(16px,4vw,56px); }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--paper); color:var(--ink); font:400 17px/1.6 var(--en); -webkit-font-smoothing:antialiased; }}
    h1,h2,h3,p,dl,dd,ul,ol {{ margin:0; }} ul,ol {{ padding:0; list-style:none; }}
    a {{ color:var(--neel); text-underline-offset:4px; }}
    code, .label {{ font-family:var(--mono); font-size:.8125rem; }}
    .label {{ color:var(--geru); }}
    header.top {{ display:flex; align-items:center; justify-content:space-between; gap:16px; padding:14px var(--edge); border-bottom:1px solid var(--rule); }}
    header.top svg {{ height:24px; width:auto; display:block; }}
    .hero {{ position:relative; overflow:hidden; background:var(--neel); color:var(--on); padding:clamp(56px,9vw,120px) var(--edge); }}
    .hero .wm {{ position:absolute; right:-2vw; top:50%; transform:translateY(-50%); font:400 clamp(10rem,26vw,24rem)/1 var(--hi); opacity:.05; white-space:nowrap; pointer-events:none; }}
    .hero svg {{ width:min(560px,80vw); height:auto; display:block; }}
    .hero p {{ margin-top:28px; max-width:36rem; font-size:1.15rem; opacity:.85; }}
    section {{ padding:clamp(48px,7vw,88px) var(--edge); border-top:1px solid var(--rule); }}
    section.tint {{ background:var(--tint); border-top:0; }}
    .num {{ font-family:var(--mono); color:var(--geru); font-size:.875rem; }}
    h2 {{ font-weight:400; font-size:clamp(1.9rem,3.6vw,2.8rem); line-height:1.1; color:var(--neel); margin:6px 0 28px; letter-spacing:-.01em; }}
    h3 {{ font-weight:500; font-size:1.15rem; margin-bottom:8px; }}
    .lede {{ max-width:42rem; color:var(--soft); font-size:1.1rem; margin:-12px 0 32px; }}
    .cols {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr)); gap:20px; }}
    .card {{ border:1px solid var(--rule); border-radius:10px; background:#fff; padding:24px; }}
    .card p {{ color:var(--soft); }}
    .stage {{ display:grid; place-items:center; min-height:220px; border-radius:10px; padding:32px; }}
    .stage svg {{ max-width:100%; height:auto; }}
    .stage--paper {{ background:#fff; border:1px solid var(--rule); }} .stage--neel {{ background:var(--neel); }} .stage--deep {{ background:var(--deep); }} .stage--haldi {{ background:var(--haldi); }}
    .cap {{ margin-top:10px; color:var(--soft); font-size:.9375rem; }}
    .grid2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr)); gap:20px; }}
    .sizes {{ display:flex; align-items:flex-end; gap:24px; flex-wrap:wrap; }}
    .sizes figure {{ margin:0; text-align:center; }} .sizes figcaption {{ font:400 .75rem var(--mono); color:var(--soft); margin-top:6px; }}
    .clear {{ position:relative; display:inline-block; padding:48px; background:repeating-linear-gradient(45deg,#E9E6DE 0 6px,#fff 6px 12px); border-radius:6px; }}
    .clear > div {{ background:#fff; }} .clear svg {{ width:340px; max-width:60vw; height:auto; display:block; }}
    .sw {{ display:grid; gap:10px; }} .sw__chip {{ height:120px; border-radius:10px; padding:14px; display:flex; align-items:flex-end; font-weight:500; border:1px solid rgba(0,0,0,.06); }}
    .sw dl {{ display:flex; flex-wrap:wrap; gap:4px 14px; }} .sw dt {{ font-weight:500; width:100%; }} .sw p {{ color:var(--soft); font-size:.9375rem; }}
    .swatches {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr)); gap:24px; }}
    .neutrals {{ display:grid; gap:10px; margin-top:28px; }} .neutrals i {{ display:inline-block; width:18px; height:18px; border-radius:4px; vertical-align:-3px; margin-right:8px; border:1px solid var(--rule); }}
    table {{ border-collapse:collapse; margin-top:28px; width:100%; max-width:640px; }} td {{ padding:10px 12px 10px 0; border-bottom:1px solid var(--rule); }}
    .pair {{ display:inline-grid; place-items:center; width:40px; height:28px; border-radius:4px; margin-right:10px; font-weight:500; }}
    .type-sample {{ display:grid; gap:18px; }} .type-sample .row {{ display:grid; grid-template-columns:200px 1fr; gap:20px; align-items:baseline; padding:16px 0; border-bottom:1px solid var(--rule); }}
    .type-sample .meta {{ font:400 .8125rem var(--mono); color:var(--soft); }}
    .t1 {{ font-size:clamp(2.4rem,5vw,4.2rem); font-weight:400; line-height:1.05; letter-spacing:-.02em; color:var(--neel); }}
    .t2 {{ font-size:clamp(1.8rem,3vw,2.6rem); font-weight:400; line-height:1.1; color:var(--neel); }}
    .t3 {{ font-size:1.25rem; font-weight:500; }}
    .t5 {{ font:400 .8125rem var(--mono); color:var(--geru); }}
    .t6 {{ font:400 3rem/1 var(--hi); opacity:.35; }}
    .do, .dont {{ list-style:none; display:grid; gap:10px; }} .do li::before {{ content:"Do  "; font:500 .75rem var(--mono); color:#2F6B4F; }} .dont li::before {{ content:"Don't  "; font:500 .75rem var(--mono); color:var(--geru); }}
    .apps {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr)); gap:24px; }}
    .apps .avatar {{ max-width:240px; }}
    .apps img {{ width:100%; height:auto; display:block; border-radius:8px; border:1px solid var(--rule); background:#fff; }}
    .files {{ columns:2 260px; gap:24px; }} .files li {{ padding:6px 0; border-bottom:1px solid var(--rule); break-inside:avoid; font-family:var(--mono); font-size:.875rem; }}
    footer {{ padding:28px var(--edge); background:var(--deep); color:var(--on); font-size:.9375rem; }}
    @media (max-width:640px) {{ .type-sample .row {{ grid-template-columns:1fr; gap:6px; }} }}
  </style>
</head>
<body>
  <header class="top">
    <a href="/" aria-label="karyvn.tech home" class="top__mark">{m.wordmark(INK)}</a>
    <a href="#files">Download files</a>
  </header>

  <div class="hero">
    <span class="wm" lang="hi" aria-hidden="true">कार्यवान</span>
    {m.wordmark(ON_DARK)}
    <p>Brand guidelines for KARYVN Technologies: how the name, logo, colour and type work, and the files to use them.</p>
  </div>

  <section>
    <p class="num">01</p>
    <h2>The idea</h2>
    <div class="cols">
      <div class="card"><h3>The name</h3><p>Kāryavān: one who has work to do, and the purpose to see it through. Written in Latin letters with its macrons. KARYVN Technologies is the company's legal name.</p></div>
      <div class="card"><h3>What we are</h3><p>A hybrid technology company in Surat, Gujarat. We build software for clients, and we're building SaaS products of our own.</p></div>
      <div class="card"><h3>The look</h3><p>Indian and minimal, but clearly a software company. Indigo carries the brand, turmeric and ochre are small accents, product screens are the imagery. Devanagari appears only as a faint watermark.</p></div>
    </div>
  </section>

  <section class="tint">
    <p class="num">02</p>
    <h2>Logo</h2>
    <p class="lede">Two marks, both the ones on karyvn.tech: the wordmark in the top bar and footer, and the kā symbol used as the favicon. The files are the website's Barlow lettering turned into shapes, so they look the same without the font installed.</p>
    <div class="grid2">
      <div><div class="stage stage--paper">{m.wordmark(INK)}</div><p class="cap">Wordmark on light backgrounds: near-black, as in the website's top bar. Barlow Regular, letter-spacing +1%, macrons included.</p></div>
      <div><div class="stage stage--deep">{m.wordmark(ON_DARK)}</div><p class="cap">Wordmark on dark backgrounds: off-white, as in the website's footer and on indigo panels.</p></div>
      <div><div class="stage stage--paper"><div style="width:160px">{m.symbol(NEEL, ON_DARK)}</div></div><p class="cap">Symbol: "kā", the name's first syllable, in off-white on an indigo rounded square. The website's favicon. Use it where the wordmark won't fit: app icons, profile pictures, favicons.</p></div>
      <div><div class="stage stage--paper"><div style="display:flex;align-items:center;gap:18px"><div style="width:56px">{m.symbol(NEEL, ON_DARK)}</div><span style="font-size:1.25rem">KARYVN Technologies</span></div></div><p class="cap">Where the legal name is needed, set "KARYVN Technologies" in Barlow next to the mark rather than inside it.</p></div>
    </div>

    <h3 style="margin-top:48px">Clear space and minimum size</h3>
    <p class="cap" style="margin-bottom:20px">Keep clear space equal to the x-height (the height of the "a") on every side. Don't go below the minimum sizes.</p>
    <div class="clear"><div>{m.wordmark(INK)}</div></div>
    <div class="sizes" style="margin-top:28px">
      <figure><div style="width:96px">{m.wordmark(INK)}</div><figcaption>wordmark min 96px / 25mm</figcaption></figure>
      <figure><div style="width:16px">{m.symbol(NEEL, ON_DARK)}</div><figcaption>symbol min 16px / 5mm</figcaption></figure>
      <figure><div style="width:32px">{m.symbol(NEEL, ON_DARK)}</div><figcaption>32px</figcaption></figure>
      <figure><div style="width:64px">{m.symbol(NEEL, ON_DARK)}</div><figcaption>64px</figcaption></figure>
    </div>

    <div class="grid2" style="margin-top:48px">
      <div><h3>Do</h3><ul class="do">
        <li>Use the supplied files.</li>
        <li>Use the near-black wordmark on light backgrounds and the off-white one on indigo or deep indigo.</li>
        <li>Keep the macrons and the lowercase. They are part of the name.</li>
      </ul></div>
      <div><h3>Don't</h3><ul class="dont">
        <li>Retype the wordmark in another font or weight.</li>
        <li>Stretch, rotate, outline, or add shadows or gradients.</li>
        <li>Recolour it in turmeric, ochre or anything outside the palette.</li>
        <li>Write the logo in Devanagari, or add other words to it.</li>
        <li>Place it on busy photos or low-contrast colours.</li>
      </ul></div>
    </div>
  </section>

  <section>
    <p class="num">03</p>
    <h2>Colour</h2>
    <p class="lede">Indigo is the brand. Turmeric and ochre are accents used in small amounts. Large areas are Paper or indigo.</p>
    <div class="swatches">
{swatches}
    </div>
    <ul class="neutrals">{neutrals}</ul>
    <table>
      <tr><td><b>Pairing</b></td><td><b>Contrast</b></td><td><b>Use</b></td></tr>
{pair_rows}
    </table>
  </section>

  <section class="tint">
    <p class="num">04</p>
    <h2>Type</h2>
    <p class="lede">Barlow for everything people read. IBM Plex Mono for labels, numbers and anything code-like. Both are free on Google Fonts.</p>
    <div class="type-sample">
      <div class="row"><span class="meta">Display<br>Barlow 400, -2%</span><span class="t1">Software for our clients.</span></div>
      <div class="row"><span class="meta">Section heading<br>Barlow 400</span><span class="t2">How a project runs</span></div>
      <div class="row"><span class="meta">Card heading<br>Barlow 500</span><span class="t3">Custom software and SaaS</span></div>
      <div class="row"><span class="meta">Body<br>Barlow 400, 17px / 1.6</span><span>Internal tools, customer portals and multi-tenant SaaS platforms, from first version to scale.</span></div>
      <div class="row"><span class="meta">Label<br>IBM Plex Mono 400</span><span class="t5">In development</span></div>
      <div class="row"><span class="meta">Watermark only<br>Tiro Devanagari Hindi, 5–7%</span><span class="t6" lang="hi">कार्यवान</span></div>
    </div>
  </section>

  <section>
    <p class="num">05</p>
    <h2>Imagery and texture</h2>
    <div class="cols">
      <div class="card"><h3>Product screens</h3><p>Show the software: clean, simplified screens of Lekha, Sahayak and Kosh, on indigo. No stock photos of laptops or handshakes.</p></div>
      <div class="card"><h3>Devanagari watermark</h3><p>One large word behind an indigo panel, at 5–7% opacity: कार्यवान, लिखिए, or a product's name. Never as readable text, never on Paper.</p></div>
      <div class="card"><h3>Grain</h3><p>A light film grain (about 12% opacity) on large indigo areas keeps them from looking flat. Keep it subtle.</p></div>
    </div>
  </section>

  <section class="tint">
    <p class="num">06</p>
    <h2>Voice</h2>
    <div class="grid2">
      <div><ul class="do">
        <li>Plain words: "We build websites, apps and platforms."</li>
        <li>Specific over clever: say what happens next.</li>
        <li>Honest about status: products are "in development" until they launch.</li>
      </ul></div>
      <div><ul class="dont">
        <li>Buzzwords: "synergy", "cutting-edge", "world-class".</li>
        <li>Claims we can't back: client numbers, awards, scale.</li>
        <li>Hindi copy on the site; English only, Devanagari as texture.</li>
      </ul></div>
    </div>
  </section>

  <section>
    <p class="num">07</p>
    <h2>Applications</h2>
    <div class="apps">
      <figure style="margin:0"><img class="avatar" src="social/karyvn-avatar-800.png" alt="Profile picture: the kā symbol"><figcaption class="cap">Profile picture, 800 × 800</figcaption></figure>
      <figure style="margin:0"><img src="social/karyvn-linkedin-banner.png" alt="LinkedIn banner"><figcaption class="cap">LinkedIn banner, 1584 × 396</figcaption></figure>
      <figure style="margin:0"><img src="social/karyvn-x-header.png" alt="X header"><figcaption class="cap">X header, 1500 × 500</figcaption></figure>
      <figure style="margin:0"><img src="social/karyvn-og.png" alt="Link preview image"><figcaption class="cap">Link preview, 1200 × 630</figcaption></figure>
      <figure style="margin:0"><img src="stationery/karyvn-card-front.png" alt="Business card front"><figcaption class="cap">Business card front, 3.5 × 2 in at 300 dpi</figcaption></figure>
      <figure style="margin:0"><img src="stationery/karyvn-card-back.png" alt="Business card back"><figcaption class="cap">Business card back</figcaption></figure>
    </div>
  </section>

  <section class="tint" id="files">
    <p class="num">08</p>
    <h2>Files</h2>
    <p class="lede">SVG for web and print (scales to any size), PNG for everything else. Fonts: <a href="https://fonts.google.com/specimen/Barlow">Barlow</a> and <a href="https://fonts.google.com/specimen/IBM+Plex+Mono">IBM Plex Mono</a>.</p>
    <h3>Logo, SVG</h3>
    <ul class="files">
{files}
    </ul>
    <h3 style="margin-top:28px">Logo, PNG</h3>
    <ul class="files">
      <li><a href="logo/png/karyavan-wordmark-ink-2000.png" download>karyavan-wordmark-ink-2000.png</a></li>
      <li><a href="logo/png/karyavan-wordmark-white-2000.png" download>karyavan-wordmark-white-2000.png</a></li>
      <li><a href="logo/png/karyvn-symbol-1024.png" download>karyvn-symbol-1024.png</a></li>
    </ul>
    <h3 style="margin-top:28px">Social and stationery</h3>
    <ul class="files">
      <li><a href="social/karyvn-avatar-800.png" download>social/karyvn-avatar-800.png</a></li>
      <li><a href="social/karyvn-linkedin-banner.png" download>social/karyvn-linkedin-banner.png</a></li>
      <li><a href="social/karyvn-x-header.png" download>social/karyvn-x-header.png</a></li>
      <li><a href="social/karyvn-og.png" download>social/karyvn-og.png</a></li>
      <li><a href="stationery/karyvn-card-front.png" download>stationery/karyvn-card-front.png</a></li>
      <li><a href="stationery/karyvn-card-back.png" download>stationery/karyvn-card-back.png</a></li>
    </ul>
    <h3 style="margin-top:28px">Letterhead (A4)</h3>
    <ul class="files">
      <li><a href="letterhead/">letterhead/ (type a letter, then print or save as PDF)</a></li>
      <li><a href="letterhead/karyvn-letterhead-a4.pdf" download>letterhead/karyvn-letterhead-a4.pdf (blank, for printing)</a></li>
    </ul>
    <h3 style="margin-top:28px">Email signature</h3>
    <ul class="files">
      <li><a href="email/">email/ (copy and paste instructions)</a></li>
      <li><a href="email/karyvn-signature.html" download>email/karyvn-signature.html</a></li>
    </ul>
  </section>

  <footer>KARYVN Technologies, GF 44, Sunrise Commercial Complex, Surat, Gujarat, India. <a href="mailto:contact@karyvn.tech" style="color:inherit">contact@karyvn.tech</a></footer>
</body>
</html>
"""


def main():
    (OUT / "logo").mkdir(parents=True, exist_ok=True)
    for name, svg in LOGOS.items():
        (OUT / "logo" / name).write_text(svg + "\n", encoding="utf-8")
    (OUT / "index.html").write_text(page(), encoding="utf-8")
    print("wrote", len(LOGOS), "logo SVGs and brand/index.html")


if __name__ == "__main__":
    main()
