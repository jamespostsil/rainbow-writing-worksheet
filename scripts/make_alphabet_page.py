"""One page with the whole alphabet: every rainbow letter hollow, in a grid,
with small dotted strokes and arrows to trace, a bubbly title, and cute
letter characters in the bottom corners with a rainbow to color between them.

    python scripts/make_alphabet_page.py --out rainbow-letter-alphabet.pdf
    python scripts/make_alphabet_page.py --case lower --out rainbow-lowercase-alphabet.pdf

The strokes are the same measured paths as the one-letter pages
(letterform.strokes_for), drawn smaller and without number badges: at this
size the badges hid the letters, so the arrows show the direction.
"""

import argparse
import math
import os

import make_rainbow as m
from letterform import strokes_for
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import Color

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pdfmetrics.registerFont(TTFont("Chewy", os.path.join(ROOT, "assets", "fonts", "Chewy-Regular.ttf")))
CHARACTERS = os.path.join(ROOT, "assets", "pictures", "letters")

W, H = m.W, m.H
SIDE = 36
TITLE_Y = H - 75
INSTR_Y = H - 104
GRID_TOP = H - 116
BAND_TOP = 150                    # the characters and the rainbow sit below this
TITLE_SPACE = 3.0                 # extra pt between title letters
BLACK = Color(0, 0, 0)

# Rows are packed by each letter's real width. The row holding the narrow
# I and J takes six letters, so there is no lone letter on a row.
PAGES = {
    "upper": {"title": "Rainbow Letter Alphabet",
              "rows": ["ABCDE", "FGHIJK", "LMNOP", "QRSTU", "VWXYZ"],
              "characters": ("A", "Z")},
    # file names say lower-: Windows doesn't tell a.png from A.png
    "lower": {"title": "Rainbow Lowercase Alphabet",
              "rows": ["abcde", "fghijk", "lmnop", "qrstu", "vwxyz"],
              "characters": ("lower-a", "lower-z")},
}


def bubble_title(c, text, width, y):
    """The title in Chewy, a rounded bubbly font, as a medium black outline
    filled white so it can be colored. Every page uses the font size that
    makes "Rainbow Letter Alphabet" fill `width`, so a longer title (the
    lowercase page's) runs wider instead of coming out smaller; it only
    shrinks if it would pass the page margins. (Puffing it up with a second
    outline was too busy; Poppins with a thick outline looked merely bold.)"""
    def span(t, size):
        return pdfmetrics.stringWidth(t, "Chewy", size) + TITLE_SPACE * (len(t) - 1)
    ref = PAGES["upper"]["title"]
    size = (width - TITLE_SPACE * (len(ref) - 1)) / pdfmetrics.stringWidth(ref, "Chewy", 1.0)
    room = W - 2 * SIDE
    if span(text, size) > room:
        size = (room - TITLE_SPACE * (len(text) - 1)) / pdfmetrics.stringWidth(text, "Chewy", 1.0)
    w = span(text, size)
    x = (W - w) / 2
    t = c.beginText(x, y)
    t.setFont("Chewy", size)
    t.setCharSpace(TITLE_SPACE)
    c.setLineJoin(1)
    c.setLineCap(1)
    c.setLineWidth(2.4)
    t.setStrokeColor(BLACK)
    t.setFillColor(m.WHITE)
    t.setTextRenderMode(2)
    t.textOut(text)
    # Tc and Tr live in the graphics state and outlast this text object:
    # hand both back, or every later line is spaced out or outlined too
    t.setTextRenderMode(0)
    t.setCharSpace(0)
    c.drawText(t)


def rainbow(c, cx, cy, r_in, band, bands):
    c.setStrokeColor(m.SOFT)
    c.setLineWidth(1.0)
    c.setDash([], 0)
    for i in range(bands):
        a, b = r_in + i * band, r_in + (i + 1) * band
        p = c.beginPath()
        p.moveTo(cx + a, cy)
        p.lineTo(cx + b, cy)
        p.arcTo(cx - b, cy - b, cx + b, cy + b, 0, 180)
        p.lineTo(cx - a, cy)
        p.arcTo(cx - a, cy - a, cx + a, cy + a, 180, -180)
        p.close()
        c.drawPath(p, stroke=1, fill=0)


