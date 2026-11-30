#!/usr/bin/env python3
"""Transliteration chart pages (15_transliteration_1-3).

  1  by lineage and order : Phoenician -> Hebrew, Greek -> Cyrillic, Latin, Arabic abjad, with the breaks marked
  2  by sound (1/2)       : vowels, stops, fricatives, plus the scheme each column follows
  3  by sound (2/2)       : sibilants, nasals, liquids and glides, gutturals and emphatics, digraphs, diacritics

Every cell is a rectangle (class ms-cell) and every letter is live text, so the sheet stays editable in
Inkscape and passes check_overflow.py.
"""
from __future__ import annotations

import unicodedata
from collections import namedtuple
from pathlib import Path

from fontTools.ttLib import TTFont

import make_toolkit_numerals as nm
import toolkit_lib as t

U = t.U
PT = t.PT
X0, X1, CW, Y0, YB = nm.X0, nm.X1, nm.CW, nm.Y0, nm.P.Y_BOTTOM

FONT_DIR = Path("/usr/share/fonts/truetype/noto")
# kind -> (css font-family, font file)
FONTS = {
    "ui": (t.FONT_UI, FONT_DIR / "NotoSans-Regular.ttf"),
    "se": (t.FONT_SERIF, FONT_DIR / "NotoSerif-Regular.ttf"),
    "he": (t.FONT_HEBREW, FONT_DIR / "NotoSerifHebrew-Regular.ttf"),
    "ar": (t.FONT_ARABIC, FONT_DIR / "NotoNaskhArabic-Regular.ttf"),
    "ph": ("Noto Sans Phoenician, Noto Sans", FONT_DIR / "NotoSansPhoenician-Regular.ttf"),
    "sy": ("Noto Sans Math, Noto Sans", FONT_DIR / "NotoSansMath-Regular.ttf"),   # arrows
}
_cache = {}
GL = ' class="ms-glyph"'


def _font(kind):
    if kind not in _cache:
        f = TTFont(FONTS[kind][1])
        _cache[kind] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _cache[kind]


def adv(kind, s):
    """Advance width of s in em (combining marks add nothing)."""
    cm, hm, upem = _font(kind)
    w = 0.0
    for c in s:
        if unicodedata.category(c).startswith("M"):
            continue
        g = cm.get(ord(c))
        w += hm[g][0] / upem if g else 0.55
    return w


C_BREAK = "#F4E4BE"      # lineage break
C_NONE = "#E5E9EE"       # no counterpart
C_ROW_A, C_ROW_B = "#FFFFFF", "#F8FAFC"
C_WHITE = "#FFFFFF"

Run = namedtuple("Run", "s kind size fill weight gap", defaults=("ui", 9.0, t.C_LETTER, "400", 3.0))


def R(s, kind="ui", size=9.0, fill=t.C_LETTER, weight="400", gap=3.0):
    """size is px for script letters and pt for the Latin 'ui' text."""
    return Run(s, kind, size * PT if kind == "ui" else size, fill, weight, gap)


def _split_arrows(runs):
    """'→' is not in Noto Sans: set it in Noto Sans Math as its own run."""
    out = []
    for r in runs:
        if r.kind != "ui" or " → " not in r.s:
            out.append(r)
            continue
        sp = adv("ui", " ") * r.size
        segs = r.s.split(" → ")
        for i, seg in enumerate(segs):
            out.append(r._replace(s=seg, gap=sp))
            if i < len(segs) - 1:
                out.append(r._replace(s="→", kind="sy", gap=sp))
        out[-1] = out[-1]._replace(gap=r.gap)
    return out


def layout(runs, x, ybase, w, align="center", pad=3.0, glyph=True):
    """Place runs on one baseline inside [x, x+w]; shrink everything to fit."""
    runs = _split_arrows([r for r in runs if r.s])
    if not runs:
        return []
    widths = [adv(r.kind, r.s) * r.size for r in runs]
    gaps = [r.gap for r in runs[:-1]]
    total = sum(widths) + sum(gaps)
    k = min(1.0, (w - 2 * pad) / total) if total else 1.0
    total *= k
    cx = x + (w - total) / 2 if align == "center" else x + pad
    out = []
    for r, wd, i in zip(runs, widths, range(len(runs))):
        size = r.size * k
        out.append(
            f'<text{GL if glyph else ""} x="{t.fmt(cx)}" y="{t.fmt(ybase)}" text-anchor="start" '
            f'font-family="{FONTS[r.kind][0]}" font-size="{t.fmt(size)}" font-weight="{r.weight}" '
            f'fill="{r.fill}">{t.esc(r.s)}</text>')
        cx += wd * k + (r.gap * k if i + 1 < len(runs) else 0)
    return out


def wrap(s, kind, size, width):
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if adv(kind, trial) * size <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def doc(name, title, desc, layers, short):
    return t.svg_doc(w=t.PAGE_W, h=t.PAGE_H, title=title, desc=desc, layers=layers,
                     template=(name, short, "manuscript teaching worksheet transliteration alphabet romanization"))


class Sheet:
    def __init__(self):
        self.tints, self.cells, self.text, self.notes = [], [], [], []

    def layers(self):
        return [("layer-tints", "Header bands", self.tints), ("layer-cells", "Table cells", self.cells),
                ("layer-letters", "Letters & romanization", self.text), ("layer-notes", "Headings & notes", self.notes)]


