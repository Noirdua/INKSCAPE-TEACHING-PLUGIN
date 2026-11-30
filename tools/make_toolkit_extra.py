#!/usr/bin/env python3
"""Extra toolkit pages: Arabic joined forms, vowel marks, stroke-order
reference sheets, full-page grid; plus the Arabic forms symbol library."""

from __future__ import annotations

import math
import unicodedata
from pathlib import Path

import make_template as mt
import make_toolkit_pages as P
import make_worksheet as mw
import stroke_data as sd
import stroke_render as sr
import toolkit_lib as t
from toolkit_lib import U, fmt, esc

ZWJ = "\u200d"
X0, X1, CW, Y0, YB = P.X0, P.X1, P.CW, P.Y0, P.Y_BOTTOM
place = P.place
label = P.label


def base_chars(s):
    return [c for c in s if c != ZWJ and not unicodedata.category(c).startswith("M") and not c.isspace()]


def glyph_text(s, cx, cell_top, u, box_w, *, script, mode, max_w=0.8, size_scale=1.0,
               baseline_u=None):
    css, fpath, rtl, ref, ref_h, default_base = mw.SCRIPTS[script]
    size = ref_h / mw.glyph_height_em(fpath, ref) * u * size_scale
    w_em = 0.0
    cmap = mw.font(fpath).getBestCmap()
    for c in base_chars(s):
        if ord(c) in cmap:
            w_em += mw.glyph_width_em(fpath, c)
        else:
            w_em += 0.55  # generic placeholder such as #
    if w_em * size > max_w * box_w and w_em > 0:
        size = max_w * box_w / w_em
    first = css.split(",")[0].strip()
    if "#" in s and first != "Noto Sans":
        # '#' is missing from Noto Naskh / Noto Serif Hebrew (and "Noto Sans Arabic"
        # must not count as "Noto Sans"). Put Noto Sans first so the placeholder
        # renders and validate() is happy. After unlinking, the user types a letter
        # and can set the script font in Text and Font.
        css = "Noto Sans, " + css
    if baseline_u is None:
        baseline_u = default_base
    y = cell_top + baseline_u * u
    if mode == "trace":
        style = f"fill:{t.C_TRACE_FILL};stroke:{t.C_TRACE_STROKE};stroke-width:{fmt(0.45 * t.PT)};stroke-linejoin:round"
    elif mode == "inherit":
        style = None
    else:
        style = f"fill:{t.C_LETTER}"
    d = ' direction="rtl" unicode-bidi="isolate"' if rtl else ""
    sa = f' style="{style}"' if style else ""
    return (f'<text class="ms-glyph" x="{fmt(cx)}" y="{fmt(y)}" text-anchor="middle" font-family="{css}" '
            f'font-size="{fmt(size)}"{d}{sa}>{esc(s)}</text>')


def doc(name, title, desc, layers, short, defs=""):
    return t.svg_doc(w=t.PAGE_W, h=t.PAGE_H, title=title, desc=desc, layers=layers,
                     template=(name, short, "manuscript teaching worksheet"), body_extra=defs)


def ar_text(x, y, s, size, **kw):
    kw.setdefault("fill", t.C_SUB)
    return t.text(x, y, s, size=size, font=t.FONT_ARABIC, rtl=True, **kw)


# ---------------------------------------------------------------------------
# 1. Arabic joined forms
# ---------------------------------------------------------------------------
AR_NAMES = dict(zip(mt.ARABIC_LETTERS, mt.ARABIC_NAMES))
NON_CONNECTING = list("ادذرزو")
CONNECTING = [c for c in sd.ARABIC_HIJAI if c not in NON_CONNECTING]
FORM_LABELS = [("Isolated", "منفردة"), ("Initial", "أول الكلمة"), ("Medial", "وسط الكلمة"), ("Final", "آخر الكلمة")]


def forms_of(ch):
    if ch in NON_CONNECTING or ch == "لا":
        return [ch, ch, ZWJ + ch, ZWJ + ch]
    return [ch, ch + ZWJ, ZWJ + ch + ZWJ, ZWJ + ch]


