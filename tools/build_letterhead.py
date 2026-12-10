#!/usr/bin/env python3
"""Builds the blank A4 letterhead PDF: brand/letterhead/karyvn-letterhead-a4.pdf

    python3 tools/build_letterhead.py path/to/barlow-fonts-folder

The folder must hold Barlow-Regular.ttf and Barlow-Medium.ttf (free, OFL, github.com/google/fonts,
ofl/barlow). Text is drawn as vector outlines, so the PDF needs no fonts to print. The large faint
Devanagari "का" comes from brand/letterhead/karyvn-letterhead-mark.png (the same image the typing
page uses). The layout matches brand/letterhead/index.html.
"""
import pathlib, struct, sys, zlib

from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import brand_marks as m  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIR = ROOT / "brand" / "letterhead"
OUT = DIR / "karyvn-letterhead-a4.pdf"
MARK = DIR / "karyvn-letterhead-mark.png"

MM = 72 / 25.4
W, H = 210 * MM, 297 * MM

INK, SOFT, RULE, NEEL, GERU, HALDI = "#17171A", "#5D5D63", "#DEDCD6", "#1F2A66", "#9A3B24", "#D9A21B"

# Layout in mm from the top-left corner (shared with index.html)
LEFT, RIGHT = 22, 192
BAND_W = 5                                   # left-edge band: indigo, ochre, turmeric
BAND_SPLITS = (202.0, 272.7)                 # where ochre and turmeric start (proportions 1 : .35 : .12)
WORDMARK_TOP, WORDMARK_W = 17, 50
DESCRIPTOR = ("TECHNOLOGY SERVICES", "AND SAAS PRODUCTS")
DESC_SIZE, DESC_TRACK, DESC_GAP = 8.5, 0.06, 4.5
RULE_Y, RULE_H, RULE_GAP = 34, 0.6, 0.8      # segmented rule: indigo, ochre 14mm, turmeric 5mm
MARK_BOX = (112, 150, 98, 118)               # x, y, w, h of the faint "का"
FOOT_RULE_Y = 271
ROW1_Y, ROW2_Y = 278, 284                    # footer baselines
FOOT_SIZE, LABEL_GAP, ITEM_GAP = 8.3, 1.4, 5

ADDRESS = "GF 44, Sunrise Commercial Complex, Surat, Gujarat, India"
TAGLINE = "Software for our clients, and software of our own."
CONTACTS = [("T", "+91 70962 00343"), ("E", "contact@karyvn.tech"), ("W", "karyvn.tech")]


def rgb(h):
    h = h.lstrip("#")
    return " ".join(f"{int(h[i:i + 2], 16) / 255:.4f}" for i in (0, 2, 4))


def Y(mm):
    return H - mm * MM


class PdfPen(BasePen):
    """Writes glyph outlines as PDF path operators; quadratics become cubics."""

    def __init__(self, glyphset, ops, scale, ox, oy):
        super().__init__(glyphset)
        self.ops, self.s, self.ox, self.oy = ops, scale, ox, oy

    def _p(self, pt):
        return f"{self.ox + pt[0] * self.s:.3f} {self.oy + pt[1] * self.s:.3f}"

    def _moveTo(self, p):
        self.ops.append(f"{self._p(p)} m")

    def _lineTo(self, p):
        self.ops.append(f"{self._p(p)} l")

    def _curveToOne(self, p1, p2, p3):
        self.ops.append(f"{self._p(p1)} {self._p(p2)} {self._p(p3)} c")

    def _qCurveToOne(self, q, p2):
        p0 = self._getCurrentPoint()
        c1 = (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]))
        c2 = (p2[0] + 2 / 3 * (q[0] - p2[0]), p2[1] + 2 / 3 * (q[1] - p2[1]))
        self._curveToOne(c1, c2, p2)

    def _closePath(self):
        self.ops.append("h")


def _run(font, text, size, tracking):
    m._font = font
    gs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
    glyphs = [cmap[ord(c)] for c in text]
    kern = m._kerning(glyphs) + [0]
    advances = [(gs[g].width + k) * size / upm + tracking * size for g, k in zip(glyphs, kern)]
    return gs, glyphs, advances, size / upm