def head_cell(sh, x, y, w, h, title, sub=None, fill=None, size=6.8):
    sh.tints.append(t.rect(x, y, w, h, fill=fill or t.C_HEAD, stroke=t.C_BORDER, sw=0.5 * PT))
    if sub:
        sh.notes.append(t.text(x + w / 2, y + h * 0.46, title, size=size * PT, fill=t.C_TITLE, weight="700",
                               anchor="middle", spacing=0.4))
        sh.notes.append(t.text(x + w / 2, y + h * 0.82, sub, size=5.9 * PT, fill=t.C_LABEL, anchor="middle"))
    else:
        sh.notes.append(t.text(x + w / 2, y + h * 0.66, title, size=size * PT, fill=t.C_TITLE, weight="700",
                               anchor="middle", spacing=0.4))


def body_cell(sh, x, y, w, h, fill, runs=None, none=False, align="center", base=0.68):
    sh.cells.append(t.rect(x, y, w, h, fill=fill, stroke=t.C_FAINT, sw=0.5 * PT, extra=t.CELL_ATTR))
    if none:
        sh.text += layout([R("—", "ui", 9, t.C_HELPER)], x, y + h * base, w)
    elif runs:
        sh.text += layout(runs, x, y + h * base, w, align)


def head(title, sub, no, pages):
    return nm.page_head(title, sub, [("Name", 2.4), ("Date", 1.3), ("Script studied", 1.6), ("Page", 0.6)], no, pages)


# ===========================================================================
# PAGE 1 · lineage and order
# ===========================================================================
# Phoenician (glyph, name, meaning)
PHO = [("𐤀", "ʾālep", "ox"), ("𐤁", "bēt", "house"), ("𐤂", "gīml", "throw-stick"), ("𐤃", "dālet", "door"),
       ("𐤄", "hē", ""), ("𐤅", "wāw", "hook, peg"), ("𐤆", "zayin", ""), ("𐤇", "ḥēt", ""), ("𐤈", "ṭēt", ""),
       ("𐤉", "yōd", "hand"), ("𐤊", "kāp", "palm"), ("𐤋", "lāmed", "goad"), ("𐤌", "mēm", "water"),
       ("𐤍", "nūn", "fish"), ("𐤎", "samek", ""), ("𐤏", "ʿayin", "eye"), ("𐤐", "pē", "mouth"),
       ("𐤑", "ṣādē", ""), ("𐤒", "qōp", ""), ("𐤓", "rēš", "head"), ("𐤔", "šin", "tooth"), ("𐤕", "tāw", "mark")]

# Hebrew (letter, name, value); the five finals follow as 500-900
HEB = [("א", "alef", 1), ("ב", "bet", 2), ("ג", "gimel", 3), ("ד", "dalet", 4), ("ה", "he", 5), ("ו", "vav", 6),
       ("ז", "zayin", 7), ("ח", "ḥet", 8), ("ט", "tet", 9), ("י", "yod", 10), ("כ", "kaf", 20), ("ל", "lamed", 30),
       ("מ", "mem", 40), ("נ", "nun", 50), ("ס", "samekh", 60), ("ע", "ayin", 70), ("פ", "pe", 80),
       ("צ", "tsadi", 90), ("ק", "qof", 100), ("ר", "resh", 200), ("ש", "shin", 300), ("ת", "tav", 400),
       ("ך", "kaf sofit", 500), ("ם", "mem sofit", 600), ("ן", "nun sofit", 700), ("ף", "pe sofit", 800),
       ("ץ", "tsadi sofit", 900), None]

# Greek: list of (letters, name, value) per row
GRK = [
    [("Αα", "alpha", 1)], [("Ββ", "beta", 2)], [("Γγ", "gamma", 3)], [("Δδ", "delta", 4)], [("Εε", "epsilon", 5)],
    [("Ϝϝ", "digamma", 6), ("Υυ", "upsilon", 400)], [("Ζζ", "zeta", 7)], [("Ηη", "eta", 8)], [("Θθ", "theta", 9)],
    [("Ιι", "iota", 10)], [("Κκ", "kappa", 20)], [("Λλ", "lambda", 30)], [("Μμ", "mu", 40)], [("Νν", "nu", 50)],
    [("Ξξ", "xi", 60)], [("Οο", "omicron", 70)], [("Ππ", "pi", 80)], [("Ϻϻ", "san", None), ("Ϡϡ", "sampi", 900)],
    [("Ϙϙ", "koppa", 90)], [("Ρρ", "rho", 100)], [("Σσς", "sigma", 200)], [("Ττ", "tau", 300)],
    [("Φφ", "phi", 500)], [("Χχ", "chi", 600)], [("Ψψ", "psi", 700)], [("Ωω", "omega", 800)],
    [("Ϡϡ", "sampi", 900)], None]

# Arabic abjad (hawwaz) (letter, name, value)
ARB = [("ا", "alif", 1), ("ب", "bāʾ", 2), ("ج", "jīm", 3), ("د", "dāl", 4), ("ه", "hāʾ", 5), ("و", "wāw", 6),
       ("ز", "zayn", 7), ("ح", "ḥāʾ", 8), ("ط", "ṭāʾ", 9), ("ي", "yāʾ", 10), ("ك", "kāf", 20), ("ل", "lām", 30),
       ("م", "mīm", 40), ("ن", "nūn", 50), ("س", "sīn", 60), ("ع", "ʿayn", 70), ("ف", "fāʾ", 80), ("ص", "ṣād", 90),
       ("ق", "qāf", 100), ("ر", "rāʾ", 200), ("ش", "shīn", 300), ("ت", "tāʾ", 400),
       ("ث", "thāʾ", 500), ("خ", "khāʾ", 600), ("ذ", "dhāl", 700), ("ض", "ḍād", 800), ("ظ", "ẓāʾ", 900),
       ("غ", "ghayn", 1000)]

