#!/usr/bin/env python3
"""Esoteric / Kabbalah library and reference pages.

    symbols/manuscript_esoteric.svg        "Manuscript – Esoteric"   (symbol_items)
    templates/manuscript_16_kabbalah_correspondences_1.svg   the 22 letters: mothers, doubles, simples
    templates/manuscript_16_kabbalah_correspondences_2.svg   the Tree of Life and the ten sephiroth

All glyphs (planets, zodiac, Hebrew letters on the Tree) are converted to outlines with fontTools, so the
pieces render without any font installed. Only the generic # placeholders and the template text stay text.

Attribution tradition (stated on the pages as well):
  * classes of letters (3 mothers / 7 doubles / 12 simples): Sefer Yetzirah
  * planets of the 7 doubles: BOTH orders shown. SY = Sefer Yetzirah ch. 4 (Gra version, as in the Kalisch
    translation); GD = Golden Dawn. They disagree on every letter.
  * zodiac of the 12 simples: Sefer Yetzirah / Golden Dawn (the Thoth tradition swaps He and Tsadi)
  * Tree of Life layout, path numbers 11-32 and planets of the sephiroth: Golden Dawn / Kircher layout
"""
from __future__ import annotations

import math
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

import make_toolkit_numerals as nm
import toolkit_lib as t
from toolkit_lib import U, fmt, esc

PT = t.PT
X0, X1, CW, Y0, YB = nm.X0, nm.X1, nm.CW, nm.Y0, nm.P.Y_BOTTOM
FONT_DIR = Path("/usr/share/fonts/truetype/noto")
INK = t.C_TITLE
EDIT = "drop, Shift+Alt+D to unlink, then edit text"

# ---------------------------------------------------------------------------
# Glyph outlines
# ---------------------------------------------------------------------------
_fonts = {}
FILES = {"sym": "NotoSansSymbols-Regular.ttf", "sym2": "NotoSansSymbols2-Regular.ttf",
         "he": "NotoSerifHebrew-Regular.ttf"}


def _font(key):
    if key not in _fonts:
        f = TTFont(FONT_DIR / FILES[key])
        _fonts[key] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _fonts[key]


def glyph_d(ch, cx, cy, em, key=None):
    """SVG path data for character ch, centred (by ink box) on (cx, cy), em-size in px."""
    keys = [key] if key else ["sym", "sym2"]
    for k in keys:
        f, gs, cm, upem = _font(k)
        if ord(ch) in cm:
            name = cm[ord(ch)]
            bp = BoundsPen(gs)
            gs[name].draw(bp)
            x0, y0, x1, y1 = bp.bounds
            s = em / upem
            tx = cx - s * (x0 + x1) / 2
            ty = cy + s * (y0 + y1) / 2
            pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}")
            gs[name].draw(TransformPen(pen, (s, 0, 0, -s, tx, ty)))
            return pen.getCommands(), (s * (x1 - x0), s * (y1 - y0))
    raise KeyError(f"no glyph for U+{ord(ch):04X}")


def glyph_path(ch, cx, cy, em, key=None, fill=None, cls=False):
    d, (w, h) = glyph_d(ch, cx, cy, em, key)
    st = f' style="fill:{fill}"' if fill else ""
    c = ' class="ms-glyph"' if cls else ""
    return f'<path{c} d="{d}"{st} />'


PLANETS = [("sun", "☉", "Sun"), ("moon", "☽", "Moon"), ("mercury", "☿", "Mercury"), ("venus", "♀", "Venus"),
           ("mars", "♂", "Mars"), ("jupiter", "♃", "Jupiter"), ("saturn", "♄", "Saturn")]
MODERN = [("uranus", "♅", "Uranus"), ("neptune", "♆", "Neptune"), ("pluto", "♇", "Pluto")]
NODES = [("north-node", "☊", "North Node (ascending)"), ("south-node", "☋", "South Node (descending)")]
ZODIAC = [("aries", "♈", "Aries"), ("taurus", "♉", "Taurus"), ("gemini", "♊", "Gemini"), ("cancer", "♋", "Cancer"),
          ("leo", "♌", "Leo"), ("virgo", "♍", "Virgo"), ("libra", "♎", "Libra"), ("scorpio", "♏", "Scorpio"),
          ("sagittarius", "♐", "Sagittarius"), ("capricorn", "♑", "Capricorn"), ("aquarius", "♒", "Aquarius"),
          ("pisces", "♓", "Pisces")]