def arabic_forms_page(letters, page_no, pages, subtitle, non_connecting=False):
    head = P.frame_layer("Arabic Letter Forms", None, [("Name", 2.4), ("Date", 1.3), ("Group", 1.6), ("Page", 0.6)])
    head.append(t.text(X1, t.MARGIN + 12, subtitle, size=7.5 * t.PT, fill=t.C_LABEL, anchor="end"))
    head.append(t.text(X1 - 8, P.Y_HEAD + 1.5 * U - 12, f"{page_no} / {pages}", size=9 * t.PT, fill=t.C_SUB, anchor="end"))
    total = 31 * U
    xs = X0 + (CW - total) / 2
    lab_r = xs + total
    grp_r = [xs + 27 * U - k * 7 * U for k in range(4)]
    cells, glyphs, labels, tints = [], [], [], []
    head_h = 28
    note_h = 16 if non_connecting else 8
    n = len(letters)
    row_h = (YB - note_h - (Y0 + head_h)) / n
    # header row
    for k, (en, ar) in enumerate(FORM_LABELS):
        cx = grp_r[k] - 3 * U
        labels.append(label(cx, Y0 + 8, en, anchor="middle", size=7 * t.PT, fill=t.C_TITLE))
        labels.append(ar_text(cx, Y0 + 20, ar, 8 * t.PT, anchor="middle"))
        for j, sub in enumerate(("model", "trace", "write")):
            labels.append(t.text(grp_r[k] - (j + 0.5) * 2 * U, Y0 + 26, sub, size=6.3 * t.PT, fill=t.C_LABEL, anchor="middle"))
    labels.append(label(lab_r, Y0 + 8, "Letter", anchor="end", size=7 * t.PT, fill=t.C_TITLE))
    y = Y0 + head_h + (row_h - 3 * U) / 2
    for ch in letters:
        forms = forms_of(ch)
        for k, f in enumerate(forms):
            r = grp_r[k]
            if non_connecting and k in (1, 2):
                tints.append(t.rect(r - 6 * U, y, 6 * U, 3 * U, fill=t.C_PARCH))
            for j, kind in enumerate(("writing", "tracing", "writing")):
                w_, h_, b, _ = t.tall_cells(2, kind=kind, merged=True)
                cells += place(b, r - (j + 1) * 2 * U, y)
            glyphs.append(glyph_text(f, r - U, y, U, 2 * U, script="arabic", mode="model",
                                     baseline_u=t.TALL_BASE_U))
            glyphs.append(glyph_text(f, r - 3 * U, y, U, 2 * U, script="arabic", mode="trace",
                                     baseline_u=t.TALL_BASE_U))
        mid = y + 1.5 * U
        glyphs.append(ar_text(lab_r - 4, mid + 2, ch, 15 * t.PT, fill=t.C_LETTER, anchor="start"))
        nm = AR_NAMES.get(ch, "لام ألف" if ch == "لا" else "")
        glyphs.append(ar_text(lab_r - 4, mid + 16, nm, 8 * t.PT, anchor="start"))
        y += row_h
    if non_connecting:
        labels.append(t.text(X0, YB - 6, "These six letters never join to the letter after them (on their left). "
                             "Initial = isolated and medial = final (shaded). Lam-alif is the required lam + alif ligature.",
                             size=7.5 * t.PT, fill=t.C_SUB))
    return doc("Manuscript – Arabic Letter Forms", f"Arabic Letter Forms ({page_no}/{pages})",
               "Arabic isolated, initial, medial and final forms (Noto Naskh Arabic, shaped with ZWJ) "
               "in 3-square-tall cells, with model, tracing and blank practice.",
               [("layer-frame", "Frame & header", head), ("layer-tint", "Shading", tints),
                ("layer-cells", "Writing cells", cells), ("layer-glyphs", "Letters & tracing guides", glyphs),
                ("layer-labels", "Labels", labels)],
               "Arabic joined forms practice")


def arabic_forms_pages():
    groups = [CONNECTING[0:6], CONNECTING[6:12], CONNECTING[12:17], CONNECTING[17:22]]
    out = []
    pages = 5
    for i, g in enumerate(groups):
        out.append((f"09_arabic_forms_{i + 1}", arabic_forms_page(g, i + 1, pages, "Letters that join on both sides · hijāʾī order")))
    out.append(("09_arabic_forms_5", arabic_forms_page(NON_CONNECTING + ["لا"], 5, pages, "Non-connecting letters and lam-alif", True)))
    return out