# Cyrillic letters per row ('‡' = origin debated); None = none
CYR = [["А"], ["В", "Б"], ["Г"], ["Д"], ["Е"], ["Ѵ", "У"], ["З"], ["И"], ["Ѳ"], ["І"], ["К"], ["Л"], ["М"], ["Н"],
       ["Ѯ"], ["О"], ["П"], ["Ц‡"], ["Ҁ"], ["Р"], ["С", "Ш‡"], ["Т"], ["Ф"], ["Х"], ["Ѱ"], ["Ѡ"], None, None]
# Latin letters per row
LAT = [["A"], ["B"], ["C", "G"], ["D"], ["E"], ["F", "U", "V", "W", "Y"], ["Z"], ["H"], None, ["I", "J"], ["K"],
       ["L"], ["M"], ["N"], None, ["O"], ["P"], None, ["Q"], ["R"], ["S"], ["T"], None, ["X"], None, None, None, None]
# English: (common, scholarly)
ENG = [("A", "ʾ · a"), ("B  V", "b"), ("G  J", "g · ǧ"), ("D", "d"), ("H  E", "h · e"), ("W  V  U", "w · u"),
       ("Z", "z"), ("CH  H", "ḥ · ē"), ("T  TH", "ṭ · th"), ("Y  I", "y · i"), ("K  KH", "k"), ("L", "l"),
       ("M", "m"), ("N", "n"), ("S  X", "s · x"), ("ʿ  O", "ʿ · o"), ("P  F", "p"), ("TS  S", "ṣ · s"),
       ("Q  K", "q · k"), ("R", "r"), ("SH  S", "š · s"), ("T  TH", "t"), ("PH  F", "ph · f"), ("CH  KH", "ch · ḫ"),
       ("PS  DH", "ps · ḏ"), ("O  D", "ō · ḍ"), ("Z  DH", "ẓ"), ("GH", "ġ")]
IPA = ["ʔ → a", "b → b / v", "ɡ", "d", "h → e", "w → u", "z", "ħ → h / ɛː", "tˤ → tʰ", "j → i", "k", "l", "m", "n",
       "s → ks", "ʕ → o", "p", "sˤ → s", "q → k", "r", "ʃ → s", "t",
       "Gr pʰ · Ar θ", "Gr kʰ · Ar x", "Gr ps · Ar ð", "Gr ɔː · Ar dˤ", "Ar ðˤ", "Ar ɣ"]
NOTE = [
    "BREAK: alef = glottal stop (silent); Greek reused it as vowel A",
    "Greek β later said v; Cyrillic В = v, Б (b) is a Slavic addition",
    "Latin C, then G (C with a bar), both from gamma",
    "straight line: dalet → delta → D",
    "BREAK: hē = h; Greek turned it into the vowel E",
    "BREAK: digamma → F, V, W · upsilon → U, Y, Ѵ · У from ου",
    "zayin → zeta → Z; Cyrillic З",
    "BREAK: ḥēt [ħ] → Greek vowel Η; Latin H kept the h sound",
    "ṭēt → theta; Latin dropped it (writes th); Cyrillic Ѳ fita",
    "yōd → iota → I; Latin J is a late variant of I",
    "kāp → kappa → K; Latin C also says k",
    "lāmed → lambda Λ → L; Cyrillic Л",
    "mēm → mu → M",
    "nūn → nu → N; Cyrillic Н is n (looks like Latin H)",
    "samek → xi Ξ [ks]; no Latin match (Latin X comes from chi)",
    "BREAK: ʿayin [ʕ] had no Greek sound, so Ο became a vowel",
    "pē → pi → P; Cyrillic П",
    "ṣādē → archaic san → sampi; Latin lost it; Ц origin debated",
    "BREAK: qōp → koppa (only the number 90) → Latin Q",
    "rēš → rho → R; Cyrillic Р is r (looks like Latin P)",
    "šin → sigma Σ → S; Cyrillic С (lunate sigma); Ш debated",
    "tāw → tau → T; Hebrew tav = 400, Greek tau = 300",
    "Greek addition Φ (ph); Arabic thāʾ 500; Hebrew final kaf 500",
    "Greek addition Χ chi; Latin X is its western form (= ks)",
    "Greek addition Ψ (ps); Cyrillic Ѱ; Arabic dhāl 700",
    "Greek addition Ω (long o); Latin W is double V, not Ω",
    "Greek sampi 900 (see ṣādē row); Arabic ẓāʾ; Hebrew final tsadi",
    "Arabic only: ghayn 1000 (six letters added after tāʾ)",
]
# per-row tint flags: columns that BREAK the lineage (gold) or have NO counterpart (grey)
BRK = {0: "gr ipa", 1: "cy", 4: "gr ipa", 5: "gr cy la ipa", 7: "gr cy ipa", 15: "gr ipa", 17: "gr", 18: "gr cy ipa"}
NON = {8: "la", 14: "la", 17: "la", 22: "la", 24: "la cy", 25: "la", 26: "cy la", 27: "he gr cy la"}
# the 22 original positions, then six post-tāw rows
SPLIT_AFTER = 22