SYM = {k: ch for k, ch, _n in PLANETS + MODERN + NODES + ZODIAC}
SYM["earth"] = "♁"

BOX = 1.5 * U           # every single symbol sits in a 1.5-square box
EM = 36.0               # glyph em size inside the box


def stroke_style(sw=1.6, fill="none", dash=None):
    s = f"fill:{fill};stroke:{INK};stroke-width:{fmt(sw)};stroke-linecap:round;stroke-linejoin:round"
    return s + (f";stroke-dasharray:{dash}" if dash else "")


def P(d, **kw):
    return f'<path d="{d}" style="{stroke_style(**kw)}" />'


def C(cx, cy, r, **kw):
    return f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" style="{stroke_style(**kw)}" />'


def L(x1, y1, x2, y2, **kw):
    return P(f"M {fmt(x1)} {fmt(y1)} L {fmt(x2)} {fmt(y2)}", **kw)


# ---------------------------------------------------------------------------
# Elements and alchemical principles (drawn, so stroke width stays editable)
# ---------------------------------------------------------------------------
def tri_up(cx, cy, w=36, h=31):
    return [(cx, cy - h / 2), (cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2)]


def tri_down(cx, cy, w=36, h=31):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx, cy + h / 2)]


def poly(pts):
    return P("M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z")


def element_items():
    c = BOX / 2
    out = []
    pts = tri_up(c, c)
    out.append(("eso-fire", "Element · Fire", "Alchemical triangle, apex up: Fire (hot and dry).", [poly(pts)]))
    pts = tri_down(c, c)
    out.append(("eso-water", "Element · Water", "Alchemical triangle, apex down: Water (cold and wet).", [poly(pts)]))
    pts = tri_up(c, c)
    y = c + 2.5   # bar at 0.58 of the height from the apex
    hw = 18 * (y - pts[0][1]) / 31
    out.append(("eso-air", "Element · Air", "Triangle apex up with a bar across it: Air (hot and wet).",
                [poly(pts), L(c - hw - 3, y, c + hw + 3, y)]))
    pts = tri_down(c, c)
    y = c - 2.5
    hw = 18 * (pts[2][1] - y) / 31
    out.append(("eso-earth", "Element · Earth", "Triangle apex down with a bar across it: Earth (cold and dry).",
                [poly(pts), L(c - hw - 3, y, c + hw + 3, y)]))
    r = 17
    spokes = [L(c + r * math.cos(math.radians(a)), c - r * math.sin(math.radians(a)),
                c - r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a)), sw=1.3) for a in (0, 45, 90, 135)]
    out.append(("eso-spirit", "Element · Spirit (eight-spoked wheel)",
                "The Golden Dawn spirit wheel: a circle with eight spokes, the fifth element above the four.",
                [C(c, c, r)] + spokes))
    return out


def principle_items():
    c = BOX / 2
    top = tri_up(c, c - 6, 24, 21)
    sulfur = [poly(top), L(c, c + 4.5, c, c + 20), L(c - 7, c + 13, c + 7, c + 13)]
    salt = [C(c, c, 14), L(c - 14, c, c + 14, c)]
    return [("eso-sulfur", "Principle · Sulfur", "Alchemical sulfur: a triangle on a cross (the soul). Mercury, the spirit, "
             "is the planet sign ☿ in this library.", sulfur),
            ("eso-salt", "Principle · Salt", "Alchemical salt: a circle cut by a horizontal line (the body).", salt)]


def cross_item():
    c = BOX / 2
    return ("eso-circled-cross", "Circled cross (Earth, sun cross)", "A circle with a cross: the sun cross, "
            "also the sign for Earth and for the four quarters.",
            [C(c, c, 17), L(c - 17, c, c + 17, c), L(c, c - 17, c, c + 17)])


def glyph_item(key, ch, name, kind):
    d, _wh = glyph_d(ch, BOX / 2, BOX / 2, EM)
    return (f"eso-{key}", f"{kind} · {name}", f"{kind}: {name} ({ch}) as an outline path, no font needed. "
            f"Drop it and set Fill on the clone.", BOX, BOX, [f'<path d="{d}" />'])


