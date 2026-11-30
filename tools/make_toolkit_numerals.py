"""Numeral-system pages for the Manuscript Practice toolkit.

Reference tables, practice pages (model / trace / write cells, 3 squares tall),
composing exercises, a Roman 1-100 chart, notes pages, stroke-order sheets and
symbol-library items for Western, Arabic-Indic, Persian/Urdu, Hebrew, Greek,
Roman and Church Slavonic numerals.

Cells follow the same conventions as the rest of the toolkit: baseline at 2U
from the top of a 3U-tall cell, glyphs marked `ms-glyph` so
tools/check_overflow.py can verify nothing leaves its cell.
"""
from __future__ import annotations

import math
import unicodedata
from pathlib import Path

import make_template as mt
import make_toolkit_pages as P
import make_worksheet as mw
import numerals as nm
import stroke_data as sd
import stroke_render as sr
import toolkit_lib as t
from toolkit_lib import U, fmt, esc

X0, X1, CW, Y0, YB = P.X0, P.X1, P.CW, P.Y0, P.Y_BOTTOM
place = P.place
label = P.label
GAP = 0.25 * U

# ---------------------------------------------------------------------------
# Per-system glyph style
# ---------------------------------------------------------------------------
#   script   key into mw.SCRIPTS (font + reference glyph)
#   ref/ref_h  reference character and its target height in U (None = default of the script)
#   rtl      write right to left (layout mirrors); digit strings still read left to right
STYLE = {
    "western":  dict(script="latin",    ref="H", ref_h=0.86, rtl=False, direction=None),
    "roman":    dict(script="latin",    ref="H", ref_h=0.86, rtl=False, direction=None),
    "greek":    dict(script="greek",    ref="Η", ref_h=0.98, rtl=False, direction=None),
    "slavonic": dict(script="cyrillic", ref="Н", ref_h=0.98, rtl=False, direction=None),
    "hebrew":   dict(script="hebrew",   ref="ב", ref_h=0.84, rtl=True,  direction="rtl"),
    "arabic":   dict(script="arabic",   ref="٧", ref_h=0.84, rtl=True,  direction="ltr"),
    "persian":  dict(script="arabic",   ref="٧", ref_h=0.84, rtl=True,  direction="ltr"),
    "abjad":    dict(script="arabic",   ref="ا", ref_h=1.05, rtl=True,  direction="rtl"),
}
MODEL_STYLE = f"fill:{t.C_LETTER}"
TRACE_STYLE = (f"fill:{t.C_TRACE_FILL};stroke:{t.C_TRACE_STROKE};stroke-width:{fmt(0.45 * t.PT)};"
               "stroke-linejoin:round")


def _adv_em(fpath, s):
    f = mw.font(fpath)
    cm = f.getBestCmap()
    hm = f["hmtx"]
    upem = f["head"].unitsPerEm
    tot = 0.0
    for c in s:
        if unicodedata.category(c).startswith("M") or ord(c) not in cm:
            continue
        tot += hm[cm[ord(c)]][0] / upem
    return tot


def _size(sysname, u, scale=1.0, ref_h=None):
    st = STYLE[sysname]
    css, fpath, _rtl, _r, _rh, _b = mw.SCRIPTS[st["script"]]
    h = (ref_h if ref_h is not None else st["ref_h"])
    return h / mw.glyph_height_em(fpath, st["ref"]) * u * scale, css, fpath


def natural_w(sysname, s, u=U, scale=1.0, ref_h=None):
    size, _css, fpath = _size(sysname, u, scale, ref_h)
    return _adv_em(fpath, s) * size


def num_text(s, cx, cell_top, sysname, *, box_w, mode="model", base_u=None, u=U, scale=1.0,
             ref_h=None, max_frac=0.88, anchor="middle"):
    size, css, fpath = _size(sysname, u, scale, ref_h)
    w = _adv_em(fpath, s) * size
    if w > max_frac * box_w:
        size *= max_frac * box_w / w
    if base_u is None:
        base_u = t.TALL_BASE_U
    y = cell_top + base_u * u
    st = STYLE[sysname]
    style = {"model": MODEL_STYLE, "trace": TRACE_STYLE}.get(mode)
    d = ""
    if st["direction"] == "rtl":
        d = ' direction="rtl" unicode-bidi="isolate"'
    elif st["direction"] == "ltr" and st["script"] == "arabic":
        d = ' direction="ltr" unicode-bidi="isolate"'
    sa = f' style="{style}"' if style else ""
    first = css.split(",")[0].strip()
    if "#" in s and first != "Noto Sans":
        css = "Noto Sans, " + css
    return (f'<text class="ms-glyph" x="{fmt(cx)}" y="{fmt(y)}" text-anchor="{anchor}" font-family="{css}" '
            f'font-size="{fmt(size)}"{d}{sa}>{esc(s)}</text>')



# ---------------------------------------------------------------------------
# Rich one-line text: Latin text with ⟦kind|snippet⟧ pieces set in the proper font
# ---------------------------------------------------------------------------
import re as _re
FONT_DIR = Path("/usr/share/fonts/truetype/noto")
RICH = {   # kind -> (font-family css, font file, rtl, size factor)
    "la": ("Noto Sans", FONT_DIR / "NotoSans-Regular.ttf", False, 1.0),
    "se": ("Noto Serif", FONT_DIR / "NotoSerif-Regular.ttf", False, 1.0),
    "gr": ("Noto Serif", FONT_DIR / "NotoSerif-Regular.ttf", False, 1.12),
    "cy": ("Noto Serif", FONT_DIR / "NotoSerif-Regular.ttf", False, 1.12),
    "he": ("Noto Serif Hebrew", FONT_DIR / "NotoSerifHebrew-Regular.ttf", True, 1.12),
    "ar": ("Noto Naskh Arabic", FONT_DIR / "NotoNaskhArabic-Regular.ttf", False, 1.2),
}
_RICH_RE = _re.compile(r"⟦(\w+)\|([^⟧]*)⟧")