def lineage_page():
    sh = Sheet()
    cols = [("idx", "", "", 20), ("ph", "PHOENICIAN", "glyph · name · meaning", 108),
            ("he", "HEBREW", "letter · name · value", 90), ("ar", "ARABIC", "letter · name · value", 90),
            ("gr", "GREEK", "upper + lower · name · value", 146), ("cy", "CYRILLIC", "", 56), ("la", "LATIN", "", 66),
            ("en", "ENGLISH", "common · scholarly", 74), ("ipa", "IPA", "Semitic to Greek", 76)]
    used = sum(c[3] for c in cols)
    cols.append(("note", "LINEAGE NOTE", "what changed on the way", CW - used))
    xs, x = {}, X0
    for k, _, _, w in cols:
        xs[k] = (x, w)
        x += w
    # tier 1: group bands with arrows
    gy, gh = Y0, 13
    groups = [("SEMITIC · abjad order", ["idx", "ph", "he", "ar"]), ("GREEK, CYRILLIC and LATIN", ["gr", "cy", "la"]),
              ("SOUND", ["en", "ipa"]), ("", ["note"])]
    for label, ks in groups:
        gx, gw = xs[ks[0]][0], sum(xs[k][1] for k in ks)
        sh.tints.append(t.rect(gx, gy, gw, gh, fill=t.C_HEAD_GROUP, stroke=t.C_BORDER, sw=0.5 * PT))
        if label:
            sh.notes.append(t.text(gx + gw / 2, gy + 9.4, label, size=6.2 * PT, fill=t.C_TITLE, weight="700",
                                   anchor="middle", spacing=0.6))
    # the Arabic column shares the Semitic band
    ty, th = gy + gh, 21
    for k, title, sub, w in cols:
        cx, cw = xs[k]
        if k == "idx":
            head_cell(sh, cx, ty, cw, th, "#")
        else:
            head_cell(sh, cx, ty, cw, th, title, sub or None)
    y = ty + th
    n_rows = len(PHO) + 6
    rh = (YB - 30 - y) / n_rows
    for i in range(n_rows):
        ry = y + i * rh
        base = C_ROW_A if i % 2 == 0 else C_ROW_B
        brk = set(BRK.get(i, "").split())
        non = set(NON.get(i, "").split())

        def fillof(k):
            return C_NONE if k in non else (C_BREAK if k in brk else base)

        # idx
        body_cell(sh, xs["idx"][0], ry, xs["idx"][1], rh, t.C_TINT,
                  [R(str(i + 1) if i < 22 else "+", "ui", 7.5, t.C_SUB, "700")])
        # phoenician
        if i < 22:
            g, nme, mean = PHO[i]
            runs = [R(g, "ph", 13, t.C_LETTER, gap=4), R(nme, "ui", 8.2, t.C_TITLE, "700", gap=4),
                    R(mean, "ui", 6.3, t.C_LABEL)]
            body_cell(sh, xs["ph"][0], ry, xs["ph"][1], rh, fillof("ph"), runs)
        else:
            body_cell(sh, xs["ph"][0], ry, xs["ph"][1], rh, C_NONE, none=True)
        # hebrew
        h = HEB[i]
        if h:
            body_cell(sh, xs["he"][0], ry, xs["he"][1], rh, fillof("he"),
                      [R(h[0], "he", 13, gap=4), R(h[1], "ui", 6.8, t.C_SUB, gap=3), R(str(h[2]), "ui", 6.0, t.C_LABEL)])
        else:
            body_cell(sh, xs["he"][0], ry, xs["he"][1], rh, C_NONE, none=True)
        # greek
        g = GRK[i]
        if g:
            runs = []
            for j, (lt, nme, val) in enumerate(g):
                runs.append(R(lt, "se", 12, gap=3 if j == 0 else 3))
                runs.append(R(nme, "ui", 6.6, t.C_SUB, gap=2.5))
                runs.append(R("" if val is None else str(val), "ui", 5.8, t.C_LABEL, gap=7))
            body_cell(sh, xs["gr"][0], ry, xs["gr"][1], rh, fillof("gr"), runs)
        else:
            body_cell(sh, xs["gr"][0], ry, xs["gr"][1], rh, C_NONE, none=True)
        # arabic
        a = ARB[i] if i < len(ARB) else None
        body_cell(sh, xs["ar"][0], ry, xs["ar"][1], rh, fillof("ar"),
                  [R(a[0], "ar", 12.5, gap=4), R(a[1], "ui", 6.8, t.C_SUB, gap=3), R(str(a[2]), "ui", 6.0, t.C_LABEL)])
        # cyrillic and latin
        for key, data in (("cy", CYR[i]), ("la", LAT[i])):
            if not data:
                body_cell(sh, xs[key][0], ry, xs[key][1], rh, C_NONE, none=True)
                continue
            runs = []
            for lt in data:
                mark = lt.endswith("‡")
                runs.append(R(lt.rstrip("‡"), "se", 12.5 if lt is data[0] else 11, gap=0.5 if mark else 5))
                if mark:
                    runs.append(R("‡", "ui", 7, t.C_GOLD, "700", gap=5))
            body_cell(sh, xs[key][0], ry, xs[key][1], rh, fillof(key), runs)
        # english
        c, s = ENG[i]
        body_cell(sh, xs["en"][0], ry, xs["en"][1], rh, base,
                  [R(c, "ui", 8, t.C_TITLE, "700", gap=5), R(s, "ui", 6.8, t.C_LABEL)])
        body_cell(sh, xs["ipa"][0], ry, xs["ipa"][1], rh, fillof("ipa"), [R(IPA[i], "ui", 7.8, t.C_TITLE)])
        body_cell(sh, xs["note"][0], ry, xs["note"][1], rh, base, [R(NOTE[i], "ui", 6.5, t.C_SUB)], align="left")
        if i == SPLIT_AFTER - 1:
            sh.notes.append(t.line(X0, ry + rh, X1, ry + rh, stroke=t.C_GOLD, sw=1.4 * PT))
    yb = y + n_rows * rh
    sh.cells.append(t.rect(X0, ty, CW, yb - ty, fill="none", stroke=t.C_OUTER, sw=t.SW_BOX))
    # legend and footnote
    ly = yb + 10
    lx = X0
    for fill, label in ((C_BREAK, "lineage break: the sound or job of the letter changed"),
                        (C_NONE, "— no counterpart in that script"), (None, "‡ origin debated")):
        if fill:
            sh.cells.append(t.rect(lx, ly - 6.5, 12, 8, fill=fill, stroke=t.C_BORDER, sw=0.5 * PT))
            lx += 16
        sh.notes.append(t.text(lx, ly, label, size=6.6 * PT, fill=t.C_SUB))
        lx += adv("ui", label) * 6.6 * PT + 16
    sh.notes.append(t.text(X1, ly, "Letters are aligned by descent; the small number is the traditional value of the letter.",
                           size=6.6 * PT, fill=t.C_LABEL, anchor="end"))
    foot = ("Rows 1–22 follow the Phoenician order; the gold rule starts the Greek additions and Arabic’s extra six letters. "
            "Hebrew ך ם ן ף ץ are the final forms, used as 500–900 in gematria. Meanings are left blank where they are uncertain. "
            "Greek ϝ, ϻ, ϙ are archaic and survive only as numerals; Latin X is the western form of chi. "
            "Cyrillic Ѵ Ѳ Ѯ Ѱ Ѡ Ҁ are archaic Church Slavonic letters. Conventions vary by school and tutor.")
    lines = wrap_mixed(foot, 6.4 * PT, CW * 0.96)
    for j, ln in enumerate(lines):
        sh.notes += layout(ln, X0, ly + 12 + j * 9.4, CW, "left", pad=0, glyph=False)
    head_ = head("Transliteration Chart · Lineage and Order", "Alef = Alpha = Alif = А = A  ·  Noto fonts", 1, 3)
    layers = [("layer-frame", "Frame & header", head_)] + sh.layers()
    return doc("15_transliteration_1", "Transliteration Chart · Lineage and Order",
               "One row per letter position, aligned by descent: Phoenician, Hebrew, Greek, Arabic abjad, Cyrillic, "
               "Latin, with English transliteration, IPA and the places where the lineage breaks.",
               layers, "Transliteration · lineage")