# ---------------------------------------------------------------------------
# Tree of Life (Kircher / Golden Dawn layout)
# ---------------------------------------------------------------------------
SEPH = [  # number, name, hebrew, english, x, y (units), pillar, planet key, planet name
    (1, "Kether", "כתר", "Crown", 0.0, 0.0, "Balance", None, "Primum Mobile"),
    (2, "Chokmah", "חכמה", "Wisdom", 1.0, 1.0, "Mercy", None, "Zodiac (fixed stars)"),
    (3, "Binah", "בינה", "Understanding", -1.0, 1.0, "Severity", "saturn", "Saturn"),
    (4, "Chesed", "חסד", "Mercy", 1.0, 2.8, "Mercy", "jupiter", "Jupiter"),
    (5, "Geburah", "גבורה", "Strength", -1.0, 2.8, "Severity", "mars", "Mars"),
    (6, "Tiphareth", "תפארת", "Beauty", 0.0, 3.95, "Balance", "sun", "Sun"),
    (7, "Netzach", "נצח", "Victory", 1.0, 5.1, "Mercy", "venus", "Venus"),
    (8, "Hod", "הוד", "Splendor", -1.0, 5.1, "Severity", "mercury", "Mercury"),
    (9, "Yesod", "יסוד", "Foundation", 0.0, 6.35, "Balance", "moon", "Moon"),
    (10, "Malkuth", "מלכות", "Kingdom", 0.0, 7.85, "Balance", "earth", "Earth (the four elements)"),
]
DAATH = ("Daath", "דעת", "Knowledge", 0.0, 1.9)
# path number, hebrew letter, name, from sephirah, to sephirah (Golden Dawn paths 11-32)
PATHS = [(11, "א", "Aleph", 1, 2), (12, "ב", "Bet", 1, 3), (13, "ג", "Gimel", 1, 6), (14, "ד", "Dalet", 2, 3),
         (15, "ה", "He", 2, 6), (16, "ו", "Vav", 2, 4), (17, "ז", "Zayin", 3, 6), (18, "ח", "Chet", 3, 5),
         (19, "ט", "Tet", 4, 5), (20, "י", "Yod", 4, 6), (21, "כ", "Kaf", 4, 7), (22, "ל", "Lamed", 5, 6),
         (23, "מ", "Mem", 5, 8), (24, "נ", "Nun", 6, 7), (25, "ס", "Samekh", 6, 9), (26, "ע", "Ayin", 6, 8),
         (27, "פ", "Pe", 7, 8), (28, "צ", "Tsadi", 7, 9), (29, "ק", "Qof", 7, 10), (30, "ר", "Resh", 8, 9),
         (31, "ש", "Shin", 8, 10), (32, "ת", "Tav", 9, 10)]
LABEL_AT = {13: (0.0, 3.35 - 0.0)}   # Gimel runs through Daath: park its letter between Chesed-Geburah and Tiphareth
LABEL_AT = {13: (0.0, 0.55), 25: (0.0, 5.62)}   # Gimel and Samekh sit off the crossings with Daleth / Pe


def tree_geometry(u, ox, oy):
    r = 0.42 * u
    pos = {n: (ox + x * u, oy + y * u) for n, _nm, _h, _e, x, y, *_ in SEPH}
    return r, pos