def text_width(font, text, size, tracking=0.0):
    """Width in pt, without trailing tracking."""
    return sum(_run(font, text, size, tracking)[2]) - tracking * size


def draw_text(ops, font, text, size, x_mm, baseline_mm, colour, align="left", tracking=0.0):
    """Filled outlines. x and baseline in mm from the top-left; size in pt. Returns the end x in mm."""
    gs, glyphs, advances, s = _run(font, text, size, tracking)
    width = text_width(font, text, size, tracking)
    cx = x_mm * MM - (width if align == "right" else 0)
    ops.append(f"{rgb(colour)} rg")
    for g, adv in zip(glyphs, advances):
        gs[g].draw(PdfPen(gs, ops, s, cx, Y(baseline_mm)))
        cx += adv
    ops.append("f")
    return x_mm + width / MM if align == "left" else x_mm


def ink_bounds(font, text, tracking):
    """Ink bounds of text in font units."""
    gs, glyphs, advances, _ = _run(font, text, font["head"].unitsPerEm, tracking)
    bp, x = BoundsPen(gs), 0
    for g, adv in zip(glyphs, advances):
        gs[g].draw(TransformPen(bp, (1, 0, 0, 1, x, 0)))
        x += adv
    return bp.bounds


def rect(ops, x, y_top, w, h, colour):
    ops.append(f"{rgb(colour)} rg {x * MM:.3f} {Y(y_top + h):.3f} {w * MM:.3f} {h * MM:.3f} re f")


def round_rect(ops, x, y_top, w, h, r, colour):
    x0, x1, y0, y1 = x * MM, (x + w) * MM, Y(y_top + h), Y(y_top)
    r = r * MM
    k = 0.5523 * r
    ops.append(f"{rgb(colour)} rg {x0 + r:.3f} {y0:.3f} m {x1 - r:.3f} {y0:.3f} l "
               f"{x1 - r + k:.3f} {y0:.3f} {x1:.3f} {y0 + r - k:.3f} {x1:.3f} {y0 + r:.3f} c "
               f"{x1:.3f} {y1 - r:.3f} l {x1:.3f} {y1 - r + k:.3f} {x1 - r + k:.3f} {y1:.3f} {x1 - r:.3f} {y1:.3f} c "
               f"{x0 + r:.3f} {y1:.3f} l {x0 + r - k:.3f} {y1:.3f} {x0:.3f} {y1 - r + k:.3f} {x0:.3f} {y1 - r:.3f} c "
               f"{x0:.3f} {y0 + r:.3f} l {x0:.3f} {y0 + r - k:.3f} {x0 + r - k:.3f} {y0:.3f} {x0 + r:.3f} {y0:.3f} c f")


def png_rgba(path):
    """(width, height, rgb bytes, alpha bytes) of an 8-bit RGBA, non-interlaced PNG, as a canvas writes it."""
    data = path.read_bytes()
    pos, idat, w, h = 8, b"", 0, 0
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
            assert depth == 8 and ctype == 6 and interlace == 0, "expected 8-bit RGBA PNG"
        elif kind == b"IDAT":
            idat += chunk
        pos += 12 + n
    raw, bpp, stride = zlib.decompress(idat), 4, w * 4
    prev, rgb_out, alpha, i = bytearray(stride), bytearray(), bytearray(), 0
    for _ in range(h):
        f, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        alpha += line[3::4]
        prev = line
    return w, h, alpha