def wrap_mixed(s, size, width, fill=t.C_LABEL):
    """Wrap text into lines of runs: Hebrew/Arabic/Greek/Cyrillic words get their own fonts (size = px)."""
    def kind_of(w):
        for ch in w:
            o = ord(ch)
            if 0x590 <= o <= 0x5FF:
                return "he"
            if 0x600 <= o <= 0x6FF:
                return "ar"
            if 0x370 <= o <= 0x52F or 0x1F00 <= o <= 0x1FFF:
                return "se"
        return "ui"
    lines, cur, curw = [], [], 0.0
    for w in s.split():
        k = kind_of(w)
        sz = size * (1.25 if k in ("he", "ar") else 1.0)
        ww = adv(k, w + " ") * sz
        if curw + ww > width and cur:
            lines.append(cur)
            cur, curw = [], 0.0
        cur.append(Run(w, k, sz, fill, "400", size * 0.28))
        curw += ww
    if cur:
        lines.append(cur)
    return lines


# ===========================================================================
# PAGES 2-3 · by sound
# ===========================================================================
# cell = None or list of (glyph, roman[, grey extra])
S = lambda *a: list(a)
GROUPS = {
    "vowels": [
        ("a", "open vowel", S(("אַ", "a"), ("אָ", "ā")), S(("α", "a")), S(("ـَـ", "a"), ("ا", "ā")), S(("а", "a")), "a"),
        ("e", "mid front, short", S(("אֶ", "e")), S(("ε", "e")), None, S(("е", "e"), ("э", "è")), "e"),
        ("eː", "mid front, long", S(("אֵ", "ē")), S(("η", "ē")), None, None, "ay · ei"),
        ("i", "close front", S(("אִ", "i"), ("אִי", "î")), S(("ι", "i")), S(("ـِـ", "i"), ("ي", "ī")), S(("и", "i")), "i · ee"),
        ("o", "mid back", S(("אֹ", "ō"), ("וֹ", "ô")), S(("ο", "o"), ("ω", "ō")), None, S(("о", "o")), "o"),
        ("u", "close back", S(("אֻ", "u"), ("וּ", "û")), S(("ου", "ou"), ("υ", "y")), S(("ـُـ", "u"), ("و", "ū")),
         S(("у", "u")), "u · oo"),
        ("ə", "reduced vowel", S(("אְ", "ĕ", "ə")), None, None, None, "e · ’"),
    ],
    "stops": [
        ("p", "lips · unvoiced", S(("פּ", "p")), S(("π", "p")), None, S(("п", "p")), "p"),
        ("b", "lips · voiced", S(("בּ", "b")), S(("β", "b")), S(("ب", "b")), S(("б", "b")), "b"),
        ("t", "tongue tip · unvoiced", S(("תּ", "t")), S(("τ", "t")), S(("ت", "t")), S(("т", "t")), "t"),
        ("d", "tongue tip · voiced", S(("דּ", "d")), S(("δ", "d")), S(("د", "d")), S(("д", "d")), "d"),
        ("k", "back of tongue · unvoiced", S(("כּ", "k")), S(("κ", "k")), S(("ك", "k")), S(("к", "k")), "k"),
        ("ɡ", "back of tongue · voiced", S(("גּ", "g")), S(("γ", "g")), None, S(("г", "g")), "g"),
    ],
    "fricatives": [
        ("f", "teeth + lip · unvoiced", S(("פ", "p", "p̄")), S(("φ", "ph")), S(("ف", "f")), S(("ф", "f")), "f · ph"),
        ("v", "teeth + lip · voiced", S(("ב", "b", "ḇ")), None, None, S(("в", "v")), "v"),
        ("θ", "between teeth · unvoiced", S(("ת", "t", "ṯ")), S(("θ", "th")), S(("ث", "ṯ", "th")), None, "th"),
        ("ð", "between teeth · voiced", S(("ד", "d", "ḏ")), None, S(("ذ", "ḏ", "dh")), None, "dh · th"),
        ("x", "back of mouth · unvoiced", S(("כ", "k", "ḵ")), S(("χ", "ch")), S(("خ", "ḫ", "kh")),
         S(("х", "h", "x")), "kh · ch"),
        ("ɣ", "back of mouth · voiced", S(("ג", "g", "ḡ")), None, S(("غ", "ġ", "gh")), None, "gh"),
    ],
    "sibilants": [
        ("s", "hiss", S(("ס", "s"), ("שׂ", "ś")), S(("σ", "s"), ("ς", "s")), S(("س", "s")), S(("с", "s")), "s"),
        ("z", "buzz", S(("ז", "z")), S(("ζ", "z")), S(("ز", "z")), S(("з", "z")), "z"),
        ("ʃ", "sh (ship)", S(("שׁ", "š")), None, S(("ش", "š", "sh")), S(("ш", "š"), ("щ", "ŝ", "šč")), "sh"),
        ("ʒ", "zh (measure)", None, None, None, S(("ж", "ž")), "zh"),
        ("t͡s", "ts (cats)", S(("צ", "ṣ")), None, None, S(("ц", "c")), "ts · tz"),
        ("t͡ʃ", "ch (church)", None, None, None, S(("ч", "č")), "ch"),
        ("d͡ʒ", "j (judge)", None, None, S(("ج", "ǧ", "j")), None, "j"),
    ],
    "nasals": [
        ("m", "lips", S(("מ", "m")), S(("μ", "m")), S(("م", "m")), S(("м", "m")), "m"),
        ("n", "tongue tip", S(("נ", "n")), S(("ν", "n")), S(("ن", "n")), S(("н", "n")), "n"),
    ],
    "liquids": [
        ("l", "side of tongue", S(("ל", "l")), S(("λ", "l")), S(("ل", "l")), S(("л", "l")), "l"),
        ("r", "trill or tap", S(("ר", "r")), S(("ρ", "r"), ("ῥ", "rh")), S(("ر", "r")), S(("р", "r")), "r"),
        ("w", "lips + back", S(("ו", "w")), S(("ϝ", "w", "archaic")), S(("و", "w")), None, "w"),
        ("j", "like English y", S(("י", "y")), None, S(("ي", "y")), S(("й", "j")), "y"),
    ],
    "gutturals": [
        ("h", "breath, glottal", S(("ה", "h")), S(("῾", "h")), S(("ه", "h")), None, "h"),
        ("ʔ", "glottal stop", S(("א", "ʾ")), None, S(("ء", "ʾ")), None, "’"),
        ("ħ", "pharyngeal, breathy", S(("ח", "ḥ")), None, S(("ح", "ḥ")), None, "ch · h"),
        ("ʕ", "pharyngeal, voiced", S(("ע", "ʿ")), None, S(("ع", "ʿ")), None, "’ · ʿ"),
        ("q", "uvular stop, deep k", S(("ק", "q")), S(("ϙ", "q", "archaic")), S(("ق", "q")), None, "q · k"),
        ("tˤ", "emphatic t", S(("ט", "ṭ")), None, S(("ط", "ṭ")), None, "t"),
        ("sˤ", "emphatic s", S(("צ", "ṣ")), None, S(("ص", "ṣ")), None, "s"),
        ("dˤ", "emphatic d", None, None, S(("ض", "ḍ")), None, "d"),
        ("ðˤ", "emphatic dh", None, None, S(("ظ", "ẓ")), None, "z · dh"),
    ],
}
TITLES = {"vowels": "VOWELS", "stops": "STOPS", "fricatives": "FRICATIVES", "sibilants": "SIBILANTS AND AFFRICATES",
          "nasals": "NASALS", "liquids": "LIQUIDS AND GLIDES", "gutturals": "GUTTURALS AND EMPHATICS"}