class Sizer:
    """One size for every letter on the page. Capitals share a cap height;
    lowercase letters share one em size and baseline, so x-height letters are
    shorter than tall ones, as on ruled paper."""

    def __init__(self, case, cap):
        self.lower = case == "lower"
        self.size = cap / (m.XH_RATIO if self.lower else m.CAP_RATIO)

    def size_for(self, ch):
        gx0, _, gx1, _ = m.letter_bbox(ch)
        return min(self.size, 100.0 / (gx1 - gx0))   # W and M stay in their cell

    def width(self, ch):
        gx0, _, gx1, _ = m.letter_bbox(ch)
        return (gx1 - gx0) * self.size_for(ch)


def draw_letter(c, ch, cx, base_y, size):
    """Hollow letter on the baseline, its ink centred on cx, with small
    dotted strokes and arrows (no number badges)."""
    gx0, gy0, gx1, gy1 = m.letter_bbox(ch)
    x = cx - (gx0 + gx1) / 2 * size
    c.setStrokeColor(m.LINE)
    c.setLineWidth(1.5)
    c.setLineJoin(1)
    c.setDash([], 0)
    t = c.beginText(x, base_y)
    t.setFont("Poppins-Bold", size)
    t.setTextRenderMode(2 if ch.islower() else 1)   # lowercase: white fill over the guide lines
    t.setStrokeColor(m.LINE)
    t.setFillColor(m.WHITE)
    t.textOut(ch)
    t.setTextRenderMode(0)
    c.drawText(t)

    ox, oy = x + gx0 * size, base_y + gy0 * size
    iw, ih = (gx1 - gx0) * size, (gy1 - gy0) * size
    for kind, data in strokes_for(ch):
        pts = m.stroke_points(kind, data, ox, oy, iw, ih)
        if kind == "dot":                           # i, j: a small dot to tap
            c.setFillColor(m.GUIDE)
            c.circle(pts[0][0], pts[0][1], 2.2, stroke=0, fill=1)
            continue
        # End the dots (and put the arrowhead) a little before the stroke's
        # true end: at full length the arrows ran into the letter's outline
        # and into each other where two strokes end together.
        if ARROW["back"]:
            pts = list(reversed(m.trim_start(list(reversed(pts)), ARROW["back"]))) or pts
        c.setStrokeColor(m.GUIDE)
        c.setLineWidth(1.7)
        c.setLineCap(1)
        c.setDash([0.1, 4.6], 0)
        p = c.beginPath()
        p.moveTo(*pts[0])
        for pt in pts[1:]:
            p.lineTo(*pt)
        c.drawPath(p, stroke=1, fill=0)
        c.setDash([], 0)
        draw_arrowhead(c, pts)


# How each stroke's end is marked: "filled" is a solid triangle; "open" is a
# line-only chevron (two short lines), lighter on the page.
# James chose (2026-12-07): filled, a little smaller, backed up about one dot.
# Open line chevrons were hard to spot on the small lowercase letters.
ARROW = {"style": "filled", "head": 5.5, "spread": 0.45, "width": 1.4,
         "back": 5.0}       # pt the stroke stops short of its end


def draw_arrowhead(c, pts):
    (ax, ay), (bx, by) = pts[-1], m.point_back(pts, 6)
    ang = math.atan2(ay - by, ax - bx)
    head, spread = ARROW["head"], ARROW["spread"]
    left = (ax - head * math.cos(ang - spread), ay - head * math.sin(ang - spread))
    right = (ax - head * math.cos(ang + spread), ay - head * math.sin(ang + spread))
    a = c.beginPath()
    a.moveTo(*left)
    a.lineTo(ax, ay)
    a.lineTo(*right)
    if ARROW["style"] == "filled":
        a.close()
        c.setFillColor(m.GUIDE)
        c.drawPath(a, stroke=0, fill=1)
    else:
        c.setStrokeColor(m.GUIDE)
        c.setLineWidth(ARROW["width"])
        c.setLineCap(1)
        c.setLineJoin(1)
        c.drawPath(a, stroke=1, fill=0)


def guide_lines(c, base_y, size):
    """Lowercase rows sit on handwriting lines: a top line, a dashed middle
    line and a baseline, as on the one-letter lowercase pages."""
    c.setStrokeColor(m.RULE)
    c.setLineWidth(1.0)
    for level, dash in ((m.ASC_RATIO, []), (m.XH_RATIO, [5, 4]), (0.0, [])):
        c.setDash(dash, 0)
        y = base_y + level * size
        c.line(SIDE - 8, y, W - SIDE + 8, y)
    c.setDash([], 0)