def build(fonts_dir):
    regular = TTFont(fonts_dir / "Barlow-Regular.ttf")
    medium = TTFont(fonts_dir / "Barlow-Medium.ttf")
    ops = []

    # Large faint "का", cropped at the right edge (drawn first, behind everything)
    mx, my, mw, mh = MARK_BOX
    ops.append(f"q {mw * MM:.3f} 0 0 {mh * MM:.3f} {mx * MM:.3f} {Y(my + mh):.3f} cm /Mk Do Q")

    # Left-edge band
    rect(ops, 0, 0, BAND_W, BAND_SPLITS[0], NEEL)
    rect(ops, 0, BAND_SPLITS[0], BAND_W, BAND_SPLITS[1] - BAND_SPLITS[0], GERU)
    rect(ops, 0, BAND_SPLITS[1], BAND_W, 297 - BAND_SPLITS[1], HALDI)

    # Wordmark: the website's, near-black, top-left
    upm = regular["head"].unitsPerEm
    x0, y0, x1, y1 = ink_bounds(regular, m.WORD, m.TRACKING)
    size = WORDMARK_W * MM / ((x1 - x0) / upm)
    baseline = WORDMARK_TOP + y1 / upm * size / MM
    draw_text(ops, regular, m.WORD, size, LEFT - x0 / upm * size / MM, baseline, INK, tracking=m.TRACKING)

    # Descriptor, top-right, sitting on the wordmark's baseline
    for i, line in enumerate(reversed(DESCRIPTOR)):
        draw_text(ops, medium, line, DESC_SIZE, RIGHT, baseline - i * DESC_GAP, NEEL, align="right", tracking=DESC_TRACK)

    # Segmented rule
    haldi_x = RIGHT - 5
    geru_x = haldi_x - RULE_GAP - 14
    r = RULE_H / 2
    round_rect(ops, LEFT, RULE_Y, geru_x - RULE_GAP - LEFT, RULE_H, r, NEEL)
    round_rect(ops, geru_x, RULE_Y, 14, RULE_H, r, GERU)
    round_rect(ops, haldi_x, RULE_Y, 5, RULE_H, r, HALDI)

    # Footer: hairline, address and tagline, then labelled contacts
    ops.append(f"{rgb(RULE)} RG {0.3 * MM:.3f} w {LEFT * MM:.3f} {Y(FOOT_RULE_Y):.3f} m {RIGHT * MM:.3f} {Y(FOOT_RULE_Y):.3f} l S")
    x = draw_text(ops, medium, "A", FOOT_SIZE, LEFT, ROW1_Y, NEEL)
    draw_text(ops, regular, ADDRESS, FOOT_SIZE, x + LABEL_GAP, ROW1_Y, SOFT)
    draw_text(ops, medium, TAGLINE, FOOT_SIZE, RIGHT, ROW1_Y, NEEL, align="right")
    x = LEFT
    for label, value in CONTACTS:
        x = draw_text(ops, medium, label, FOOT_SIZE, x, ROW2_Y, NEEL)
        x = draw_text(ops, regular, value, FOOT_SIZE, x + LABEL_GAP, ROW2_Y, SOFT) + ITEM_GAP

    mw_px, mh_px, alpha = png_rgba(MARK)
    content = zlib.compress("\n".join(ops).encode())
    mask = zlib.compress(alpha, 9)
    colour = zlib.compress(bytes.fromhex(NEEL[1:]) * (mw_px * mh_px), 9)
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W:.3f} {H:.3f}] /Contents 4 0 R "
        f"/Resources << /XObject << /Mk 6 0 R >> >> /Group << /S /Transparency /CS /DeviceRGB >> >>".encode(),
        f"<< /Length {len(content)} /Filter /FlateDecode >>\nstream\n".encode() + content + b"\nendstream",
        b"<< /Title (KARYVN Technologies letterhead) /Author (KARYVN Technologies) /Producer (tools/build_letterhead.py) >>",
        f"<< /Type /XObject /Subtype /Image /Width {mw_px} /Height {mh_px} /ColorSpace /DeviceRGB /BitsPerComponent 8 "
        f"/SMask 7 0 R /Filter /FlateDecode /Length {len(colour)} >>\nstream\n".encode() + colour + b"\nendstream",
        f"<< /Type /XObject /Subtype /Image /Width {mw_px} /Height {mh_px} /ColorSpace /DeviceGray /BitsPerComponent 8 "
        f"/Filter /FlateDecode /Length {len(mask)} >>\nstream\n".encode() + mask + b"\nendstream",
    ]
    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, o in enumerate(objs, 1):
        offsets.append(len(pdf))
        pdf += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(pdf)
    pdf += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    pdf += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    pdf += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R /Info 5 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    OUT.write_bytes(pdf)
    print("wrote", OUT.relative_to(ROOT), len(pdf), "bytes; wordmark", f"{size:.1f}pt, baseline {baseline:.2f}mm;",
          f"ochre segment at {geru_x:.1f}mm")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python3 tools/build_letterhead.py path/to/barlow-fonts-folder")
    build(pathlib.Path(sys.argv[1]))