SCOLS = [("snd", "SOUND", "IPA · where in the mouth", 200),
         ("he", "HEBREW", "SBL general-purpose · grey = academic", 156),
         ("gr", "GREEK", "Classical transliteration", 146),
         ("ar", "ARABIC", "DIN 31635 · grey = ALA-LC", 172),
         ("cy", "CYRILLIC", "ISO 9 · grey = scientific", 160),
         ("en", "ENGLISH", "popular spelling", 0)]
KIND = {"he": "he", "gr": "se", "ar": "ar", "cy": "se"}


def sound_columns():
    used = sum(c[3] for c in SCOLS)
    cols = [(k, a, b, w if w else CW - used) for k, a, b, w in SCOLS]
    xs, x = {}, X0
    for k, _, _, w in cols:
        xs[k] = (x, w)
        x += w
    return cols, xs


def sound_header(sh, cols, xs, y):
    h = 22
    for k, title, sub, w in cols:
        head_cell(sh, xs[k][0], y, w, h, title, sub)
    return y + h


def sound_cell(sh, key, items, x, ry, w, rh, fill):
    if items is None:
        body_cell(sh, x, ry, w, rh, C_NONE, none=True)
        return
    runs = []
    arch = False
    for j, it in enumerate(items):
        g, r = it[0], it[1]
        ex = it[2] if len(it) > 2 else ""
        arch = arch or ex == "archaic"
        runs.append(R(g, KIND[key], 12.5 if key != "ar" else (15 if g.startswith("ـ") else 12), gap=3.5))
        runs.append(R(r, "ui", 8.4, t.C_TITLE, "700", gap=3 if ex else 9))
        if ex:
            runs.append(R(ex, "ui", 6.8, t.C_LABEL if ex != "archaic" else t.C_GOLD, gap=9))
    body_cell(sh, x, ry, w, rh, C_BREAK if arch else fill, runs)