# ---------------------------------------------------------------------------
# 2. Vowel marks
# ---------------------------------------------------------------------------
HEB_VOWELS = [
    ("קָמָץ", "Kamatz", "a", "\u05B8", "במל"),
    ("פַּתָח", "Patach", "a", "\u05B7", "במל"),
    ("צֵירֵי", "Tsere", "e", "\u05B5", "במל"),
    ("סֶגּוֹל", "Segol", "e", "\u05B6", "במל"),
    ("חִירִיק", "Hiriq", "i", "\u05B4", "במל"),
    ("חוֹלָם", "Holam", "o", "\u05B9", "במו"),
    ("קֻבּוּץ", "Kubutz", "u", "\u05BB", "במל"),
    ("שׁוּרוּק", "Shuruk", "u", "\u05BC", "ווו"),
    ("שְׁוָא", "Sheva", "silent / ə", "\u05B0", "במל"),
    ("חֲטַף פַּתָח", "Hataf patach", "a", "\u05B2", "אהע"),
    ("חֲטַף סֶגּוֹל", "Hataf segol", "e", "\u05B1", "אהע"),
    ("חֲטַף קָמָץ", "Hataf kamatz", "o", "\u05B3", "אחע"),
    ("דָּגֵשׁ", "Dagesh", "b k p (hard)", "\u05BC", "בכפ"),
]
AR_VOWELS = [
    ("فَتْحَة", "Fatha", "a", "\u064E", "بتن"),
    ("كَسْرَة", "Kasra", "i", "\u0650", "بتن"),
    ("ضَمَّة", "Damma", "u", "\u064F", "بتن"),
    ("سُكُون", "Sukun", "no vowel", "\u0652", "بتن"),
    ("شَدَّة", "Shadda", "double", "\u0651", "بتن"),
    ("تَنْوِين فَتْح", "Fathatan", "-an", "\u064B", "بتن"),
    ("تَنْوِين كَسْر", "Kasratan", "-in", "\u064D", "بتن"),
    ("تَنْوِين ضَمّ", "Dammatan", "-un", "\u064C", "بتن"),
    ("مَدَّة", "Madda", "ā (on alif)", "\u0653", "ااا"),
]


def vowel_cells(n, cw, kind="writing", *, body=U, band=0.75 * U):
    """n vowel cells of width cw: mark band, body, mark band."""
    w = n * cw
    top, body_h = band, body
    h = top + body_h + band
    bits = []
    # invisible full-cell frame for the overflow checker (includes mark bands)
    bits.append(t.rect(0, 0, w, h, extra=t.CELL_ATTR))
    if kind == "writing":
        bits.append(t.rect(0, top, w, body_h, stroke=t.C_OUTER, sw=t.SW_OUTER))
        if n > 1:
            bits.append(t.path(" ".join(f"M {fmt(i * cw)} {fmt(top)} V {fmt(top + body_h)}" for i in range(1, n)),
                               stroke=t.C_BORDER, sw=t.SW_CELL))
        if cw > U * 1.5:
            bits.append(t.path(" ".join(f"M {fmt(i * cw + cw / 2)} {fmt(top)} V {fmt(top + body_h)}" for i in range(n)),
                               stroke=t.C_FAINT, sw=t.SW_MID, dash=t.MID_DASH))
        if body_h > 1.5 * U:
            # 3-row midlines inside a 2-square body (half-cell guides)
            for k in (0.5, 1.0, 1.5):
                yy = top + k * (body_h / 2)
                bits.append(t.path(f"M 0 {fmt(yy)} H {fmt(w)}",
                                   stroke=t.C_HELPER if k == 1.0 else t.C_FAINT,
                                   sw=t.SW_CELL if k == 1.0 else t.SW_MID,
                                   dash=None if k == 1.0 else t.MID_DASH))
        else:
            bits.append(t.path(f"M 0 {fmt(top + body_h / 2)} H {fmt(w)}", stroke=t.C_HELPER, sw=t.SW_MID))
    else:
        for i in range(n):
            bits.append(t.rect(i * cw, top, cw, body_h, stroke=t.C_PAD, sw=t.SW_CELL, dash=t.TRACE_DASH))
        if body_h > 1.5 * U:
            for k in (0.5, 1.0, 1.5):
                yy = top + k * (body_h / 2)
                bits.append(t.path(f"M 0 {fmt(yy)} H {fmt(w)}", stroke=t.C_FAINT, sw=t.SW_MID, dash=t.MID_DASH))
    bits.append(t.path(f"M 0 0 H {fmt(w)} M 0 {fmt(h)} H {fmt(w)}", stroke=t.C_PAD, sw=t.SW_PADG, dash=t.PAD_DASH))
    bits.append(t.path(" ".join(f"M {fmt(i * cw)} 0 V {fmt(top)} M {fmt(i * cw)} {fmt(top + body_h)} V {fmt(h)}" for i in range(n + 1)),
                       stroke=t.C_FAINT, sw=t.SW_GRID * 1.4, dash=t.MID_DASH))
    return w, h, bits