def _rich_segments(s):
    out, pos = [], 0
    for m in _RICH_RE.finditer(s):
        if m.start() > pos:
            out.append(("la", s[pos:m.start()]))
        out.append((m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(s):
        out.append(("la", s[pos:]))
    return out


def rich_text(x, y, s, *, size=7 * t.PT, fill=t.C_SUB, anchor="start", weight="400"):
    segs = _rich_segments(s)
    widths = []
    for kind, txt_ in segs:
        css, fpath, rtl, fac = RICH[kind]
        pad = 0.25 * size * fac if kind in ("ar", "he", "gr", "cy") else 0.0
        widths.append(_adv_em(fpath, txt_) * size * fac + pad)
    total = sum(widths)
    cur = x - (total if anchor == "end" else total / 2 if anchor == "middle" else 0)
    bits = []
    for (kind, txt_), w in zip(segs, widths):
        css, fpath, rtl, fac = RICH[kind]
        body = txt_.strip()
        # SVG collapses leading/trailing spaces, so place the trimmed text explicitly
        lead = _adv_em(fpath, txt_[:len(txt_) - len(txt_.lstrip())]) * size * fac
        trail = _adv_em(fpath, txt_[len(txt_.rstrip()):]) * size * fac
        if body:
            bw = w - lead - trail - (0.12 * size * fac if kind in ("ar", "he", "gr", "cy") else 0.0)
            if rtl:
                bits.append(t.text(cur + lead + bw, y, body, size=size * fac, fill=fill, font=css, rtl=True,
                                   anchor="start"))
            else:
                fam = css if kind != "la" else t.FONT_UI
                bits.append(t.text(cur + lead, y, body, size=size * fac, fill=fill, font=fam, weight=weight))
        cur += w
    return bits


def doc(name, title, desc, layers, short, defs=""):
    return t.svg_doc(w=t.PAGE_W, h=t.PAGE_H, title=title, desc=desc, layers=layers,
                     template=(name, short, "manuscript teaching worksheet numerals numbers"), body_extra=defs)


# ---------------------------------------------------------------------------
# Names
# ---------------------------------------------------------------------------
W_NAMES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
A_NAMES = ["sifr", "wahid", "ithnan", "thalatha", "arbaʿa", "khamsa", "sitta", "sabʿa", "thamaniya", "tisʿa"]
P_NAMES = {4: "chahar", 5: "panj", 6: "shesh"}
LETTER_NAMES = {
    "hebrew": dict(zip("אבגדהוזחטיכלמנסעפצקרשת",
                       ["alef", "bet", "gimel", "dalet", "he", "vav", "zayin", "chet", "tet", "yod", "kaf",
                        "lamed", "mem", "nun", "samekh", "ayin", "pe", "tsadi", "qof", "resh", "shin", "tav"]))
                   | {"ך": "final kaf", "ם": "final mem", "ן": "final nun", "ף": "final pe", "ץ": "final tsadi"},
    "greek": dict(zip("αβγδεϛζηθικλμνξοπϟρστυφχψωϡ",
                      ["alpha", "beta", "gamma", "delta", "epsilon", "stigma", "zeta", "eta", "theta", "iota",
                       "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "koppa", "rho", "sigma", "tau",
                       "upsilon", "phi", "chi", "psi", "omega", "sampi"])),
    "slavonic": dict(zip("авгдєѕзиѳіклмнѯопчрстуфхѱѡц",
                         ["az", "vedi", "glagol", "dobro", "yest", "zelo", "zemlya", "izhe", "fita", "i",
                          "kako", "lyudi", "myslete", "nash", "ksi", "on", "pokoj", "cherv", "rtsy", "slovo",
                          "tverdo", "uk", "fert", "kher", "psi", "omega", "tsi"])),
}
LETTER_OF = {
    "hebrew": {**{i + 1: c for i, c in enumerate(nm.HEB_UNITS)}, **{(i + 1) * 10: c for i, c in enumerate(nm.HEB_TENS)},
               100: "ק", 200: "ר", 300: "ש", 400: "ת"},
    "greek": {**{i + 1: c for i, c in enumerate(nm.GR_UNITS)}, **{(i + 1) * 10: c for i, c in enumerate(nm.GR_TENS)},
              **{(i + 1) * 100: c for i, c in enumerate(nm.GR_HUNDREDS)}},
    "slavonic": {**{i + 1: c for i, c in enumerate(nm.SL_UNITS)}, **{(i + 1) * 10: c for i, c in enumerate(nm.SL_TENS)},
                 **{(i + 1) * 100: c for i, c in enumerate(nm.SL_HUNDREDS)}},
}
NOTES_V = {
    ("greek", 6): "was digamma", ("greek", 90): "archaic koppa",
    ("slavonic", 60): "like Greek xi", ("slavonic", 90): "cherv",
}


def make_item(sysname, v, text=None, name=None, note=None, value_label=None):
    letter = LETTER_OF.get(sysname, {}).get(v)
    if name is None:
        name = LETTER_NAMES.get(sysname, {}).get(letter, "")
    if text is None:
        text = nm.convert(sysname, v)
    if note is None:
        note = NOTES_V.get((sysname, v), "")
    return dict(v=value_label or str(v), text=text, name=name, note=note)


# ---------------------------------------------------------------------------
# Practice rows
# ---------------------------------------------------------------------------
INFO_W = 3.35 * U
ROW_PITCH = 3.35 * U


def row_segments(cu, info_w=INFO_W):
    n_trace, n_blank = (5, 6) if cu == 1 else (2, 3)
    return [("info", info_w, 0), ("model", cu * U, 1), ("trace", n_trace * cu * U, n_trace),
            ("blank", n_blank * cu * U, n_blank)]


def seg_positions(segs, x0, region_w, rtl):
    """Return {name: (x_left, width)} laying segments in writing order inside the region."""
    pos = {}
    if rtl:
        cur = x0 + region_w
        for name, w, _n in segs:
            pos[name] = (cur - w, w)
            cur -= w + GAP
    else:
        cur = x0
        for name, w, _n in segs:
            pos[name] = (cur, w)
            cur += w + GAP
    return pos


def info_bits(item, x, y, w, rtl, sysname):
    out = []
    anchor = "end" if rtl else "start"
    tx = x + w - 5 if rtl else x + 5
    mid = y + 1.5 * U
    out.append(t.text(tx, mid - 2, item["v"], size=14 * t.PT, fill=t.C_TITLE, weight="700", anchor=anchor))
    if item["name"]:
        out.append(t.text(tx, mid + 11, item["name"], size=7.5 * t.PT, fill=t.C_SUB, anchor=anchor))
    if item["note"]:
        out.append(t.text(tx, mid + 22, item["note"], size=6.3 * t.PT, fill=t.C_LABEL, anchor=anchor))
    return out


class Acc:
    def __init__(self):
        self.cells, self.tints, self.glyphs, self.labels = [], [], [], []

    def layers(self):
        return [("layer-tints", "Tints", self.tints), ("layer-cells", "Letter squares", self.cells),
                ("layer-glyphs", "Model glyphs", self.glyphs), ("layer-labels", "Labels", self.labels)]


def item_row(acc, sysname, item, x0, y, region_w, cu, rtl, tinted=False):
    segs = row_segments(cu)
    pos = seg_positions(segs, x0, region_w, rtl)
    ix, iw = pos["info"]
    if tinted:
        acc.tints.append(t.rect(ix, y, iw, 3 * U, fill=t.C_PARCH))
    acc.labels += info_bits(item, ix, y, iw, rtl, sysname)
    for name, kind in (("model", "writing"), ("trace", "tracing"), ("blank", "writing")):
        sx, sw_ = pos[name]
        n = dict((s[0], s[2]) for s in segs)[name]
        # one-square cells; with cu = 2 each cell is two squares wide
        if cu == 2:
            w_, h_, bits, _b = t.tall_cells(2, kind=kind, merged=True)
            parts = []
            for k in range(n if name != "model" else 1):
                if rtl:
                    px = sx + sw_ - (k + 1) * 2 * U
                else:
                    px = sx + k * 2 * U
                parts += place(bits, px, y)
            acc.cells += parts
        else:
            n1 = n if name != "model" else 1
            w_, h_, bits, _b = t.tall_cells(n1, kind=kind, merged=False)
            acc.cells += place(bits, sx, y)
    mx, mwid = pos["model"]
    acc.glyphs.append(num_text(item["text"], mx + mwid / 2, y, sysname, box_w=cu * U, mode="model"))
    tx, _tw = pos["trace"]
    for k in range(segs[2][2]):
        cxk = (tx + _tw - (k + 0.5) * cu * U) if rtl else (tx + (k + 0.5) * cu * U)
        acc.glyphs.append(num_text(item["text"], cxk, y, sysname, box_w=cu * U, mode="trace"))
    return pos


def col_labels(acc, sysname, x0, y, region_w, cu, rtl):
    segs = row_segments(cu)
    pos = seg_positions(segs, x0, region_w, rtl)
    for name, txt_ in (("info", "value"), ("model", "model"), ("trace", "trace"), ("blank", "write")):
        sx, sw_ = pos[name]
        acc.labels.append(t.text(sx + sw_ / 2, y, txt_, size=6.3 * t.PT, fill=t.C_LABEL, anchor="middle"))


def choose_cu(sysname, items, minimum=1):
    cu = minimum
    for it in items:
        if natural_w(sysname, it["text"]) > 0.9 * U:
            cu = 2
    return cu


def practice_grid(acc, sysname, items, y, cu, rtl, tints=()):
    """Two half-columns, row-major; first item goes to the reading-start side. Returns new y."""
    half = (CW - U) / 2
    cols = [X0, X0 + half + U]
    if rtl:
        cols = cols[::-1]
    for c in range(2):
        col_labels(acc, sysname, cols[c], y + 6, half, cu, rtl)
    y += 14
    for i, it in enumerate(items):
        r, c = divmod(i, 2)
        item_row(acc, sysname, it, cols[c], y + r * ROW_PITCH, half, cu, rtl, tinted=(i in tints))
    rows = math.ceil(len(items) / 2)
    return y + rows * ROW_PITCH


def compose_row(acc, sysname, v, text, y, rtl, *, title=None, sub=None, tinted=False, show_model=True,
                show_trace=True):
    info_w = 5.0 * U
    total_sq = int((CW - info_w - 3 * GAP) // U)
    w_nat = natural_w(sysname, text) if text else 0
    k = max(2, min(12, math.ceil(w_nat / (0.86 * U))))
    k = min(k, (total_sq - 3) // 2)
    n_blank = total_sq - 2 * k
    segs = [("info", info_w, 0), ("model", k * U, k), ("trace", k * U, k), ("blank", n_blank * U, n_blank)]
    pos = seg_positions(segs, X0, CW, rtl)
    ix, iw = pos["info"]
    anchor = "end" if rtl else "start"
    tx = ix + iw - 5 if rtl else ix + 5
    mid = y + 1.5 * U
    if tinted:
        acc.tints.append(t.rect(ix, y, iw, 3 * U, fill=t.C_PARCH))
    acc.labels.append(t.text(tx, mid - 2, v, size=15 * t.PT, fill=t.C_TITLE, weight="700", anchor=anchor))
    if title:
        acc.labels.append(t.text(tx, mid + 11, title, size=7.5 * t.PT, fill=t.C_SUB, anchor=anchor))
    if sub:
        acc.labels.append(t.text(tx, mid + 22, sub, size=6.3 * t.PT, fill=t.C_LABEL, anchor=anchor))
    for name, kind, merged in (("model", "writing", True), ("trace", "tracing", True), ("blank", "writing", False)):
        sx, sw_ = pos[name]
        if text is None and name != "blank":
            continue
        if (name == "model" and not show_model) or (name == "trace" and not show_trace):
            continue
        n = segs[[s[0] for s in segs].index(name)][2]
        w_, h_, bits, _b = t.tall_cells(n, kind=kind, merged=merged)
        acc.cells += place(bits, sx, y)
    if text is not None:
        mx, mwid = pos["model"]
        if show_model:
            acc.glyphs.append(num_text(text, mx + mwid / 2, y, sysname, box_w=k * U, mode="model"))
        tx_, tw_ = pos["trace"]
        if show_trace:
            acc.glyphs.append(num_text(text, tx_ + tw_ / 2, y, sysname, box_w=k * U, mode="trace"))
    return pos


def free_row(acc, y, rtl, *, label_txt="Your number"):
    info_w = 5.0 * U
    total_sq = int((CW - info_w - GAP) // U)
    segs = [("info", info_w, 0), ("blank", total_sq * U, total_sq)]
    pos = seg_positions(segs, X0, CW, rtl)
    ix, iw = pos["info"]
    anchor = "end" if rtl else "start"
    tx = ix + iw - 5 if rtl else ix + 5
    acc.labels.append(t.text(tx, y + 1.5 * U - 2, label_txt, size=8 * t.PT, fill=t.C_SUB, anchor=anchor))
    acc.labels.append(t.line(ix + 4, y + 1.5 * U + 14, ix + iw - 4, y + 1.5 * U + 14, stroke=t.C_RULE, sw=0.4 * t.PT,
                             dash=t.PAD_DASH))
    sx, sw_ = pos["blank"]
    w_, h_, bits, _b = t.tall_cells(total_sq, merged=False)
    acc.cells += place(bits, sx, y)


def section_title(acc, x, y, txt_, anchor="start"):
    acc.labels.append(label(x, y, txt_, anchor=anchor, size=7 * t.PT, fill=t.C_TITLE))


# ---------------------------------------------------------------------------
# Practice pages
# ---------------------------------------------------------------------------
PRACTICE_TITLES = {
    "western": "Western Digits · 0–9",
    "arabic": "Eastern Arabic-Indic Digits",
    "persian": "Persian / Urdu Digit Variants",
    "hebrew": "Hebrew Letter Numerals",
    "greek": "Greek Letter Numerals",
    "roman": "Roman Numerals",
    "slavonic": "Church Slavonic Letter Numerals",
}
COMPOSE_NUMBERS = [(1987, "year"), (5786, "Hebrew year 2025–26"), (2026, "this year")]


def practice_page(sysname, key, page_no, pages, subtitle, *, items=None, compose=False, footnote="",
                  tints=(), compose_system=None, min_cu=1, free=0):
    rtl = STYLE[sysname]["rtl"]
    head = P.frame_layer(PRACTICE_TITLES[key], None,
                         [("Name", 2.4), ("Date", 1.3), ("Script", 1.2), ("Page", 0.6)])
    head += rich_text(X1, t.MARGIN + 12, subtitle, size=7.5 * t.PT, fill=t.C_LABEL, anchor="end")
    head.append(t.text(X1 - 8, P.Y_HEAD + 1.5 * U - 12, f"{page_no} / {pages}", size=9 * t.PT, fill=t.C_SUB, anchor="end"))
    acc = Acc()
    y = Y0
    if items:
        cu = choose_cu(sysname, items, min_cu)
        y = practice_grid(acc, sysname, items, y, cu, rtl, tints=tints)
    if compose:
        y += 4
        section_title(acc, X1 if rtl else X0, y + 8, "Compose  ·  write each number in this system",
                      anchor="end" if rtl else "start")
        y += 16
        for n, desc in COMPOSE_NUMBERS:
            csys = compose_system or sysname
            txt_ = nm.convert(csys, n) if nm.in_range(csys, n) else None
            pos = compose_row(acc, csys, str(n), txt_, y, rtl, title=desc if desc else None,
                              sub=None)
            y += ROW_PITCH
        for _ in range(free):
            free_row(acc, y, rtl)
            y += ROW_PITCH
    acc.labels += rich_text(X0, YB - 3, footnote, size=7 * t.PT, fill=t.C_SUB)
    name = f"Manuscript – Numerals ({PRACTICE_TITLES[key]}) {page_no}/{pages}"
    return doc(name, f"{PRACTICE_TITLES[key]} ({page_no}/{pages})",
               f"{PRACTICE_TITLES[key]}: model, tracing and blank cells, 3 squares tall.",
               [("layer-frame", "Frame & header", head)] + acc.layers(),
               f"Numeral practice: {PRACTICE_TITLES[key]}")


def items_of(sysname, values, **kw):
    return [make_item(sysname, v, **kw) for v in values]


def practice_pages():
    out = []
    # --- Western ---------------------------------------------------------
    w_items = [dict(v=str(i), text=str(i), name=W_NAMES[i], note="") for i in range(10)]
    out.append(("14_numerals_western_1", practice_page(
        "western", "western", 1, 2, "Left to right  ·  digits 0–9", items=w_items,
        footnote="Start each digit at the top. Stroke orders: 12_stroke_numerals_western.")))
    out.append(("14_numerals_western_2", practice_page(
        "western", "western", 2, 2, "Compose numbers", compose=True, free=3,
        footnote="Digits are written left to right; the position gives the value (place value, zero as a placeholder).")))
    # --- Arabic-Indic ----------------------------------------------------
    a_items = [dict(v=str(i), text=nm.ARABIC_INDIC[i], name=A_NAMES[i],
                    note="a dot, not a ring" if i == 0 else "") for i in range(10)]
    out.append(("14_numerals_arabic_1", practice_page(
        "arabic", "arabic", 1, 3, "Words run right to left  ·  digits left to right", items=a_items,
        footnote="⟦ar|٠⟧ is a dot; ⟦ar|٥⟧ is a small loop; ⟦ar|٧⟧ and ⟦ar|٨⟧ are a V and an inverted V. Stroke orders: 12_stroke_numerals_arabic.")))
    p_pairs = []
    for d in (4, 5, 6):
        p_pairs.append(dict(v=str(d), text=nm.ARABIC_INDIC[d], name=A_NAMES[d], note="Arabic-Indic"))
        p_pairs.append(dict(v=str(d), text=nm.PERSIAN[d], name=P_NAMES[d], note="Persian / Urdu"))
    p_items = p_pairs
    out.append(("14_numerals_arabic_2", practice_page(
        "arabic", "persian", 2, 3, "Persian and Urdu write 4, 5 and 6 differently from Arabic-Indic",
        items=p_items, tints=(1, 3, 5), compose=True, compose_system="persian",
        footnote="Tinted rows: Persian / Urdu shapes. The other seven digits (⟦ar|۰ ۱ ۲ ۳ ۷ ۸ ۹⟧) are the same as Arabic-Indic.")))
    out.append(("14_numerals_arabic_3", practice_page(
        "arabic", "arabic", 3, 3, "Compose numbers in Arabic-Indic digits", compose=True, free=3,
        footnote="Numbers are read left to right even inside right-to-left text. Persian shapes for 4, 5, 6: 14_numerals_arabic_2.")))
    # --- Hebrew -----------------------------------------------------------
    h1 = items_of("hebrew", list(range(1, 10)) + [10, 20, 30])
    h2 = items_of("hebrew", [40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 15, 16])
    h2[10]["note"] = "9 + 6, not 10 + 5"
    h2[11]["note"] = "9 + 7, not 10 + 6"
    h3 = items_of("hebrew", [500, 600, 700, 800, 900])
    for it, v in zip(h3, (500, 600, 700, 800, 900)):
        it["note"] = "400 + " + str(v - 400)
    for v in (500, 600, 700, 800, 900):
        L = nm.HEB_FINALS[v]
        h3.append(dict(v=str(v), text=L + nm.GERESH, name=LETTER_NAMES["hebrew"][L], note="older final form"))
    h3.append(make_item("hebrew", 1000, name="alef", note="thousands: + geresh"))
    h3.append(make_item("hebrew", 5000, name="he", note="5 thousand: + geresh"))
    h3 = h3[:12]
    out.append(("14_numerals_hebrew_1", practice_page(
        "hebrew", "hebrew", 1, 4, "Right to left  ·  aleph-bet as numbers", items=h1,
        footnote="A geresh ⟦he|׳⟧ follows a single letter used as a number. There is no zero.")))
    out.append(("14_numerals_hebrew_2", practice_page(
        "hebrew", "hebrew", 2, 4, "Tens, hundreds and the 15 / 16 exceptions", items=h2, tints=(10, 11),
        footnote="Gershayim ⟦he|״⟧ goes before the last letter of a group. 15 and 16 are ⟦he|ט״ו⟧ and ⟦he|ט״ז⟧, avoiding spellings of the divine name.")))
    out.append(("14_numerals_hebrew_3", practice_page(
        "hebrew", "hebrew", 3, 4, "500–900 and thousands", items=h3,
        footnote="500–900 add ⟦he|ת⟧ (400) to ⟦he|ק ר ש ת⟧; older books use the final letters ⟦he|ך ם ן ף ץ⟧. Thousands: letter + geresh, then the rest.")))
    out.append(("14_numerals_hebrew_4", practice_page(
        "hebrew", "hebrew", 4, 4, "Compose numbers (largest value first, written right to left)", compose=True, free=3,
        footnote="Hebrew years usually omit the thousands: 5786 is often written ⟦he|תשפ״ו⟧. The largest value comes first, at the right.")))
    # --- Greek --------------------------------------------------------------
    g1 = items_of("greek", list(range(1, 10)) + [10, 20, 30])
    g2 = items_of("greek", [40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600])
    g3 = items_of("greek", [700, 800, 900])
    for v in range(1, 10):
        g3.append(make_item("greek", v * 1000, name=LETTER_NAMES["greek"][nm.GR_UNITS[v - 1]],
                            note="lower sign + letter"))
    g3 = g3[:12]
    out.append(("14_numerals_greek_1", practice_page(
        "greek", "greek", 1, 4, "Left to right  ·  the keraia ⟦gr|ʹ⟧ closes each numeral", items=g1,
        footnote="Archaic letters: ⟦gr|ϛ⟧ stigma (6), ⟦gr|ϟ⟧ koppa (90), ⟦gr|ϡ⟧ sampi (900). The keraia ⟦gr|ʹ⟧ marks a letter as a number.")))
    out.append(("14_numerals_greek_2", practice_page(
        "greek", "greek", 2, 4, "Tens and hundreds", items=g2,
        footnote="Final sigma ⟦gr|ς⟧ is not used; 200 is ordinary ⟦gr|σ⟧. 90 is koppa ⟦gr|ϟ⟧ (archaic form ⟦gr|ϙ⟧).")))
    out.append(("14_numerals_greek_3", practice_page(
        "greek", "greek", 3, 4, "700–900 and thousands", items=g3,
        footnote="Thousands put the lower sign ⟦gr|͵⟧ in front: ⟦gr|͵α⟧ = 1000. The keraia is only added to numbers below 1000.")))
    out.append(("14_numerals_greek_4", practice_page(
        "greek", "greek", 4, 4, "Compose numbers (largest value first)", compose=True, free=3,
        footnote="Example: 1987 = ⟦gr|͵αϡπζʹ⟧ — thousands, hundreds, tens, units, closed by the keraia.")))
    # --- Roman ---------------------------------------------------------------
    r1 = [make_item("roman", v, name="", note=n) for v, n in
          [(1, ""), (5, ""), (10, ""), (50, ""), (100, ""), (500, ""), (1000, ""),
           (4, "5 - 1"), (9, "10 - 1"), (40, "50 - 10"), (90, "100 - 10"), (400, "500 - 100")]]
    r2 = [make_item("roman", 900, note="1000 - 100")] + [make_item("roman", v) for v in range(1, 12)]
    out.append(("14_numerals_roman_1", practice_page(
        "roman", "roman", 1, 3, "Seven letters and five subtractive pairs", items=r1, tints=(7, 8, 9, 10, 11),
        footnote="I V X L C D M. A smaller value written before a larger one is subtracted: IV IX XL XC CD CM (tinted).")))
    out.append(("14_numerals_roman_2", practice_page(
        "roman", "roman", 2, 3, "CM and counting 1–11", items=r2, tints=(0,),
        footnote="Never more than three of I, X, C or M in a row; V, L and D are not repeated or subtracted.")))
    out.append(("14_numerals_roman_3", practice_page(
        "roman", "roman", 3, 3, "Compose numbers  ·  5786 needs a vinculum", compose=True, free=3,
        footnote="A bar over a letter multiplies it by 1000: ⟦se|V̅⟧ = 5000, so 5786 = ⟦se|V̅DCCLXXXVI⟧. M is enough below 4000.")))
    # --- Slavonic --------------------------------------------------------------
    s1 = items_of("slavonic", list(range(1, 10)) + [10, 20, 30])
    s2 = items_of("slavonic", [40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600])
    s3 = items_of("slavonic", [700, 800, 900, 1000, 2000, 5000, 11, 12, 14, 15, 16, 19])
    for it in s3:
        if it["v"] in ("11", "12", "14", "15", "16", "19"):
            it["note"] = "units first"
        if it["v"] in ("1000", "2000", "5000"):
            it["note"] = "thousands sign + letter"
    out.append(("14_numerals_slavonic_1", practice_page(
        "slavonic", "slavonic", 1, 4, "Cyrillic letters with a titlo over the numeral", items=s1,
        footnote="The titlo (a line over the letters) marks a number. 5 = ⟦cy|є⟧, 6 = ⟦cy|ѕ⟧, 8 = ⟦cy|и⟧, 9 = ⟦cy|ѳ⟧; the order follows Greek.")))
    out.append(("14_numerals_slavonic_2", practice_page(
        "slavonic", "slavonic", 2, 4, "Tens and hundreds", items=s2,
        footnote="60 = ⟦cy|ѯ⟧ and 90 = ⟦cy|ч⟧ (like Greek xi and koppa). Not every modern Cyrillic letter has a value.")))
    out.append(("14_numerals_slavonic_3", practice_page(
        "slavonic", "slavonic", 3, 4, "700–900, thousands and the teens", items=s3,
        footnote="Thousands: ⟦cy|҂⟧ before the letter. 11–19 are written units first (⟦cy|а҃і⟧ = 11); larger numbers run largest first.")))
    out.append(("14_numerals_slavonic_4", practice_page(
        "slavonic", "slavonic", 4, 4, "Compose numbers (hundreds, tens, units)", compose=True, free=3,
        footnote="The titlo sits over the group; ⟦cy|҂⟧ stands before a thousands letter.")))
    return out


# ---------------------------------------------------------------------------
# Reference tables
# ---------------------------------------------------------------------------
REF_COLS = [  # (system, title, sub)
    ("western", "Western", "digits"),
    ("arabic", "Arabic-Indic", "Eastern digits"),
    ("persian", "Persian / Urdu", "4 · 5 · 6 differ"),
    ("hebrew", "Hebrew", "right to left"),
    ("greek", "Greek", "keraia + stigma"),
    ("roman", "Roman", "I V X L C D M"),
    ("slavonic", "Slavonic", "Cyrillic + titlo"),
    ("abjad", "Arabic abjad", "letters"),
]
REF_VALUE_W = 2.6 * U
REF_COL_W = 3.85 * U
REF_ROW_H = U
TAB_SCALE = 0.62          # glyph height in tables relative to the practice size


def ref_text(sysname, v):
    if sysname == "western":
        return str(v)
    if not nm.in_range(sysname, v):
        return None
    return nm.convert(sysname, v)


def special_cell(sysname, v):
    if sysname == "persian" and v in (4, 5, 6):
        return True
    if sysname == "greek" and v in (6, 90, 900):
        return True
    if sysname == "hebrew" and (v in (15, 16) or 500 <= v <= 900):
        return True
    if sysname == "roman" and v in (4, 9, 40, 90, 400, 900):
        return True
    return False


def ref_geometry():
    total = REF_VALUE_W + len(REF_COLS) * REF_COL_W
    xs = X0 + (CW - total) / 2
    return xs, total


def ref_header(acc, y, h=1.35 * U):
    xs, total = ref_geometry()
    acc.cells.append(t.rect(xs, y, total, h, fill=t.C_HEAD_GROUP, stroke=t.C_OUTER, sw=t.SW_BOX))
    acc.labels.append(t.text(xs + REF_VALUE_W / 2, y + h * 0.62, "VALUE", size=7 * t.PT, fill=t.C_TITLE,
                             weight="700", anchor="middle", spacing=0.8))
    for i, (sysname, title, sub) in enumerate(REF_COLS):
        cx = xs + REF_VALUE_W + (i + 0.5) * REF_COL_W
        acc.labels.append(t.line(xs + REF_VALUE_W + i * REF_COL_W, y, xs + REF_VALUE_W + i * REF_COL_W, y + h,
                                 stroke=t.C_BORDER, sw=0.4 * t.PT))
        acc.labels.append(t.text(cx, y + h * 0.46, title.upper(), size=6.8 * t.PT, fill=t.C_TITLE, weight="700",
                                 anchor="middle", spacing=0.5))
        acc.labels.append(t.text(cx, y + h * 0.80, sub, size=6.2 * t.PT, fill=t.C_LABEL, anchor="middle"))
    acc.labels.append(t.line(xs + REF_VALUE_W, y, xs + REF_VALUE_W, y + h, stroke=t.C_BORDER, sw=0.4 * t.PT))
    return y + h


def ref_panel(acc, y, title, values, note=None, band=0.62 * U):
    xs, total = ref_geometry()
    h = band + len(values) * REF_ROW_H
    acc.tints.append(t.rect(xs, y, total, band, fill=t.C_HEAD, stroke=None))
    acc.labels.append(t.text(xs + 7, y + band * 0.7, title.upper(), size=7.2 * t.PT, fill=t.C_TITLE, weight="700",
                             spacing=0.8))
    if note:
        acc.labels += rich_text(xs + total - 7, y + band * 0.7, note, size=6.5 * t.PT, fill=t.C_LABEL, anchor="end")
    y0 = y + band
    for r, v in enumerate(values):
        ry = y0 + r * REF_ROW_H
        # value column
        acc.tints.append(t.rect(xs, ry, REF_VALUE_W, REF_ROW_H, fill=t.C_TINT, stroke=None))
        acc.labels.append(t.text(xs + REF_VALUE_W / 2, ry + REF_ROW_H * 0.68, str(v), size=10.5 * t.PT,
                                 fill=t.C_TITLE, weight="700", anchor="middle"))
        for i, (sysname, _t, _s) in enumerate(REF_COLS):
            cx0 = xs + REF_VALUE_W + i * REF_COL_W
            s = ref_text(sysname, v)
            fill = t.C_PARCH if (s and special_cell(sysname, v)) else ("#F8FAFC" if i % 2 else "#FFFFFF")
            acc.cells.append(t.rect(cx0, ry, REF_COL_W, REF_ROW_H, fill=fill, stroke=t.C_FAINT, sw=0.5 * t.PT,
                                    extra=t.CELL_ATTR))
            if s is None:
                acc.labels.append(t.text(cx0 + REF_COL_W / 2, ry + REF_ROW_H * 0.64, "—", size=9 * t.PT,
                                         fill=t.C_HELPER, anchor="middle"))
                continue
            acc.glyphs.append(num_text(s, cx0 + REF_COL_W / 2, ry, sysname, box_w=REF_COL_W, base_u=0.74,
                                       scale=TAB_SCALE * (0.82 if sysname == "abjad" else 1.0), max_frac=0.9))
    acc.cells.append(t.rect(xs, y, total, h, fill="none", stroke=t.C_OUTER, sw=t.SW_BOX))
    return y + h


def ref_zero_cells(acc, y_row_top):
    """Zero row: Western/Arabic/Persian only; others show a dash handled in ref_text."""


def page_head(title, subtitle, fields, page_no, pages):
    head = P.frame_layer(title, None, fields)
    head += rich_text(X1, t.MARGIN + 12, subtitle, size=7.5 * t.PT, fill=t.C_LABEL, anchor="end")
    if page_no:
        head.append(t.text(X1 - 8, P.Y_HEAD + 1.5 * U - 12, f"{page_no} / {pages}", size=9 * t.PT, fill=t.C_SUB,
                           anchor="end"))
    return head


def reference_page(n):
    acc = Acc()
    head = page_head("Numerals Reference · Side by Side", "Every system lined up by value  ·  Noto fonts",
                     [("Name", 2.4), ("Date", 1.3), ("System studied", 1.6), ("Page", 0.6)], n, 2)
    y = Y0
    y = ref_header(acc, y) + 5
    if n == 1:
        y = ref_panel(acc, y, "Zero and units 0–9", list(range(0, 10)), note="Hebrew, Greek, Roman, Slavonic and abjad have no zero") + 5
        y = ref_panel(acc, y, "Tens 10–90", list(range(10, 100, 10)))
        foot = "Tinted cells are special forms or exceptions: Persian ⟦ar|۴ ۵ ۶⟧, Greek ⟦gr|ϛ ϟ ϡ⟧, Roman subtractive pairs."
    else:
        y = ref_panel(acc, y, "Hundreds 100–900", list(range(100, 1000, 100)),
                      note="Hebrew 500–900 add ⟦he|ת⟧: tinted") + 5
        y = ref_panel(acc, y, "Thousands", [1000, 2000, 5000]) + 5
        y = ref_panel(acc, y, "Special cases", [11, 15, 16, 19],
                      note="Hebrew 15 and 16 avoid the divine name  ·  Slavonic teens read units first") + 5
        foot = ("Written forms: Hebrew uses geresh ⟦he|׳⟧ and gershayim ⟦he|״⟧; Greek closes with the keraia ⟦gr|ʹ⟧ and writes thousands "
                "with ⟦gr|͵⟧; Slavonic marks numbers with a titlo and ⟦cy|҂⟧; the Roman vinculum is a bar.")
        # answers panel is on 13_numerals_examples
    acc.labels += rich_text(X0, YB - 3, foot, size=7 * t.PT, fill=t.C_SUB)
    layers = [("layer-frame", "Frame & header", head)] + acc.layers()
    return doc(f"Manuscript – Numerals Reference {n}/2", f"Numerals Reference {n}/2",
               "Western, Arabic-Indic, Persian/Urdu, Hebrew, Greek, Roman, Church Slavonic and abjad numerals "
               "lined up by value: units, tens, hundreds, thousands and special cases.",
               layers, "Numerals reference table, side by side")


# ---------------------------------------------------------------------------
# Worked examples: 1987 · 5786 · 2026 in every system
# ---------------------------------------------------------------------------
EX_NUMBERS = [1987, 5786, 2026]
EX_ROWS = [("western", "Western digits", "left to right"), ("arabic", "Arabic-Indic digits", "digits read left to right"),
           ("persian", "Persian / Urdu digits", "digits read left to right"), ("hebrew", "Hebrew", "right to left"),
           ("greek", "Greek", "left to right"), ("roman", "Roman", "left to right"),
           ("slavonic", "Church Slavonic", "left to right"), ("abjad", "Arabic abjad", "right to left")]


def examples_page():
    acc = Acc()
    head = page_head("Numerals · One Number, Every System", "Worked answers for the compose exercises",
                     [("Name", 2.4), ("Date", 1.3), ("Lesson #", 0.9), ("Page", 0.6)], None, None)
    label_w = 4.8 * U
    col_w = (CW - label_w) / 3
    hdr_h = 1.3 * U
    rows = len(EX_ROWS)
    row_h = (YB - 16 - Y0 - hdr_h) / rows
    y = Y0
    acc.cells.append(t.rect(X0, y, CW, hdr_h, fill=t.C_HEAD_GROUP, stroke=t.C_OUTER, sw=t.SW_BOX))
    acc.labels.append(t.text(X0 + 8, y + hdr_h * 0.62, "SYSTEM", size=7 * t.PT, fill=t.C_TITLE, weight="700", spacing=0.8))
    for j, n in enumerate(EX_NUMBERS):
        cx = X0 + label_w + (j + 0.5) * col_w
        acc.labels.append(t.text(cx, y + hdr_h * 0.66, str(n), size=13 * t.PT, fill=t.C_TITLE, weight="700", anchor="middle"))
        acc.labels.append(t.line(X0 + label_w + j * col_w, y, X0 + label_w + j * col_w, y + hdr_h, stroke=t.C_BORDER,
                                 sw=0.4 * t.PT))
    y += hdr_h
    for i, (sysname, title, sub) in enumerate(EX_ROWS):
        ry = y + i * row_h
        acc.tints.append(t.rect(X0, ry, label_w, row_h, fill=t.C_TINT, stroke=None))
        acc.labels.append(t.text(X0 + 8, ry + row_h / 2 - 1, title, size=9.5 * t.PT, fill=t.C_TITLE, weight="700"))
        acc.labels.append(t.text(X0 + 8, ry + row_h / 2 + 11, sub, size=6.5 * t.PT, fill=t.C_LABEL))
        for j, n in enumerate(EX_NUMBERS):
            cx0 = X0 + label_w + j * col_w
            s = ref_text(sysname, n)
            acc.cells.append(t.rect(cx0, ry, col_w, row_h, fill="#FFFFFF" if (i + j) % 2 == 0 else "#F8FAFC",
                                    stroke=t.C_FAINT, sw=0.5 * t.PT, extra=t.CELL_ATTR))
            if s is None:
                acc.labels.append(t.text(cx0 + col_w / 2, ry + row_h / 2 + 3, "—  (abjad stops at 1999)", size=7 * t.PT,
                                         fill=t.C_LABEL, anchor="middle"))
                continue
            acc.glyphs.append(num_text(s, cx0 + col_w / 2, ry, sysname, box_w=col_w, base_u=(row_h / U) * 0.66,
                                       scale=min(1.15, 0.95 * row_h / U / 1.3 * 1.0) * (0.85 if sysname == "abjad" else 1.0), max_frac=0.86))
    acc.cells.append(t.rect(X0, Y0, CW, hdr_h + rows * row_h, fill="none", stroke=t.C_OUTER, sw=t.SW_BOX))
    acc.labels += rich_text(X0, YB - 3,
                            "Hebrew 5786 is often shortened to ⟦he|תשפ״ו⟧; Roman 5786 needs a vinculum over V; Greek and Slavonic put the thousands first "
                            "(⟦gr|͵⟧ and ⟦cy|҂⟧).", size=7 * t.PT, fill=t.C_SUB)
    layers = [("layer-frame", "Frame & header", head)] + acc.layers()
    return doc("Manuscript – Numerals Examples", "Numerals · One Number, Every System",
               "1987, 5786 and 2026 written in Western, Arabic-Indic, Persian, Hebrew, Greek, Roman, Slavonic and abjad numerals.",
               layers, "Worked examples of the same numbers in every numeral system")


# ---------------------------------------------------------------------------
# Roman 1-100 chart
# ---------------------------------------------------------------------------
def roman_chart():
    acc = Acc()
    head = page_head("Roman Numerals · 1 to 100", "Rows of ten  ·  tinted cells use subtractive pairs",
                     [("Name", 2.4), ("Date", 1.3), ("Lesson #", 0.9), ("Page", 0.6)], None, None)
    cw = CW / 10
    top = Y0
    ch_ = (YB - 12 - top) / 10
    widest = max(natural_w("roman", nm.convert("roman", n)) for n in range(1, 101))
    rscale = min(0.82, 0.86 * cw / widest)
    for n in range(1, 101):
        r, c = divmod(n - 1, 10)
        x, y = X0 + c * cw, top + r * ch_
        s = nm.convert("roman", n)
        sub = any(p in s for p in ("IV", "IX", "XL", "XC"))
        acc.cells.append(t.rect(x, y, cw, ch_, fill=t.C_PARCH if sub else ("#FFFFFF" if (r + c) % 2 == 0 else "#F8FAFC"),
                                stroke=t.C_FAINT, sw=0.6 * t.PT, extra=t.CELL_ATTR))
        acc.labels.append(t.text(x + 5, y + 10, str(n), size=7 * t.PT, fill=t.C_LABEL, weight="700"))
        acc.glyphs.append(num_text(s, x + cw / 2, y, "roman", box_w=cw, base_u=(ch_ / U) * 0.76, scale=rscale, max_frac=2))
    acc.cells.append(t.rect(X0, top, CW, 10 * ch_, fill="none", stroke=t.C_OUTER, sw=t.SW_BOX))
    acc.labels += rich_text(X0, YB - 2, "I = 1  V = 5  X = 10  L = 50  C = 100. Only I, X and C are subtracted, and only from the next two larger letters "
                            "(IX, not IC).", size=7 * t.PT, fill=t.C_SUB)
    layers = [("layer-frame", "Frame & header", head)] + acc.layers()
    return doc("Manuscript – Roman Numerals 1-100", "Roman Numerals · 1 to 100",
               "A 10 × 10 chart of Roman numerals from I to C.", layers, "Roman numerals 1 to 100")


# ---------------------------------------------------------------------------
# Notes pages: the rules of each system plus worked examples
# ---------------------------------------------------------------------------
def wrap_rich(s, width, size):
    toks = _re.findall(r"(?:⟦[^⟧]*⟧|[^\s⟦])+", s)
    lines, cur = [], ""
    for tk in toks:
        trial = tk if not cur else cur + " " + tk
        w = sum(_adv_em(RICH[k][1], x) * size * RICH[k][3] for k, x in _rich_segments(trial))
        if w > width and cur:
            lines.append(cur)
            cur = tk
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


NOTES = [
    dict(system="hebrew", title="Hebrew · aleph-bet numbers (gematria)", examples=[15, 786, 1987],
         ex_names={786: "short form of 5786"},
         rules=[
             "Additive: add the letter values, largest first, written from the right. There is no zero and no place value.",
             "1–9 ⟦he|א⟧–⟦he|ט⟧, 10–90 ⟦he|י⟧–⟦he|צ⟧, 100–400 ⟦he|ק ר ש ת⟧. For 500–900 add ⟦he|ת⟧ (400): ⟦he|תק⟧ … ⟦he|תתק⟧ (older books use the final letters ⟦he|ך ם ן ף ץ⟧).",
             "15 = ⟦he|ט״ו⟧ (9 + 6) and 16 = ⟦he|ט״ז⟧ (9 + 7), never ⟦he|י״ה⟧ or ⟦he|י״ו⟧, which spell a divine name.",
             "Punctuation: a geresh ⟦he|׳⟧ after a single letter, gershayim ⟦he|״⟧ before the last letter of a group.",
             "Thousands: the unit letter plus geresh. 5786 = ⟦he|ה׳תשפ״ו⟧, usually shortened to ⟦he|תשפ״ו⟧.",
         ]),
    dict(system="greek", title="Greek · alphabetic (Milesian) numerals", examples=[15, 2026, 1987],
         rules=[
             "The 24 letters plus three archaic ones: stigma ⟦gr|ϛ⟧ = 6, koppa ⟦gr|ϟ⟧ = 90 (also ⟦gr|ϙ⟧), sampi ⟦gr|ϡ⟧ = 900.",
             "1–9 ⟦gr|α⟧–⟦gr|θ⟧, 10–90 ⟦gr|ι⟧–⟦gr|ϟ⟧, 100–900 ⟦gr|ρ⟧–⟦gr|ϡ⟧. Additive, largest first; no zero.",
             "The keraia ⟦gr|ʹ⟧ follows the last letter and marks it as a number: ⟦gr|ιεʹ⟧ = 15.",
             "Thousands take the lower sign ⟦gr|͵⟧ before the letter: ⟦gr|͵α⟧ = 1000, ⟦gr|͵βκϛʹ⟧ = 2026.",
         ]),
    dict(system="slavonic", title="Church Slavonic · Cyrillic letter numerals", examples=[11, 1987, 2026],
         rules=[
             "Cyrillic letters carry the Greek values: ⟦cy|а⟧ 1, ⟦cy|в⟧ 2, ⟦cy|г⟧ 3, ⟦cy|д⟧ 4, ⟦cy|є⟧ 5, ⟦cy|ѕ⟧ 6, ⟦cy|з⟧ 7, ⟦cy|и⟧ 8, ⟦cy|ѳ⟧ 9, ⟦cy|і⟧ 10 … ⟦cy|ѯ⟧ 60, ⟦cy|ч⟧ 90, ⟦cy|ѱ⟧ 700, ⟦cy|ѡ⟧ 800, ⟦cy|ц⟧ 900.",
             "A titlo over the letters marks them as a number; with a single letter it sits over that letter.",
             "Thousands: the sign ⟦cy|҂⟧ before the letter: ⟦cy|҂а҃⟧ = 1000.",
             "11–19 are written units first (⟦cy|а҃і⟧ = 11); from 20 upward the larger value comes first.",
             "Modern Russian uses Western digits; these forms survive in Church Slavonic books and inscriptions.",
         ]),
    dict(system="roman", title="Roman numerals", examples=[49, 1987, 5786],
         rules=[
             "Seven letters: I 1, V 5, X 10, L 50, C 100, D 500, M 1000. Written largest first and added.",
             "Subtractive pairs: IV 4, IX 9, XL 40, XC 90, CD 400, CM 900. Only I, X and C subtract, and only one step.",
             "At most three equal letters in a row: VIII, not VIIII. V, L and D never repeat.",
             "Vinculum: a bar over a letter multiplies it by 1000: ⟦se|V̅⟧ = 5000, ⟦se|X̅⟧ = 10 000. So 5786 = ⟦se|V̅DCCLXXXVI⟧.",
             "No zero and no place value; the order of the letters carries the value.",
         ]),
    dict(system="arabic", title="Western, Arabic-Indic and Persian / Urdu digits", examples=[456, 1987, 2026],
         ex_systems={456: "persian"},
         rules=[
             "Positional decimal digits with zero: the position of a digit gives its value (units, tens, hundreds…).",
             "Western digits 0–9 descend from the Hindu-Arabic numerals. Eastern Arabic-Indic ⟦ar|٠١٢٣٤٥٦٧٨٩⟧ are used with Arabic.",
             "Persian and Urdu share most shapes but write 4, 5 and 6 as ⟦ar|۴ ۵ ۶⟧ (Arabic-Indic: ⟦ar|٤ ٥ ٦⟧).",
             "Words run right to left, but numbers still read left to right: the biggest place stays on the left.",
         ]),
    dict(system="abjad", title="Arabic abjad numerals", examples=[15, 100, 1987],
         rules=[
             "The Arabic letters in abjad order carry values 1–9, 10–90, 100–900 and 1000: ⟦ar|أ ب ج د  ه و ز  ح ط  ي ك ل م ن  س ع ف ص  ق ر ش ت  ث خ ذ  ض ظ غ⟧.",
             "Additive like Hebrew, largest first, written right to left; maximum 1999 with single letters.",
             "Used for chronograms, poetry dates and numbering lists; Maghrebi sources reorder some letters.",
         ]),
]


def notes_panel(acc, x, y, w, h, spec, hdr_size=7.5 * t.PT):
    sysname = spec["system"]
    band = 18
    acc.cells.append(t.rect(x, y, w, h, fill="#FFFFFF", stroke=t.C_BORDER, sw=t.SW_BOX))
    acc.tints.append(t.rect(x, y, w, band, fill=t.C_HEAD, stroke=None))
    acc.labels.append(t.line(x, y + band, x + w, y + band, stroke=t.C_BORDER, sw=0.4 * t.PT))
    acc.labels.append(t.text(x + 7, y + band * 0.69, spec["title"].upper(), size=hdr_size, fill=t.C_TITLE, weight="700",
                             spacing=0.8))
    text_w = 19.6 * U
    size = 9.0 * t.PT
    ty = y + band + 14
    for i, rule in enumerate(spec["rules"], 1):
        lines = wrap_rich(rule, text_w - 48, size)
        acc.labels.append(t.text(x + 8, ty, f"{i}.", size=size, fill=t.C_TITLE, weight="700"))
        for ln in lines:
            acc.labels += rich_text(x + 24, ty, ln, size=size, fill=t.C_SUB)
            ty += 13.2
        ty += 5
    # examples on the right
    ex_x = x + 8 + text_w + 14
    ex_w = x + w - 8 - ex_x
    n = len(spec["examples"])
    blk = (h - band - 8) / n
    cell_h = min(1.9 * U, blk - 7)
    lab_w = 3.4 * U
    for k, v in enumerate(spec["examples"]):
        ey = y + band + 6 + k * blk
        esys = spec.get("ex_systems", {}).get(v, sysname)
        txt_ = ref_text(esys, v)
        acc.labels.append(t.text(ex_x, ey + cell_h * 0.5 + 2, str(v), size=11 * t.PT, fill=t.C_TITLE, weight="700"))
        cap = spec.get("ex_names", {}).get(v, "")
        if cap:
            acc.labels.append(t.text(ex_x, ey + cell_h * 0.5 + 13, cap, size=6.2 * t.PT, fill=t.C_LABEL))
        cx0 = ex_x + lab_w
        acc.cells.append(t.rect(cx0, ey, ex_w - lab_w, cell_h, fill="#FFFFFF", stroke=t.C_BORDER, sw=t.SW_MID,
                                extra=t.CELL_ATTR))
        acc.glyphs.append(num_text(txt_, cx0 + (ex_w - lab_w) / 2, ey, esys, box_w=ex_w - lab_w,
                                   base_u=(cell_h / U) * 0.68, scale=min(1.0, 1.2 * cell_h / U / 1.3), max_frac=0.84))


def notes_page(idx):
    specs = [NOTES[:3], NOTES[3:]][idx]
    pages = 2
    acc = Acc()
    head = page_head("Numerals · How Each System Works", "Rules, conventions and worked examples",
                     [("Name", 2.4), ("Date", 1.3), ("Lesson #", 0.9), ("Page", 0.6)], idx + 1, pages)
    gap = 8
    avail = YB - Y0 - 6
    n = len(specs)
    h = (avail - (n - 1) * gap) / n
    y = Y0
    for spec in specs:
        notes_panel(acc, X0, y, CW, h, spec)
        y += h + gap
    layers = [("layer-frame", "Frame & header", head)] + acc.layers()
    return doc(f"Manuscript – Numerals Notes {idx + 1}/2", f"Numerals · How Each System Works ({idx + 1}/2)",
               "Rules and conventions for Hebrew, Greek, Church Slavonic, Roman, Arabic-Indic/Persian and abjad numerals with examples.",
               layers, "Numeral system rules with worked examples")


# ---------------------------------------------------------------------------
# Stroke-order sheets
# ---------------------------------------------------------------------------
def stroke_numeral_sheet(key, title, items, cols, rtl, note, font, rtl_font=None, first_rows=None):
    """items: list of (char, caption, tag). 3 x 3 square cells, like the other stroke sheets."""
    head = P.frame_layer(f"Stroke Order · {title}", None,
                         [("Name", 2.4), ("Date", 1.3), ("Script", 1.2), ("Lesson #", 0.9)])
    head += rich_text(X1, t.MARGIN + 12, note, size=7.5 * t.PT, fill=t.C_LABEL, anchor="end")
    n = len(items)
    rows = math.ceil(n / cols)
    legend_h = 22
    cw = CW / cols
    ch_ = (YB - Y0 - legend_h) / rows
    u_sq = min((cw - 8) / 3, (ch_ - 26) / 3, U * 2.0)
    frames, cells, guides, labels = [], [], [], []
    for i, (c, cap, tag) in enumerate(items):
        r, k = divmod(i, cols)
        if rtl:
            k = cols - 1 - k
        x = X0 + k * cw
        y = Y0 + r * ch_
        frames.append(t.rect(x + 2, y + 2, cw - 4, ch_ - 4, fill="#FFFFFF" if not tag else t.C_PARCH,
                             stroke=t.C_FAINT, sw=0.4 * t.PT, rx=3))
        cell = 3 * u_sq
        bx = x + (cw - cell) / 2
        by = y + 20 + (ch_ - 22 - cell) / 2
        w_, h_, b, base = t.tall_cells(3, u=u_sq)
        cells += place(b, bx, by)
        guides += sr.stroke_guide(c, bx, by, u_sq, base=base, clip=(bx, by, bx + cell, by + cell))
        fam = font(c) if callable(font) else font
        r_ = rtl_font if rtl_font is not None else rtl
        if rtl:
            labels.append(t.text(x + cw - 8, y + 17, c, size=12 * t.PT, fill=t.C_LETTER, font=fam, rtl=r_, anchor="start"))
            labels.append(t.text(x + 8, y + 15, cap, size=7 * t.PT, fill=t.C_SUB, anchor="start"))
        else:
            labels.append(t.text(x + 8, y + 17, c, size=12 * t.PT, fill=t.C_LETTER, font=fam))
            labels.append(t.text(x + cw - 8, y + 15, cap, size=7 * t.PT, fill=t.C_SUB, anchor="end"))
    ly = YB - 6
    lx = X0
    labels.append(t.circle(lx + 4, ly - 3, 2.4, fill=sr.COLORS[0]))
    labels.append(t.text(lx + 12, ly, "start", size=7.5 * t.PT, fill=t.C_SUB))
    labels.append(t.circle(lx + 56, ly - 3, 5.5, fill="#FFFFFF", stroke=sr.COLORS[0], sw=0.5 * t.PT))
    labels.append(t.text(lx + 56, ly - 0.5, "1", size=6.5, fill=sr.COLORS[0], anchor="middle", weight="700"))
    labels.append(t.text(lx + 66, ly, "stroke order", size=7.5 * t.PT, fill=t.C_SUB))
    labels.append(f'<path d="M {fmt(lx + 140)} {fmt(ly - 3)} H {fmt(lx + 162)}" style="fill:none;stroke:{sr.COLORS[0]};stroke-width:1.6;marker-end:url(#sg-arrow-0)" />')
    labels.append(t.text(lx + 172, ly, "direction  ·  these are approximate classroom guides; conventions vary by school and teacher",
                         size=7.5 * t.PT, fill=t.C_SUB))
    return doc(f"Manuscript – Stroke Order ({title})", f"Stroke Order · {title}",
               f"Approximate stroke-order guides for {title}: numbered strokes, start dots, direction arrows.",
               [("layer-frame", "Frame & header", head), ("layer-frames", "Cell frames", frames),
                ("layer-cells", "Letter squares", cells), ("layer-guides", "Stroke guides", guides),
                ("layer-labels", "Labels", labels)],
               f"Stroke-order reference: {title}", defs=sr.marker_defs())


def stroke_pages():
    wst = [(c, W_NAMES[i], False) for i, c in enumerate(nm.WESTERN_DIGITS)]
    ar_items = [(c, A_NAMES[i], False) for i, c in enumerate(nm.ARABIC_INDIC)]
    pers = [(nm.PERSIAN[d], f"Persian {P_NAMES[d]}", True) for d in (4, 5, 6)]
    # Arabic sheet: ٠-٩ in two rows of five, then the three Persian variants in a third row
    ar_all = ar_items + pers
    pages = [
        ("12_stroke_numerals_western", stroke_numeral_sheet(
            "numerals_western", "Western Digits 0–9", wst, 5, False, "Approximate guides · left to right", t.FONT_SERIF)),
        ("12_stroke_numerals_arabic", stroke_numeral_sheet(
            "numerals_arabic", "Arabic-Indic and Persian Digits", ar_all, 5, True,
            "Approximate guides · tinted: Persian / Urdu shapes", t.FONT_ARABIC, rtl_font=False)),
    ]
    letters = [("ϛ", "stigma 6", False), ("ϟ", "koppa 90", False), ("ϡ", "sampi 900", False), ("ϙ", "archaic koppa", False),
               ("ϝ", "digamma", False), ("ѕ", "zelo 6", False), ("є", "yest 5", False), ("ѳ", "fita 9", False),
               ("ѯ", "ksi 60", False), ("ѱ", "psi 700", False), ("ѡ", "omega 800", False), ("ѹ", "uk 400", False),
               ("і", "i 10", False), ("ѻ", "round o", False), ("ʹ", "keraia", True), ("͵", "lower sign", True),
               ("҂", "thousands", True)]
    pages.append(("12_stroke_numerals_letters", stroke_numeral_sheet(
        "numerals_letters", "Greek and Slavonic Numeral Letters", letters, 6, False,
        "Approximate guides · tinted: marks, not letters", t.FONT_SERIF)))
    return pages


# ---------------------------------------------------------------------------
# Symbol-library pieces
# ---------------------------------------------------------------------------
def _strip(sysname, strings, sid, title, desc, *, rtl=None, cu=1):
    """A row of 1-square-wide (or 2) tall writing cells, each holding one numeral string."""
    rtl = STYLE[sysname]["rtl"] if rtl is None else rtl
    n = len(strings)
    w_, h_, bits, _b = t.tall_cells(n, merged=False) if cu == 1 else t.tall_cells(n * 2, merged=False)
    out = list(bits)
    for i, s in enumerate(strings):
        k = n - 1 - i if rtl else i
        cx = (k + 0.5) * cu * U
        out.append(num_text(s, cx, 0, sysname, box_w=cu * U, mode="inherit"))
    return (sid, title, desc, n * cu * U, 3 * U, out)


# Font / direction families that actually differ. Western, Greek, Roman and
# Slavonic all use Noto Serif, LTR, so they share one Latin-script cell.
# Arabic-Indic and Persian share Noto Naskh Arabic with LTR digit direction.
# Hebrew (Noto Serif Hebrew, RTL) and Arabic letter-numerals / abjad
# (Noto Naskh Arabic, RTL) each need their own piece.
PLACE_FAMILIES = [
    # (id, label, STYLE key used for font + direction, description of who it covers)
    ("latin",   "Latin / Greek / Slavonic", "western",
     "Noto Serif, left to right. Use for Western digits, Roman letters, Greek letter-numerals and Church Slavonic."),
    ("arabic",  "Arabic-Indic / Persian",  "arabic",
     "Noto Naskh Arabic, left-to-right digits. Use for Arabic-Indic ٠–٩ and the Persian ۴ ۵ ۶."),
    ("hebrew",  "Hebrew",                  "hebrew",
     "Noto Serif Hebrew, right to left. Use for Hebrew letter-numerals."),
    ("abjad",   "Arabic abjad (RTL)",      "abjad",
     "Noto Naskh Arabic, right to left. Use for Arabic abjad letter-numerals."),
]
CELL_SIZES = (1, 2, 3, 4, 6, 8)
EDIT = "drop, Shift+Alt+D to unlink, then edit text"


def placeholder_item(fid, label, sysname, n, covers):
    """An n-square-wide, 3-square-tall cell holding a generic #, for editing after unlinking."""
    w_, h_, bits, _b = t.tall_cells(n, merged=True) if n > 1 else t.tall_cells(1, merged=False)
    out = list(bits)
    out.append(num_text("#", n * U / 2, 0, sysname, box_w=n * U, mode="inherit"))
    sq = "square" if n == 1 else "squares"
    return (f"num-{fid}-{n}", f"{label} {n}-square cell · {EDIT}",
            f"{label} number cell, {n} {sq} wide and 3 squares tall, holding a generic # placeholder. "
            f"{covers} A symbol's text cannot be edited in place: drop it, press Shift+Alt+D to unlink, "
            f"then edit the text with the Text tool (T). "
            f"Text fill is unset: set Fill on the clone (e.g. #E9EDF2 + stroke #9AA8B8) for a tracing guide.",
            n * U, 3 * U, out)


def symbol_items():
    items = []
    tail = " Text fill is unset: set Fill on the clone (e.g. #E9EDF2 + stroke #9AA8B8) for a tracing guide."
    for fid, label, sysname, covers in PLACE_FAMILIES:
        for n in CELL_SIZES:
            items.append(placeholder_item(fid, label, sysname, n, covers))
    # mark pieces (single fixed glyphs — these are the marks themselves, not letter/number cells)
    marks = [("keraia", nm.KERAIA, "greek", "Greek keraia (numeral sign)"),
             ("lower-numeral", nm.LOWER_NUMERAL, "greek", "Greek lower sign (thousands)"),
             ("geresh", nm.GERESH, "hebrew", "Hebrew geresh"),
             ("gershayim", nm.GERSHAYIM, "hebrew", "Hebrew gershayim"),
             ("thousands", nm.THOUSANDS, "slavonic", "Slavonic thousands sign")]
    for key, ch, sysname, ttl in marks:
        items.append(_strip(sysname, [ch], f"num-mark-{key}", ttl, f"{ttl} in a tall cell." + tail))
    # Roman vinculum bar and titlo as drawn pieces
    bar = [t.line(0.1 * U, 0.55 * U, 1.9 * U, 0.55 * U, stroke=t.C_LETTER, sw=1.6, cap="round")]
    items.append(("num-vinculum", "Vinculum bar (2u)", "A drawn bar for the top of a Roman numeral: multiply by 1000.",
                  2 * U, U, bar))
    titlo = [f'<path d="M {fmt(0.1 * U)} {fmt(0.62 * U)} Q {fmt(0.55 * U)} {fmt(0.28 * U)} {fmt(U)} {fmt(0.5 * U)} '
             f'T {fmt(1.9 * U)} {fmt(0.38 * U)}" style="fill:none;stroke:{t.C_LETTER};stroke-width:1.5;stroke-linecap:round" />']
    items.append(("num-titlo", "Titlo (2u)", "A drawn titlo line to put over a Church Slavonic numeral.", 2 * U, U, titlo))
    # Empty tracing cells (the writing cells of the same widths are already in the placeholder set).
    # 11 squares is the only empty writing width not already covered.
    for k in (4, 6, 8, 11):
        w_, h_, bits, _b = t.tall_cells(k, kind="tracing", merged=True)
        items.append((f"num-compose-{k}-trace", f"Number cell, tracing ({k})",
                      f"A merged dashed {k}-square empty cell for a tracing number (no text).",
                      w_, h_, bits))
    w_, h_, bits, _b = t.tall_cells(11, merged=True)
    items.append(("num-compose-11", "Number cell (11)",
                  "A merged 11-square-wide, 3-square-tall empty cell for writing one long number.",
                  w_, h_, bits))
    # transliteration pieces: a letter cell with a romanization label beside it, and the label on its own
    def label_cell(x, y, w, h):
        return [t.rect(x, y, w, h, fill="#FFFFFF", stroke=t.C_BORDER, sw=0.8),
                t.text(x + w / 2, y + h * 0.68, "#", size=0.46 * U, fill=t.C_LETTER, weight="700", anchor="middle")]
    lw, lh, lbits, _b = t.tall_cells(1, merged=False)
    pair = list(lbits)
    pair.append(num_text("#", U / 2, 0, "western", box_w=U, mode="inherit"))
    pair += label_cell(U + 4, (lh - 0.9 * U) / 2, 1.8 * U, 0.9 * U)
    items.append(("translit-pair", f"Letter + romanization cell · {EDIT}",
                  "A one-square letter cell with a # placeholder and a label cell beside it, also holding #. "
                  "Drop it, press Shift+Alt+D to unlink, then edit each # with the Text tool (T): the letter on the "
                  "left, its romanization on the right.", U + 4 + 1.8 * U, lh, pair))
    items.append(("translit-label", f"Romanization label cell · {EDIT}",
                  "A small label cell holding #, for the romanization or scheme name. Drop it, press Shift+Alt+D to "
                  "unlink, then edit the text.", 1.8 * U, 0.9 * U, label_cell(0, 0, 1.8 * U, 0.9 * U)))
    return items


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def all_pages():
    pages = []
    pages += stroke_pages()
    pages += [("13_numerals_reference_1", reference_page(1)), ("13_numerals_reference_2", reference_page(2)),
              ("13_numerals_examples", examples_page()), ("13_numerals_roman_chart", roman_chart()),
              ("13_numerals_notes_1", notes_page(0)), ("13_numerals_notes_2", notes_page(1))]
    pages += practice_pages()
    return pages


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
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "scratch" / "numerals"
    ps = build(out)
    print(len(ps), "pages ->", out)