def sound_rows(sh, cols, xs, y, group, rh):
    for i, (ipa, desc, he, gr, ar, cy, en) in enumerate(GROUPS[group]):
        ry = y + i * rh
        base = C_ROW_A if i % 2 == 0 else C_ROW_B
        sx, sw_ = xs["snd"]
        body_cell(sh, sx, ry, sw_, rh, t.C_TINT, None)
        sh.text += layout([R(ipa, "ui", 11, t.C_TITLE, "700")], sx, ry + rh * 0.68, 50, "center")
        sh.text += layout([R(desc, "ui", 6.8, t.C_SUB)], sx + 50, ry + rh * 0.66, sw_ - 50, "left", pad=2)
        for key, items in (("he", he), ("gr", gr), ("ar", ar), ("cy", cy)):
            sound_cell(sh, key, items, xs[key][0], ry, xs[key][1], rh, base)
        body_cell(sh, xs["en"][0], ry, xs["en"][1], rh, base, [R(en, "ui", 8.6, t.C_TITLE, "700")])
    return y + len(GROUPS[group]) * rh


def group_band(sh, y, title, h=13):
    sh.tints.append(t.rect(X0, y, CW, h, fill=t.C_HEAD_GROUP, stroke=t.C_BORDER, sw=0.5 * PT))
    sh.notes.append(t.text(X0 + 8, y + 9.2, title, size=6.4 * PT, fill=t.C_TITLE, weight="700", spacing=0.7))
    return y + h


def sound_page(n, groups, extra_h, extra, name, title, short):
    sh = Sheet()
    nrows = sum(len(GROUPS[g]) for g in groups)
    rh = (YB - Y0 - 22 - 13 * len(groups) - extra_h - 6) / nrows
    cols, xs = sound_columns()
    y = sound_header(sh, cols, xs, Y0)
    top = Y0 + 0
    for g in groups:
        y = group_band(sh, y, TITLES[g])
        y = sound_rows(sh, cols, xs, y, g, rh)
    sh.cells.append(t.rect(X0, top, CW, y - top, fill="none", stroke=t.C_OUTER, sw=t.SW_BOX))
    extra(sh, cols, xs, y + 8)
    head_ = head(title, "Letter and romanization, sound by sound  ·  Noto fonts", n, 3)
    layers = [("layer-frame", "Frame & header", head_)] + sh.layers()
    return doc(name, title, "Rows grouped by sound; for each sound the letter in Hebrew, Greek, Arabic and Cyrillic with "
                            "its standard romanization, the scheme each column follows, digraphs and diacritics.",
               layers, short)


SCHEME_TEXT = {
    "he": "SBL Handbook of Style, general-purpose style. It does not mark the soft b g d k p t; the academic style "
          "(grey ḇ ḡ ḏ ḵ p̄ ṯ) does. ח = ḥ · צ = ṣ · ש = š · א = ʾ · ע = ʿ.",
    "gr": "Classical (scholarly) transliteration, as in SBL: η = ē · ω = ō · υ = y (u in ου) · χ = ch · φ = ph · "
          "θ = th · ψ = ps · rough breathing = h. Latinized c, ae, oe are not used.",
    "ar": "DIN 31635, the scholarly standard. ALA-LC (Library of Congress) differs only where grey: j · sh · kh · "
          "th · dh · gh, plus ʻ for ʿ.",
    "cy": "ISO 9:1995, one letter for one letter (č š ž ŝ). The scientific (Slavist) style differs only where "
          "grey: x, šč, ju, ja.",
    "en": "Popular English spelling, the kind seen in names and newspapers. Not a standard: several spellings "
          "per sound.",
}