def vowel_geom(script):
    """body height, band height, baseline from cell top, size_scale."""
    if script == "hebrew":
        return 1.25 * U, 0.70 * U, 0.70 + 0.95, 1.0
    return 2 * U, 0.60 * U, 0.60 + 1.25, 0.90


def vowel_page(script, rows, page_no, pages):
    heb = script == "hebrew"
    cw = U if heb else 2 * U
    body, band, base_u, scale = vowel_geom(script)
    cell_h = body + 2 * band
    n_ref, n_trace, n_blank = (3, 12, 9) if heb else (3, 5, 4)
    title = "Hebrew Vowel Marks · Nikud" if heb else "Arabic Vowel Marks · Harakat"
    head = P.frame_layer(title, None, [("Name", 2.4), ("Date", 1.3), ("Lesson #", 0.9), ("Page", 0.6)])
    head.append(t.text(X1 - 8, P.Y_HEAD + 1.5 * U - 12, f"{page_no} / {pages}", size=9 * t.PT, fill=t.C_SUB, anchor="end"))
    sub = "Marks sit in the bands above and below the letter" + ("" if heb else " · Noto Naskh Arabic")
    head.append(t.text(X1, t.MARGIN + 12, sub, size=7.5 * t.PT, fill=t.C_LABEL, anchor="end"))
    total = 6 * U + 0.5 * U + (n_ref + n_trace + n_blank) * cw + 2 * U
    xs = X0 + (CW - total) / 2
    lab_r = xs + total
    ref_r = lab_r - 6.5 * U
    tr_r = ref_r - n_ref * cw - U
    bl_r = tr_r - n_trace * cw - U
    cells, glyphs, labels = [], [], []
    for txt_, r, n in (("reference", ref_r, n_ref), ("trace", tr_r, n_trace), ("write", bl_r, n_blank)):
        labels.append(label(r - n * cw / 2, Y0 + 8, txt_, anchor="middle", size=6.5 * t.PT))
    y = Y0 + 14
    step = cell_h + 0.2 * U
    for native, en, sound, mark, samples in rows:
        for r, n, kind in ((ref_r, n_ref, "writing"), (tr_r, n_trace, "tracing"), (bl_r, n_blank, "writing")):
            w_, h_, b = vowel_cells(n, cw, kind, body=body, band=band)
            cells += place(b, r - w_, y)
        sample_forms = []
        for c in samples:
            if en == "Madda":
                sample_forms.append("آ")
            else:
                sample_forms.append(c + mark)
        for i, s_ in enumerate(sample_forms):
            glyphs.append(glyph_text(s_, ref_r - (i + 0.5) * cw, y, U, cw, script=script, mode="model",
                                     size_scale=scale, baseline_u=base_u))
        for i in range(n_trace):
            s_ = sample_forms[i % len(sample_forms)]
            glyphs.append(glyph_text(s_, tr_r - (i + 0.5) * cw, y, U, cw, script=script, mode="trace",
                                     size_scale=scale, baseline_u=base_u))
        font = t.FONT_HEBREW if heb else t.FONT_ARABIC
        mid = y + cell_h / 2
        glyphs.append(t.text(lab_r, mid - 2, native, size=11 * t.PT, fill=t.C_TITLE, font=font, rtl=True, anchor="start"))
        labels.append(t.text(lab_r, mid + 12, en, size=8 * t.PT, fill=t.C_TITLE, anchor="end", weight="700"))
        labels.append(t.text(lab_r, mid + 24, sound, size=7 * t.PT, fill=t.C_LABEL, anchor="end"))
        y += step
    free = int((YB - 22 - y) // step)
    if free > 0:
        labels.append(label(lab_r, y + 9, "Free practice", anchor="end", size=6.5 * t.PT))
        nfree = int((lab_r - xs) // cw)
        for i in range(free):
            w_, h_, b = vowel_cells(nfree, cw, body=body, band=band)
            cells += place(b, lab_r - w_, y + 14 + i * step)
    if not heb:
        labels.append(t.text(X0, YB - 6, "Tanwin fatha is usually written over an extra alif at the end of a word; madda appears on alif only.",
                             size=7 * t.PT, fill=t.C_LABEL))
    else:
        labels.append(t.text(X0, YB - 6, "Shuruk is a dot inside vav; holam is shown on bet, mem and vav (holam male). Hataf vowels appear mainly under the guttural letters alef, he, het and ayin.",
                             size=7 * t.PT, fill=t.C_LABEL))
    nm = "Hebrew Nikud" if heb else "Arabic Harakat"
    return doc(f"Manuscript – {nm}", f"{title} ({page_no}/{pages})",
               f"{nm} practice: mark name, reference samples, tracing and blank cells with mark bands above and below.",
               [("layer-frame", "Frame & header", head), ("layer-cells", "Vowel cells", cells),
                ("layer-glyphs", "Letters & tracing guides", glyphs), ("layer-labels", "Labels", labels)],
               f"{nm} practice with mark bands")


def vowel_pages():
    return [
        ("10_nikud_1", vowel_page("hebrew", HEB_VOWELS[:7], 1, 2)),
        ("10_nikud_2", vowel_page("hebrew", HEB_VOWELS[7:], 2, 2)),
        ("11_harakat_1", vowel_page("arabic", AR_VOWELS[:5], 1, 2)),
        ("11_harakat_2", vowel_page("arabic", AR_VOWELS[5:], 2, 2)),
    ]


# ---------------------------------------------------------------------------
# 3. Stroke-order reference sheets
# ---------------------------------------------------------------------------
RU_NAMES = ["а", "бэ", "вэ", "гэ", "дэ", "е", "ё", "жэ", "зэ", "и", "и краткое", "ка", "эль", "эм", "эн", "о", "пэ",
            "эр", "эс", "тэ", "у", "эф", "ха", "цэ", "че", "ша", "ща", "твёрдый знак", "ы", "мягкий знак", "э", "ю", "я"]
STROKE_TITLES = {
    "hebrew": ("Hebrew block", t.FONT_HEBREW), "arabic": ("Arabic isolated forms", t.FONT_ARABIC),
    "greek_upper": ("Greek capitals", t.FONT_SERIF), "greek_lower": ("Greek small letters", t.FONT_SERIF),
    "cyrillic_upper": ("Cyrillic capitals", t.FONT_SERIF), "cyrillic_lower": ("Cyrillic small letters", t.FONT_SERIF),
    "latin_upper": ("Latin capitals", t.FONT_SERIF), "latin_lower": ("Latin small letters", t.FONT_SERIF),
}


def stroke_name(key, ch, i):
    if key == "hebrew":
        return dict(zip(mt.HEBREW_LETTERS, mt.HEBREW_NAMES)).get(ch, "")
    if key == "arabic":
        return AR_NAMES.get(ch, "")
    if key.startswith("greek"):
        up = list("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")
        gr = dict(zip(mt.GREEK_UPPER, mt.GREEK_NAMES)) | dict(zip(mt.GREEK_LOWER, mt.GREEK_NAMES))
        return "τελικό σίγμα" if ch == "ς" else gr.get(ch, "")
    if key.startswith("cyrillic"):
        return RU_NAMES[i] if i < len(RU_NAMES) else ""
    lat = dict(zip(mt.LATIN_UPPER, mt.LATIN_NAMES)) | dict(zip(mt.LATIN_LOWER, mt.LATIN_NAMES))
    return lat.get(ch, "")


def stroke_sheet(key):
    letters, _, rtl = sd.SETS[key]
    title, font = STROKE_TITLES[key]
    head = P.frame_layer(f"Stroke Order · {title}", None, [("Name", 2.4), ("Date", 1.3), ("Script", 1.2), ("Lesson #", 0.9)])
    head.append(t.text(X1, t.MARGIN + 12, "Approximate guides · " + ("right to left" if rtl else "left to right"),
                       size=7.5 * t.PT, fill=t.C_LABEL, anchor="end"))
    n = len(letters)
    cols = 7 if n <= 28 else 9
    rows = math.ceil(n / cols)
    legend_h = 22
    cw = CW / cols
    ch_ = (YB - Y0 - legend_h) / rows
    # 3-square-tall (often 3x3) cell, unit sized to fit the frame
    u_sq = min((cw - 8) / 3, (ch_ - 26) / 3)
    frames, cells, guides, labels = [], [], [], []
    rtl_font = rtl
    for i, c in enumerate(letters):
        r, k = divmod(i, cols)
        if rtl:
            k = cols - 1 - k
        x = X0 + k * cw
        y = Y0 + r * ch_
        frames.append(t.rect(x + 2, y + 2, cw - 4, ch_ - 4, fill="#FFFFFF", stroke=t.C_FAINT, sw=0.4 * t.PT, rx=3))
        cell = 3 * u_sq
        bx = x + (cw - cell) / 2
        by = y + 20 + (ch_ - 22 - cell) / 2
        w_, h_, b, base = t.tall_cells(3, u=u_sq)
        cells += place(b, bx, by)
        guides += sr.stroke_guide(c, bx, by, u_sq, base=base, clip=(bx, by, bx + cell, by + cell))
        nm = stroke_name(key, c, i)
        if rtl:
            labels.append(t.text(x + cw - 8, y + 17, c, size=12 * t.PT, fill=t.C_LETTER, font=font, rtl=True, anchor="start"))
            labels.append(t.text(x + 8, y + 15, nm, size=7.5 * t.PT, fill=t.C_SUB, font=font, rtl=True, anchor="end"))
        else:
            labels.append(t.text(x + 8, y + 17, c, size=12 * t.PT, fill=t.C_LETTER, font=font))
            labels.append(t.text(x + cw - 8, y + 15, nm, size=7 * t.PT, fill=t.C_SUB, font=font, anchor="end"))
    ly = YB - 6
    lx = X0
    labels.append(t.circle(lx + 4, ly - 3, 2.4, fill=sr.COLORS[0]))
    labels.append(t.text(lx + 12, ly, "start", size=7.5 * t.PT, fill=t.C_SUB))
    labels.append(t.circle(lx + 56, ly - 3, 5.5, fill="#FFFFFF", stroke=sr.COLORS[0], sw=0.5 * t.PT))
    labels.append(t.text(lx + 56, ly - 0.5, "1", size=6.5, fill=sr.COLORS[0], anchor="middle", weight="700"))
    labels.append(t.text(lx + 66, ly, "stroke order", size=7.5 * t.PT, fill=t.C_SUB))
    labels.append(f'<path d="M {fmt(lx + 140)} {fmt(ly - 3)} H {fmt(lx + 162)}" style="fill:none;stroke:{sr.COLORS[0]};stroke-width:1.6;marker-end:url(#sg-arrow-0)" />')
    labels.append(t.text(lx + 172, ly, "direction  ·  dots are lifted strokes  ·  these are approximate classroom guides; conventions vary by school and teacher",
                         size=7.5 * t.PT, fill=t.C_SUB))
    return doc(f"Manuscript – Stroke Order ({title})", f"Stroke Order · {title}",
               f"Approximate stroke-order guides for {title}: numbered strokes, start dots, direction arrows.",
               [("layer-frame", "Frame & header", head), ("layer-frames", "Cell frames", frames),
                ("layer-cells", "Letter squares", cells), ("layer-guides", "Stroke guides", guides),
                ("layer-labels", "Labels", labels)],
               f"Stroke-order reference: {title}", defs=sr.marker_defs())


def stroke_pages():
    return [(f"12_stroke_{k}", stroke_sheet(k)) for k in sd.SETS]


# ---------------------------------------------------------------------------
# 6. Full-page grid
# ---------------------------------------------------------------------------
SAFE_IN = 0.25


def full_grid(padded=False):
    W, H = t.PAGE_W, t.PAGE_H
    safe = SAFE_IN * t.DPI
    cols = int((W - 2 * safe) // U)
    if padded:
        rows = int(((H - 2 * safe) / U - 0.5) // 1.5)
        gh = (rows * 1.5 + 0.5) * U
    else:
        rows = int((H - 2 * safe) // U)
        gh = rows * U
    gw = cols * U
    ox, oy = (W - gw) / 2, (H - gh) / 2
    if padded:
        w_, h_, b, _ = t.cells_block(cols, rows, padded=True)
        squares = place(b, ox, oy)
        helpers = []
    else:
        squares = [
            t.path(" ".join(f"M {fmt(ox + i * U)} {fmt(oy)} V {fmt(oy + gh)}" for i in range(1, cols)), stroke=t.C_BORDER, sw=t.SW_CELL),
            t.path(" ".join(f"M {fmt(ox)} {fmt(oy + j * U)} H {fmt(ox + gw)}" for j in range(1, rows)), stroke=t.C_BORDER, sw=t.SW_CELL),
            t.rect(ox, oy, gw, gh, stroke=t.C_OUTER, sw=t.SW_OUTER),
        ]
        helpers = [
            t.path(" ".join(f"M {fmt(ox + (i + 0.5) * U)} {fmt(oy)} V {fmt(oy + gh)}" for i in range(cols)), stroke=t.C_HELPER, sw=t.SW_MID),
            t.path(" ".join(f"M {fmt(ox)} {fmt(oy + (j + 0.5) * U)} H {fmt(ox + gw)}" for j in range(rows)), stroke=t.C_HELPER, sw=t.SW_MID),
        ]
    desc = (f"Full-page grid: {cols} x {rows} {'padded rows' if padded else 'squares'} of 11/36 in, "
            f"grid {gw / t.DPI:.3f} x {gh / t.DPI:.3f} in, centred; margins {ox / t.DPI:.3f} in (sides), {oy / t.DPI:.3f} in (top/bottom).")
    layers = [("layer-squares", "Squares", squares)]
    if helpers:
        layers.append(("layer-helpers", "Helper midlines (hidden)", helpers, True))
    nm = "Full Grid" + (" (padded rows)" if padded else "")
    return doc(f"Manuscript – {nm}", nm, desc, layers, "Edge-to-edge 11/36 in squares"), (cols, rows, gw, gh, ox, oy)


# ---------------------------------------------------------------------------
# Symbols: Arabic forms strips (+ lam-alif)
# ---------------------------------------------------------------------------
AR_TRANSLIT = dict(zip(sd.ARABIC_HIJAI, ["alif", "ba", "ta", "tha", "jim", "ḥa", "kha", "dal", "dhal", "ra", "zay",
    "sin", "shin", "ṣad", "ḍad", "ṭa", "ẓa", "ʿayn", "ghayn", "fa", "qaf", "kaf", "lam", "mim", "nun", "ha", "waw", "ya"]))


def _form_strip(kinds, sid, title, desc, labels):
    """A 4-cell RTL strip. kinds is a list of 4 form keys used only for comments;
    the visible text is a # with the matching ZWJ / tatweel so shaping stays correct."""
    TATWEEL = "\u0640"  # tatweel (kashida): a visible joining stem
    # Isolated, initial, medial, final — right to left in the strip.
    # Isolated: bare #. Initial: #+ZWJ (joins to the left). Medial: ZWJ+#+ZWJ.
    # Final: ZWJ+#. A short tatweel is added next to the joiner so the join is visible.
    texts = ["#", "#" + ZWJ + TATWEEL, TATWEEL + ZWJ + "#" + ZWJ + TATWEEL, TATWEEL + ZWJ + "#"]
    bits = []
    for k, txt in enumerate(texts):
        x = (3 - k) * 2 * U
        w_, h_, b, _ = t.tall_cells(2, merged=True)
        bits += place(b, x, 0)
        bits.append(glyph_text(txt, x + U, 0, U, 2 * U, script="arabic", mode="inherit",
                               baseline_u=t.TALL_BASE_U))
        bits.append(t.text(x + U, 3 * U - 7, labels[k], size=5.5 * t.PT, fill=t.C_LABEL, anchor="middle"))
    return (sid, title, desc, 8 * U, 3 * U, bits)


def arabic_form_items():
    items = []
    EDIT = "drop, Shift+Alt+D to unlink, then edit text"
    labels = ("isolated", "initial", "medial", "final")
    items.append(_form_strip(
        ("iso", "ini", "med", "fin"),
        "ar-forms-connecting",
        f"4-form strip, connecting · {EDIT}",
        "Generic Arabic 4-form strip (isolated, initial, medial, final, right to left) in 3-square-tall, "
        "2-square-wide cells, Noto Naskh Arabic. Each cell holds a # with the matching zero-width joiner "
        "and a short tatweel so the letter takes the right shape when you unlink (Shift+Alt+D) and replace "
        "the #. For a connecting letter (beh, seen, …). Text fill is unset: set Fill on the clone "
        "(e.g. #E9EDF2 + stroke #9AA8B8) for a tracing guide.",
        labels))
    # Non-connecting letters (alif, dal, dhal, ra, zay, waw) have only isolated and final forms;
    # initial = isolated and medial = final. The joiners are only on the left of the #.
    TATWEEL = "\u0640"
    texts = ["#", "#", TATWEEL + ZWJ + "#", TATWEEL + ZWJ + "#"]
    bits = []
    for k, txt in enumerate(texts):
        x = (3 - k) * 2 * U
        w_, h_, b, _ = t.tall_cells(2, merged=True)
        bits += place(b, x, 0)
        bits.append(glyph_text(txt, x + U, 0, U, 2 * U, script="arabic", mode="inherit",
                               baseline_u=t.TALL_BASE_U))
        lab = ("isolated", "initial = isolated", "medial = final", "final")[k]
        bits.append(t.text(x + U, 3 * U - 7, lab, size=5.2 * t.PT, fill=t.C_LABEL, anchor="middle"))
    items.append(("ar-forms-nonconnecting",
                  f"4-form strip, non-connecting · {EDIT}",
                  "Generic Arabic 4-form strip for letters that do not join to the left (alif, dal, dhal, ra, zay, waw). "
                  "Isolated = initial and medial = final, each a # with a left-side joiner on the final pair. "
                  "Drop, press Shift+Alt+D to unlink, then replace the #. Text fill is unset.",
                  8 * U, 3 * U, bits))
    # lam-alif is a ligature; one 2-square cell is enough as a starting point, plus a 2-cell strip
    # of isolated + final-ish so the user has a layout for it.
    bits = []
    w_, h_, b, _ = t.tall_cells(2, merged=True)
    bits += b
    bits.append(glyph_text("#", U, 0, U, 2 * U, script="arabic", mode="inherit", baseline_u=t.TALL_BASE_U))
    items.append(("ar-forms-cell",
                  f"Arabic letter cell (2 squares) · {EDIT}",
                  "A single 3-square-tall, 2-square-wide Arabic cell holding a #, Noto Naskh Arabic, RTL. "
                  "Drop, unlink (Shift+Alt+D) and type a letter or ligature (lam-alif, …). Text fill is unset.",
                  2 * U, 3 * U, bits))
    return items


def vowel_symbol_items():
    items = []
    w, h, b = vowel_cells(1, U, body=1.25 * U, band=0.70 * U)
    items.append(("vowel-cell", "Vowel cell", "1u-wide vowel cell: 0.70u mark bands and a 1.25u body (Hebrew nikud).", w, h, b))
    w, h, b = vowel_cells(1, 2 * U, body=2 * U, band=0.60 * U)
    items.append(("vowel-cell-wide", "Vowel cell, wide", "2-square-wide, 2-square-tall body with 0.60u mark bands (Arabic harakat).", w, h, b))
    w, h, b = vowel_cells(14, U, body=1.25 * U, band=0.70 * U)
    items.append(("vowel-row-14", "Vowel row (14)", "14 Hebrew-sized vowel cells with mark bands.", w, h, b))
    w, h, b = vowel_cells(14, U, kind="tracing", body=1.25 * U, band=0.70 * U)
    items.append(("vowel-row-14-trace", "Vowel row, tracing (14)", "Dashed vowel cells for gray guide letters with marks.", w, h, b))
    w, h, b = vowel_cells(8, 2 * U, body=2 * U, band=0.60 * U)
    items.append(("vowel-row-ar", "Vowel row, Arabic (8)", "8 wide Arabic vowel cells with a 2-square body and mark bands.", w, h, b))
    return items


def build(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    pages = arabic_forms_pages() + vowel_pages() + stroke_pages()
    g, info = full_grid(False)
    gp, info_p = full_grid(True)
    pages += [("08_full_grid", g), ("08_full_grid_padded", gp)]
    paths = []
    for name, svg in pages:
        p = out_dir / f"manuscript_{name}.svg"
        p.write_text(svg, encoding="utf-8")
        paths.append(p)
    return paths, info, info_p


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "scratch" / "extra"
    paths, info, info_p = build(out)
    print(len(paths), info, info_p)
