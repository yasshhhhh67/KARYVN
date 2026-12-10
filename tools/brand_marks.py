"""KARYVN logo marks, built from the website's own lettering and turned into outlines.

The website sets its logo as text:
  - wordmark: "kāryavān" in Barlow 400, letter-spacing +0.01em (top bar in Ink, footer in off-white)
  - symbol:   "kā" in Barlow 400 on the indigo rounded square (assets/img/favicon.svg)

This module draws the same text from the Barlow font file as SVG paths, applying Barlow's own
kerning, so the logo files look exactly like the site without needing the font installed.

Needs fontTools and Barlow-Regular.ttf (free, OFL, from github.com/google/fonts, ofl/barlow).
Pass the font path to load(); it isn't kept in this repository.
"""
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

WORD = "kāryavān"
TRACKING = 0.01  # em, as on the site
_font = None


def load(path):
    global _font
    _font = TTFont(path)


def _pair_value(st, a, b):
    if a not in st.Coverage.glyphs:
        return None
    if st.Format == 1:
        for rec in st.PairSet[st.Coverage.glyphs.index(a)].PairValueRecord:
            if rec.SecondGlyph == b:
                return getattr(rec.Value1, "XAdvance", 0) or 0
        return None
    c1 = st.ClassDef1.classDefs.get(a, 0)
    c2 = st.ClassDef2.classDefs.get(b, 0)
    v = st.Class1Record[c1].Class2Record[c2].Value1
    return (getattr(v, "XAdvance", 0) or 0) if v is not None else None


def _kerning(glyphs):
    """Horizontal kerning for each adjacent pair, from the font's GPOS 'kern' pair lookups."""
    gpos = _font["GPOS"].table
    idx = sorted({li for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag == "kern"
                  for li in fr.Feature.LookupListIndex})
    out = []
    for a, b in zip(glyphs, glyphs[1:]):
        val = 0
        for li in idx:
            lookup = gpos.LookupList.Lookup[li]
            found = None
            for st in lookup.SubTable:
                if lookup.LookupType == 9:
                    if st.ExtensionLookupType != 2:
                        continue
                    st = st.ExtSubTable
                elif lookup.LookupType != 2:
                    continue
                found = _pair_value(st, a, b)
                if found is not None:
                    break  # first matching subtable wins
            if found:
                val += found
        out.append(val)
    return out


def outline(text, size, tracking=0.0):
    """Return (svg path d, ink bounds (x0, y0, x1, y1), advance width) for text at size px, baseline y=0."""
    cmap = _font.getBestCmap()
    gs = _font.getGlyphSet()
    upm = _font["head"].unitsPerEm
    glyphs = [cmap[ord(c)] for c in text]
    kern = _kerning(glyphs) + [0]
    s = size / upm
    x = 0.0
    pen = SVGPathPen(gs)
    bpen = BoundsPen(gs)
    for g, k in zip(glyphs, kern):
        t = (s, 0, 0, -s, x, 0)  # flip y: font units are y-up
        gs[g].draw(TransformPen(pen, t))
        gs[g].draw(TransformPen(bpen, t))
        x += (gs[g].width + k) * s + tracking * size
    advance = x - tracking * size  # no tracking after the last letter
    return pen.getCommands(), bpen.bounds, advance


def wordmark(colour, title="kāryavān"):
    """The site's wordmark as a filled path, cropped to the ink with a small margin."""
    d, (x0, y0, x1, y1), _ = outline(WORD, 100, TRACKING)
    pad = 4
    vb = f"{x0 - pad:.2f} {y0 - pad:.2f} {x1 - x0 + 2 * pad:.2f} {y1 - y0 + 2 * pad:.2f}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{title}">'
            f'<title>{title}</title><path fill="{colour}" d="{d}"/></svg>')


def symbol(bg="#1F2A66", fg="#F7F5F0", title="KARYVN Technologies"):
    """The site's favicon: kā, Barlow 400 at 38/64, centred, baseline at 45/64, on a 64 tile, radius 14."""
    d, _, adv = outline("kā", 38)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="{title}">'
            f'<title>{title}</title><rect width="64" height="64" rx="14" fill="{bg}"/>'
            f'<path transform="translate({32 - adv / 2:.3f} 45)" fill="{fg}" d="{d}"/></svg>')