def draw_black_image(c, path, cx, cy, w, h):
    """A Canva line drawing in true black: near-white made pure white (Canva's
    off-white printed as a grey box), the empty margin trimmed, then fitted
    into w x h around (cx, cy)."""
    from PIL import Image
    from reportlab.lib.utils import ImageReader
    grey = Image.open(path).convert("L").point(lambda v: 255 if v > 225 else v)
    ink = grey.point(lambda v: 255 if v < 200 else 0).getbbox()
    if ink:
        grey = grey.crop((max(0, ink[0] - 6), max(0, ink[1] - 6),
                          min(grey.width, ink[2] + 6), min(grey.height, ink[3] + 6)))
    s = min(w / grey.width, h / grey.height)
    dw, dh = grey.width * s, grey.height * s
    # Store it at 300 dpi for its printed size, as one grey channel: the
    # full 1600 px RGB Canva file made the two-page PDF 2.2 MB, more than the
    # home printer could handle. (Lines stay smooth: grey keeps the edges.)
    px = (max(1, round(dw / 72 * PRINT_DPI)), max(1, round(dh / 72 * PRINT_DPI)))
    if px[0] < grey.width:
        grey = grey.resize(px, Image.LANCZOS)
    c.drawImage(ImageReader(grey), cx - dw / 2, cy - dh / 2, dw, dh)


PRINT_DPI = 300


def draw_page(c, case):
    spec = PAGES[case]
    sizer = Sizer(case, 66.0 if case == "upper" else 50.0)
    m.text_at(c, W - 200, H - 34, "Name:", "Poppins", 12, m.INK)
    c.setStrokeColor(m.INK)
    c.setLineWidth(1)
    c.line(W - 160, H - 37, W - SIDE, H - 37)
    bubble_title(c, spec["title"], 470, TITLE_Y)
    m.centered(c, "Trace each letter, following the arrows. Use a new color each time.",
               "Poppins", 11.5, INSTR_Y, m.SOFT)

    rows = spec["rows"]
    rh = (GRID_TOP - BAND_TOP) / len(rows)
    span = W - 2 * SIDE
    for r, row in enumerate(rows):
        widths = [sizer.width(ch) for ch in row]
        gap = (span - sum(widths)) / len(row)
        top = GRID_TOP - r * rh
        if sizer.lower:
            # room above the x-height for tall letters, below for g j p q y
            # (no handwriting guide lines on this page: James preferred it
            # clean; guide_lines() is kept for a lined version)
            base = top - rh + (rh - (m.LOWER_TOP - m.LOWER_BOTTOM) * sizer.size) / 2 \
                - m.LOWER_BOTTOM * sizer.size
        else:
            base = top - rh + 0.5 * (rh - m.CAP_RATIO * sizer.size) + 3
        x = SIDE + gap / 2
        for ch, w in zip(row, widths):
            draw_letter(c, ch, x + w / 2, base, sizer.size_for(ch))
            x += w + gap

    # bottom band: the two characters, with a rainbow and cloud to color
    band_mid = (BAND_TOP + 20) / 2 + 4
    for name, cx in zip(spec["characters"], (SIDE + 62, W - SIDE - 62)):
        path = os.path.join(CHARACTERS, f"{name}.png")
        if os.path.exists(path):
            draw_black_image(c, path, cx, band_mid, 128, BAND_TOP - 24)
        else:
            print(f"  no character picture yet: {path}")
    # the cartoon rainbow (Canva, same outline style as the characters);
    # the plain drawn rainbow and cloud only if that picture is missing
    picture = os.path.join(ROOT, "assets", "pictures", "rainbow.png")
    if os.path.exists(picture):
        draw_black_image(c, picture, W / 2, band_mid, 250, BAND_TOP - 30)
    else:
        rx, ry = W / 2 + 14, 36
        rainbow(c, rx, ry, 30, 11, 6)
        m.draw_cloud(c, rx - 63, ry - 10, 104)
    c.showPage()


def make_pdf(cases, out):
    """One PDF with a page per case, in order: ["upper", "lower"] makes the
    two-page sheet that prints front and back."""
    c = canvas.Canvas(out, pagesize=m.LETTER)
    c.setTitle(" / ".join(PAGES[k]["title"] for k in cases))
    for case in cases:
        draw_page(c, case)
    c.save()
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", choices=sorted(PAGES) + ["both"], default="upper",
                    help="both: capitals on page 1, lowercase on page 2 (prints front and back)")
    ap.add_argument("--out", default="rainbow-letter-alphabet.pdf")
    args = ap.parse_args()
    make_pdf(["upper", "lower"] if args.case == "both" else [args.case], args.out)