def tree_bits(u, ox, oy, *, hashes=False, letters=False, numbers=False, planets=False, cls=False):
    """Draw the tree with sephirah 1 at (ox, oy). Returns svg bits."""
    r, pos = tree_geometry(u, ox, oy)
    bits = []
    for num, _l, _n, a, b in PATHS:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        bits.append(L(x1 + ux * r, y1 + uy * r, x2 - ux * r, y2 - uy * r, sw=1.0))
    dx, dy = ox + DAATH[3] * u, oy + DAATH[4] * u
    bits.append(C(dx, dy, 0.34 * u, sw=1.2, dash="4 3"))
    for n, _nm, _h, _e, *_ in SEPH:
        x, y = pos[n]
        bits.append(C(x, y, r))
        if hashes:
            bits.append(t.text(x, y + 0.14 * u, "#", size=0.42 * u, fill=INK, weight="700", anchor="middle"))
        if numbers:
            bits.append(t.text(x, y - 0.04 * u, str(n), size=0.3 * u, fill=INK, weight="700", anchor="middle"))
    if hashes:
        bits.append(t.text(dx, dy + 0.1 * u, "#", size=0.3 * u, fill=INK, weight="700", anchor="middle"))
    if planets:
        for n, _nm, _h, _e, _x, _y, _p, pk, _pn in SEPH:
            if pk:
                x, y = pos[n]
                bits.append(glyph_path(SYM[pk], x, y + 0.17 * u, 0.3 * u * 1.0, fill=INK))
    if letters:
        for num, heb, _nm, a, b in PATHS:
            if num in LABEL_AT:
                mx, my = ox + LABEL_AT[num][0] * u, oy + LABEL_AT[num][1] * u
            else:
                mx, my = (pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2
            bits.append(f'<circle cx="{fmt(mx)}" cy="{fmt(my)}" r="{fmt(0.2 * u)}" '
                        f'style="fill:#ffffff;stroke:{INK};stroke-width:0.8" />')
            d, _wh = glyph_d(heb, mx, my, 0.36 * u, "he")
            bits.append(f'<path d="{d}"{" class=\"ms-glyph\"" if cls else ""} style="fill:{INK}" />')
    return bits


def tree_item(sid, title, desc, **kw):
    u = 56.0
    pad = 6.0
    r = 0.42 * u
    w = 2 * u + 2 * r + 2 * pad
    h = 7.85 * u + 2 * r + 2 * pad
    bits = tree_bits(u, pad + r + u, pad + r, **kw)
    return (sid, title, desc, w, h, bits)


def tree_items():
    out = [
        tree_item("eso-tree-skeleton", "Tree of Life · skeleton",
                  "Ten sephiroth circles, the dashed Daath circle and the 22 paths in the Kircher / Golden Dawn layout "
                  "(Pillar of Mercy on the right). No text."),
        tree_item("eso-tree-editable", f"Tree of Life · editable # · {EDIT}",
                  "The same tree with a generic # in each of the ten sephiroth and in Daath. Drop it, press Shift+Alt+D "
                  "to unlink, then type a number or a name over each # with the Text tool (T).", hashes=True),
        tree_item("eso-tree-letters", "Tree of Life · Hebrew letters on the 22 paths",
                  "Reference tree with the 22 Hebrew letters on the paths in the Golden Dawn order (Aleph on the "
                  "Kether-Chokmah path 11 down to Tav on path 32; Tsadi on path 28 and He on path 15). Letters are outlines.",
                  letters=True),
    ]
    c = BOX / 2
    out.append(("eso-sephirah", f"Sephirah circle · # · {EDIT}", "A single sephirah circle with a generic # placeholder.",
                BOX, BOX, [C(c, c, 20), t.text(c, c + 7, "#", size=20, fill=INK, weight="700", anchor="middle")]))
    out.append(("eso-path-disc", f"Path letter disc · # · {EDIT}",
                "A small white disc with a # for the letter on a path. Place it on a line, unlink, edit.",
                BOX, BOX, [f'<circle cx="{fmt(c)}" cy="{fmt(c)}" r="12" style="fill:#ffffff;stroke:{INK};stroke-width:0.9" />',
                           t.text(c, c + 5, "#", size=14, fill=INK, weight="700", anchor="middle")]))
    return out


def symbol_items():
    items = []
    for key, ch, name in PLANETS:
        items.append(glyph_item(key, ch, name, "Planet"))
    for key, ch, name in MODERN:
        items.append(glyph_item(key, ch, name, "Modern planet"))
    for key, ch, name in NODES:
        items.append(glyph_item(key, ch, name, "Lunar node"))
    for key, ch, name in ZODIAC:
        items.append(glyph_item(key, ch, name, "Zodiac"))
    for sid, title, desc, bits in element_items() + principle_items() + [cross_item()]:
        items.append((sid, title, desc, BOX, BOX, bits))
    items += tree_items()
    return items


DESCRIPTION = ("Esoteric pieces for teaching Kabbalah and the Western tradition: the seven classical planets, the "
               "modern planets and lunar nodes, the twelve zodiac signs (all as outlines, no font needed), the four "
               "alchemical elements with Spirit, sulfur and salt, a circled cross, and the Tree of Life (skeleton, "
               "editable # version, and Hebrew letters on the paths) with a single sephirah and a path disc.")

# ===========================================================================
# Template pages
# ===========================================================================
Lbl = nm.rich_text


def doc(name, title, desc, layers, short):
    return t.svg_doc(w=t.PAGE_W, h=t.PAGE_H, title=title, desc=desc, layers=layers,
                     template=(name, short, "manuscript teaching worksheet kabbalah hebrew letters tree of life"))


def wrap(s, size, width, family="ui"):
    from make_toolkit_translit import adv
    out, cur = [], ""
    for w in s.split():
        trial = (cur + " " + w).strip()
        if adv(family, trial) * size <= width or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


MOTHERS = [("א", "Aleph", 1, "Air", "air", 11), ("מ", "Mem", 40, "Water", "water", 23), ("ש", "Shin", 300, "Fire", "fire", 31)]
DOUBLES = [("ב", "Bet", 2, "moon", "mercury", 12), ("ג", "Gimel", 3, "mars", "moon", 13),
           ("ד", "Dalet", 4, "sun", "venus", 14), ("כ", "Kaf", 20, "venus", "jupiter", 21),
           ("פ", "Pe", 80, "mercury", "mars", 27), ("ר", "Resh", 200, "saturn", "sun", 30),
           ("ת", "Tav", 400, "jupiter", "saturn", 32)]
SIMPLES = [("ה", "He", 5, "aries", "Nisan", 15), ("ו", "Vav", 6, "taurus", "Iyar", 16),
           ("ז", "Zayin", 7, "gemini", "Sivan", 17), ("ח", "Chet", 8, "cancer", "Tammuz", 18),
           ("ט", "Tet", 9, "leo", "Av", 19), ("י", "Yod", 10, "virgo", "Elul", 20),
           ("ל", "Lamed", 30, "libra", "Tishrei", 22), ("נ", "Nun", 50, "scorpio", "Cheshvan", 24),
           ("ס", "Samekh", 60, "sagittarius", "Kislev", 25), ("ע", "Ayin", 70, "capricorn", "Tevet", 26),
           ("צ", "Tsadi", 90, "aquarius", "Shevat", 28), ("ק", "Qof", 100, "pisces", "Adar", 29)]
NAMES = {k: n for k, _c, n in PLANETS + ZODIAC}
NAMES["air"], NAMES["water"], NAMES["fire"] = "Air", "Water", "Fire"
CARD_H = 3 * U
BAND = 13.0


class Page:
    def __init__(self):
        self.cells, self.tints, self.marks, self.text, self.notes = [], [], [], [], []

    def layers(self):
        return [("layer-tints", "Bands", self.tints), ("layer-cells", "Cards & cells", self.cells),
                ("layer-glyphs", "Letters & symbols", self.marks), ("layer-labels", "Labels", self.text),
                ("layer-notes", "Notes", self.notes)]


def band(pg, y, title, right=None):
    pg.tints.append(t.rect(X0, y, CW, BAND, fill=t.C_HEAD_GROUP, stroke=t.C_BORDER, sw=0.5 * PT))
    pg.notes.append(t.text(X0 + 8, y + 9.4, title, size=6.4 * PT, fill=t.C_TITLE, weight="700", spacing=0.7))
    if right:
        pg.notes.append(t.text(X1 - 8, y + 9.4, right, size=6.2 * PT, fill=t.C_LABEL, anchor="end"))
    return y + BAND


def sym_key(key):
    if key in ("air", "water", "fire"):
        return None
    return SYM[key]


def element_mark(key, cx, cy, s=15):
    k = s / 36.0
    hw, h = 18 * k, 31 * k
    if key == "fire":
        pts = [(cx, cy - h / 2), (cx - hw, cy + h / 2), (cx + hw, cy + h / 2)]
    elif key == "water":
        pts = [(cx - hw, cy - h / 2), (cx + hw, cy - h / 2), (cx, cy + h / 2)]
    elif key == "air":
        pts = [(cx, cy - h / 2), (cx - hw, cy + h / 2), (cx + hw, cy + h / 2)]
    else:
        pts = [(cx - hw, cy - h / 2), (cx + hw, cy - h / 2), (cx, cy + h / 2)]
    out = [f'<path class="ms-glyph" d="M {" L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts)} Z" '
           f'style="fill:none;stroke:{INK};stroke-width:1.2;stroke-linejoin:round" />']
    return out


def mark(pg, key, cx, cy, em=15):
    if key in ("air", "water", "fire"):
        pg.marks += element_mark(key, cx, cy, em)
    else:
        pg.marks.append(glyph_path(SYM[key], cx, cy, em, fill=INK, cls=True))


def txt(pg, x, y, s, size, fill=t.C_SUB, weight="400", anchor="start"):
    pg.text.append(t.text(x, y, s, size=size * PT, fill=fill, weight=weight, anchor=anchor))


def card(pg, x, y, w, item, lines, fill):
    """One letter card: tall letter cell on the left, text lines on the right."""
    heb, name, val = item[0], item[1], item[2]
    cw, ch, bits, _b = t.tall_cells(1, merged=False)
    pg.cells.append(t.rect(x, y, w, CARD_H, fill=fill, stroke=t.C_BORDER, sw=0.6 * PT, extra=t.CELL_ATTR))
    pg.cells.append(t.group(x, y, bits))
    pg.marks.append(nm.num_text(heb, x + cw / 2, y, "hebrew", box_w=cw, mode="model", scale=1.0))
    tx = x + cw + 7
    txt(pg, tx, y + 13, name, 8.6, t.C_TITLE, "700")
    txt(pg, x + w - 5, y + 13, str(val), 7, t.C_LABEL, anchor="end")
    for i, (kind, a, b) in enumerate(lines):
        ly = y + 31 + i * 19
        if kind == "sym":
            mark(pg, a, tx + 6, ly - 3, 13)
            txt(pg, tx + 17, ly, b, 7.0, t.C_SUB)
        elif kind == "sym2":    # tag + symbol + name
            txt(pg, tx, ly, a[0], 5.8, t.C_GOLD, "700")
            mark(pg, a[1], tx + 21, ly - 3, 13)
            txt(pg, tx + 31, ly, b, 7.0, t.C_SUB)
        else:
            txt(pg, tx, ly, a, 6.4, t.C_LABEL)


def page_letters():
    pg = Page()
    y = Y0
    # mothers
    y = band(pg, y, "THREE MOTHERS · the elements", "Sefer Yetzirah ch. 3")
    cw = CW / 7
    for i, (h, n, v, el, key, path) in enumerate(MOTHERS):
        card(pg, X0 + i * cw, y, cw, (h, n, v), [("sym", key, el), ("t", f"path {path}", None)], t.C_PARCH)
    nx = X0 + 3 * cw + 8
    pg.cells.append(t.rect(nx, y, X1 - nx, CARD_H, fill="#F8FAFC", stroke=t.C_BORDER, sw=0.5 * PT, extra=t.CELL_ATTR))
    howto = ("How to read a card: the tall cell holds the letter (model) and its number; below the name come the "
             "correspondence and the Golden Dawn path number on the Tree of Life (page 2). Mothers = the three elements; "
             "doubles = two sounds each, the seven planets; simples = the twelve signs of the zodiac and the twelve "
             "Hebrew months.")
    for j, ln in enumerate(wrap(howto, 7.0 * PT, X1 - nx - 14)):
        pg.text.append(t.text(nx + 7, y + 13 + j * 10.6, ln, size=7.0 * PT, fill=t.C_SUB))
    y += CARD_H + 10
    # doubles
    y = band(pg, y, "SEVEN DOUBLES · the planets",
             "SY = Sefer Yetzirah ch. 4 (Gra version)    GD = Golden Dawn")
    for i, (h, n, v, sy, gd, path) in enumerate(DOUBLES):
        card(pg, X0 + i * cw, y, cw, (h, n, v),
             [("sym2", ("SY", sy), NAMES[sy]), ("sym2", ("GD", gd), NAMES[gd]), ("t", f"path {path}", None)], C_ROW)
    y += CARD_H + 10
    # simples
    y = band(pg, y, "TWELVE SIMPLES · the zodiac and the months",
             "Sefer Yetzirah ch. 5; same signs in the Golden Dawn")
    cw6 = CW / 6
    for row in range(2):
        for i in range(6):
            h, n, v, sign, month, path = SIMPLES[row * 6 + i]
            card(pg, X0 + i * cw6, y, cw6, (h, n, v), [("sym", sign, NAMES[sign]), ("t", f"month {month}", None),
                                                       ("t", f"path {path}", None)], C_ROW)
        y += CARD_H + (6 if row == 0 else 10)
    # notes
    pg.cells.append(t.rect(X0, y, CW, YB - y, fill="#F8FAFC", stroke=t.C_BORDER, sw=0.5 * PT, extra=t.CELL_ATTR))
    notes = [
        "WHICH TRADITION: the three classes (mothers, doubles, simples) and the signs and months of the simples follow Sefer "
        "Yetzirah, which the Golden Dawn kept. For the seven doubles two planet orders are given because they disagree on every "
        "letter: SY is the per-letter list in Sefer Yetzirah ch. 4 (Gra version: Bet Moon, Gimel Mars, Dalet Sun, Kaf Venus, Pe Mercury, "
        "Resh Saturn, Tav Jupiter); GD is the Golden Dawn / Western Tree of Life attribution (Bet Mercury, Gimel Moon, Dalet Venus, "
        "Kaf Jupiter, Pe Mars, Resh Sun, Tav Saturn). SY 4:7 also lists the planets in the order Saturn, Jupiter, Mars, Sun, Venus, "
        "Mercury, Moon, which is a third ordering.",
        "Path numbers 11 to 32 are the Golden Dawn / Kircher paths. The Thoth (Crowley) tradition swaps He and Tsadi (He = Aquarius, "
        "Tsadi = Aries). Attributions vary by tradition and by teacher: confirm against your own source and edit the text, "
        "it is all live."]
    yy = y + 11
    for n_ in notes:
        for ln in wrap(n_, 7.6 * PT, CW - 16):
            pg.notes.append(t.text(X0 + 8, yy, ln, size=7.6 * PT, fill=t.C_SUB))
            yy += 11.4
        yy += 6
    head_ = nm.page_head("Kabbalah Correspondences · The 22 Letters",
                         "Mothers, doubles and simples  ·  Noto fonts",
                         [("Name", 2.4), ("Date", 1.3), ("Tradition used", 1.6), ("Page", 0.6)], 1, 2)
    layers = [("layer-frame", "Frame & header", head_)] + pg.layers()
    return doc("16_kabbalah_correspondences_1", "Kabbalah Correspondences · The 22 Letters",
               "The 22 Hebrew letters in three classes after Sefer Yetzirah: three mothers (elements), seven doubles "
               "(planets, in both the Sefer Yetzirah and Golden Dawn orders) and twelve simples (zodiac and months).",
               layers, "Kabbalah · letters")


C_ROW = "#FFFFFF"

# --- page 2 ---------------------------------------------------------------
def page_tree():
    pg = Page()
    u = 66.0
    r = 0.42 * u
    ox = X0 + 14 + u + r
    oy = Y0 + r + 4
    pg.marks_tree = tree_bits(u, ox, oy, numbers=True, planets=True, letters=True)
    pg.notes += pg.marks_tree
    # pillar captions
    for x, s in ((ox + u, "PILLAR OF MERCY"), (ox, "BALANCE"), (ox - u, "PILLAR OF SEVERITY")):
        pg.notes.append(t.text(x, oy + 7.85 * u + r + 14, s, size=5.4 * PT, fill=t.C_LABEL, anchor="middle", spacing=0.4))
    # table
    tx0 = X0 + 2 * u + 2 * r + 48
    cols = [("#", 24), ("HEBREW", 92), ("NAME", 84), ("MEANING", 96), ("PLANET / SPHERE (GD)", 168), ("PILLAR", 0)]
    cols[-1] = ("PILLAR", X1 - tx0 - sum(c[1] for c in cols[:-1]))
    xs, x = [], tx0
    for _n, w in cols:
        xs.append((x, w))
        x += w
    hy, hh = Y0, 20
    for (title, w), (cx, _w) in zip(cols, xs):
        pg.tints.append(t.rect(cx, hy, w, hh, fill=t.C_HEAD, stroke=t.C_BORDER, sw=0.5 * PT))
        pg.text.append(t.text(cx + w / 2, hy + 13, title, size=6.6 * PT, fill=t.C_TITLE, weight="700", anchor="middle",
                              spacing=0.4))
    rh = 1.5 * U
    rows = [(n, h, name, eng, pk, pn, pil) for n, name, h, eng, _x, _y, pil, pk, pn in SEPH]
    rows.append(("—", DAATH[1], DAATH[0], DAATH[2], None, "not counted among the ten", "Balance (hidden)"))
    for i, (n, heb, name, eng, pk, pn, pil) in enumerate(rows):
        ry = hy + hh + i * rh
        fill = "#FFFFFF" if i % 2 == 0 else "#F8FAFC"
        for j, ((cx, w)) in enumerate(xs):
            pg.cells.append(t.rect(cx, ry, w, rh, fill=t.C_TINT if j == 0 else fill, stroke=t.C_FAINT, sw=0.5 * PT,
                                   extra=t.CELL_ATTR))
        pg.text.append(t.text(xs[0][0] + xs[0][1] / 2, ry + rh * 0.62, str(n), size=9.5 * PT, fill=t.C_TITLE,
                              weight="700", anchor="middle"))
        hx, hw_ = xs[1]
        pg.marks.append(nm_hebrew(heb, hx + hw_ / 2, ry + rh * 0.68, hw_ * 0.8, 0.62 * rh))
        pg.text.append(t.text(xs[2][0] + 7, ry + rh * 0.62, name, size=8.4 * PT, fill=t.C_TITLE, weight="700"))
        pg.text.append(t.text(xs[3][0] + 7, ry + rh * 0.62, eng, size=7.6 * PT, fill=t.C_SUB))
        px, pw = xs[4]
        if pk:
            mark(pg, pk, px + 16, ry + rh / 2, 17)
            pg.text.append(t.text(px + 32, ry + rh * 0.62, pn, size=7.6 * PT, fill=t.C_SUB))
        else:
            pg.text.append(t.text(px + 7, ry + rh * 0.62, pn, size=7.6 * PT, fill=t.C_SUB))
        pg.text.append(t.text(xs[5][0] + 7, ry + rh * 0.62, pil, size=7.0 * PT, fill=t.C_LABEL))
    ty = hy + hh + len(rows) * rh
    pg.cells.append(t.rect(tx0, hy, X1 - tx0, ty - hy, fill="none", stroke=t.C_OUTER, sw=t.SW_BOX))
    # notes
    ny = ty + 8
    pg.cells.append(t.rect(tx0, ny, X1 - tx0, YB - ny, fill="#F8FAFC", stroke=t.C_BORDER, sw=0.5 * PT, extra=t.CELL_ATTR))
    notes = [
        "WHICH TRADITION: the Kircher / Golden Dawn Tree of Life with the Pillar of Mercy on the right, paths 11 to 32 and the "
        "planets on the sephiroth as taught in the Golden Dawn and the Western tradition. Sefer Yetzirah names the ten sefirot but "
        "does not attach planets to them; Kether takes the Primum Mobile, Chokmah the sphere of the zodiac, and Malkuth the Earth "
        "and the four elements. Daath is the hidden sephirah and is dashed.",
        "Some modern writers place Uranus, Neptune and Pluto on the upper sephiroth; assignments vary, so none are shown. "
        "Letters on the paths use the Golden Dawn order (Heh path 15, Tsadi path 28). Attributions vary by tradition: check your source."]
    yy = ny + 10
    for n_ in notes:
        for ln in wrap(n_, 7.4 * PT, X1 - tx0 - 14):
            pg.notes.append(t.text(tx0 + 7, yy, ln, size=7.4 * PT, fill=t.C_SUB))
            yy += 10.8
        yy += 4
    head_ = nm.page_head("Kabbalah Correspondences · The Tree of Life",
                         "The ten sephiroth, Daath and the 22 paths  ·  Noto fonts",
                         [("Name", 2.4), ("Date", 1.3), ("Tradition used", 1.6), ("Page", 0.6)], 2, 2)
    layers = [("layer-frame", "Frame & header", head_), ("layer-tree", "Tree of Life diagram", pg.notes[:len(pg.marks_tree) + 3])]
    rest_notes = pg.notes[len(pg.marks_tree) + 3:]
    layers += [("layer-tints", "Table header", pg.tints), ("layer-cells", "Table cells", pg.cells),
               ("layer-glyphs", "Hebrew and symbols", pg.marks), ("layer-labels", "Table text", pg.text),
               ("layer-notes", "Notes", rest_notes)]
    return doc("16_kabbalah_correspondences_2", "Kabbalah Correspondences · The Tree of Life",
               "The Tree of Life in the Kircher / Golden Dawn layout with the Hebrew letters on the 22 paths, and a "
               "table of the ten sephiroth (plus Daath) with their Hebrew names, meanings, planets and pillars.",
               layers, "Kabbalah · Tree of Life")


def nm_hebrew(s, cx, base, max_w, max_h):
    """Hebrew word as live text inside its cell: shrink to fit; class ms-glyph for the overflow check."""
    from make_toolkit_translit import adv
    size = max_h
    w = adv("he", s) * size
    if w > max_w:
        size *= max_w / w
    return (f'<text class="ms-glyph" x="{fmt(cx)}" y="{fmt(base)}" text-anchor="middle" font-family="{t.FONT_HEBREW}" '
            f'font-size="{fmt(size)}" fill="{t.C_LETTER}">{esc(s)}</text>')


def all_pages():
    return [("16_kabbalah_correspondences_1", page_letters()), ("16_kabbalah_correspondences_2", page_tree())]


def build(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, svg in all_pages():
        p = out_dir / f"manuscript_{name}.svg"
        p.write_text(svg, encoding="utf-8")
        paths.append(p)
    return paths


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "scratch" / "esoteric"
    print(len(build(out)), "pages ->", out)