def scheme_boxes(sh, cols, xs, y):
    sh.notes.append(t.text(X0, y + 8, "WHICH SCHEME EACH COLUMN FOLLOWS", size=6.6 * PT, fill=t.C_TITLE, weight="700",
                           spacing=0.7))
    y += 13
    h = 88
    for key in ("he", "gr", "ar", "cy", "en"):
        x, w = xs[key]
        sh.cells.append(t.rect(x, y, w, h, fill=C_ROW_B, stroke=t.C_BORDER, sw=0.5 * PT, extra=t.CELL_ATTR))
        for j, ln in enumerate(wrap_mixed(SCHEME_TEXT[key], 6.8 * PT, w - 12, t.C_SUB)):
            sh.text += layout(ln, x + 5, y + 11 + j * 9.8, w - 8, "left", pad=0)
    # sound column holds the key to the sheet
    x, w = xs["snd"]
    sh.cells.append(t.rect(x, y, w, h, fill=t.C_TINT, stroke=t.C_BORDER, sw=0.5 * PT, extra=t.CELL_ATTR))
    key_lines = ["Read across a row: the sound,", "then each script’s letter in", "large type with its romanization",
                 "in bold.", "Grey = the other scheme.", "Gold = archaic letter.", "Grey cell — = no letter."]
    for j, ln in enumerate(key_lines):
        sh.text += layout([R(ln, "ui", 6.8, t.C_SUB)], x + 5, y + 11 + j * 9.6, w - 5, "left", pad=0)
    y += h + 8
    sh.notes += layout([R("Same sound, different schools: conventions vary by journal, school and tutor. "
                          "Choose one scheme per document, keep to it, and say which one you used.",
                          "ui", 7.0, t.C_SUB, "700")], X0, y + 6, CW, "left", pad=0, glyph=False)
    y += 16
    # the headline example
    sh.cells.append(t.rect(X0, y, CW, 34, fill=t.C_PARCH, stroke=t.C_BORDER, sw=0.5 * PT, extra=t.CELL_ATTR))
    runs = [R("Alef", "ui", 8, t.C_SUB, gap=3), R("א", "he", 15, gap=3), R("ʾ", "ui", 10, t.C_TITLE, "700", gap=14),
            R("=  Alpha", "ui", 8, t.C_SUB, gap=3), R("Α", "se", 15, gap=3), R("a", "ui", 10, t.C_TITLE, "700", gap=14),
            R("=  Alif", "ui", 8, t.C_SUB, gap=3), R("ا", "ar", 15, gap=3), R("ʾ / ā", "ui", 10, t.C_TITLE, "700", gap=14),
            R("=  Az", "ui", 8, t.C_SUB, gap=3), R("А", "se", 15, gap=3), R("a", "ui", 10, t.C_TITLE, "700", gap=14),
            R("=  A", "se", 13, t.C_TITLE, "700")]
    sh.text += layout(runs, X0, y + 22, CW, "center")


def key_strips(sh, cols, xs, y):
    dg = [("sh", "ʃ", [("ש", "he"), ("ش", "ar"), ("ш", "se")]), ("kh", "x", [("כ", "he"), ("خ", "ar"), ("х", "se"), ("χ", "se")]),
          ("th", "θ", [("ת", "he"), ("ث", "ar"), ("θ", "se")]), ("dh", "ð", [("ד", "he"), ("ذ", "ar")]),
          ("gh", "ɣ", [("ג", "he"), ("غ", "ar")]), ("ts", "t͡s", [("צ", "he"), ("ц", "se")]),
          ("ch", "t͡ʃ", [("ч", "se"), ("χ", "se")]), ("zh", "ʒ", [("ж", "se")]), ("ph", "pʰ ~ f", [("φ", "se"), ("ف", "ar")]),
          ("ps", "ps", [("ψ", "se")])]
    dc = [("ʾ", "glottal stop", [("א", "he"), ("ء", "ar")]), ("ʿ", "pharyngeal ʕ", [("ע", "he"), ("ع", "ar")]),
          ("ḥ", "pharyngeal ħ", [("ח", "he"), ("ح", "ar")]), ("ṭ ṣ ḍ ẓ", "dot = emphatic", [("ט", "he"), ("ص", "ar"), ("ض", "ar")]),
          ("ā ī ū ē ō", "bar = long vowel", [("ا", "ar"), ("ي", "ar"), ("و", "ar")]),
          ("š ž č", "caron = sh zh ch", [("ש", "he"), ("ж", "se"), ("ч", "se")]),
          ("ṯ ḏ ḫ ġ ǧ", "Arabic fricatives", [("ث", "ar"), ("ذ", "ar"), ("خ", "ar"), ("غ", "ar"), ("ج", "ar")]),
          ("ḇ ḡ ḏ ḵ p̄ ṯ", "SBL academic spirants", [("ב", "he"), ("ג", "he"), ("כ", "he"), ("פ", "he")])]
    for label, items, big in (("DIGRAPHS: two letters, one sound", dg, "ui"), ("DIACRITICS: the marks added to Latin letters", dc, "ui")):
        sh.notes.append(t.text(X0, y + 7, label, size=6.4 * PT, fill=t.C_TITLE, weight="700", spacing=0.6))
        y += 10
        w = CW / len(items)
        for i, (a, b, gl) in enumerate(items):
            x = X0 + i * w
            sh.cells.append(t.rect(x, y, w, 40, fill=C_ROW_B if i % 2 else C_ROW_A, stroke=t.C_BORDER, sw=0.5 * PT,
                                   extra=t.CELL_ATTR))
            sh.text += layout([R(a, "ui", 9.5, t.C_TITLE, "700")], x, y + 13, w)
            sh.text += layout([R(b, "ui", 6.2, t.C_SUB)], x, y + 23, w)
            sh.text += layout([R(g, k, 12, t.C_LETTER, gap=4) for g, k in gl], x, y + 35, w)
        y += 40 + 6


def sound_pages():
    p2 = sound_page(2, ["vowels", "stops", "fricatives"], 167, scheme_boxes, "15_transliteration_2",
                    "Transliteration Chart · By Sound (1/2)", "Transliteration · sound 1")
    p3 = sound_page(3, ["sibilants", "nasals", "liquids", "gutturals"], 112, key_strips, "15_transliteration_3",
                    "Transliteration Chart · By Sound (2/2)", "Transliteration · sound 2")
    return p2, p3


def all_pages():
    p2, p3 = sound_pages()
    return [("15_transliteration_1", lineage_page()), ("15_transliteration_2", p2), ("15_transliteration_3", p3)]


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
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "scratch" / "translit"
    print(len(build(out)), "pages ->", out)
