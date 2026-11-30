#!/usr/bin/env python3
"""Generate a two-sided, Inkscape-ready manuscript practice template.

Front: script-neutral writing grid (US Letter landscape, 11 in x 8.5 in)
with square cells of 11/36 in, two columns (14+14 by default), and a
shared half-cell padding band between adjacent body rows (plus half a
cell above the first row and below the last). There is no title or
name/date bar: leftover height at the top and bottom, and the side
margins and gutter, are manuscript-style drawing grids. The writing
block is centered vertically. Row numbers are omitted.

Back: a synchronized alphabet table. 28 slots by order number (units 1-9,
tens 10-90, hundreds 100-900, plus 1000) in three side-by-side groups of 9.
There is no drawing-grid frame; a print-safe margin of 0.3 in is used so the
table can be larger. Each square holds the letter (capitals and small letters
share a cell) and its name in that script's own letters, with both capital
and lowercase spellings where the script has case. The numeric value sits at
the left of the row. Latin, Greek, Cyrillic, Hebrew, and Arabic share each
slot, and every column reads top to bottom, so no script is reversed. Latin
is by order only; Greek (isopsephy, archaic digamma/koppa/sampi, with stigma
and final sigma kept in the same square), Cyrillic (Church Slavonic numerals),
Hebrew (gematria, finals as 500-900), and Arabic (abjad) carry real values.
Print duplex, flip on the long edge (flip the sheet over the 11 in edge).

Examples:
    python3 make_template.py
    python3 make_template.py -o /path/to/dir
    python3 make_template.py --no-export
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

DPI = 96.0
PAGE_W_IN = 11.0
PAGE_H_IN = 8.5
PAGE_W = PAGE_W_IN * DPI  # 1056
PAGE_H = PAGE_H_IN * DPI  # 816
UNITS_ACROSS = 36
PT = DPI / 72.0

DEFAULT_PADDING = 0.5
DEFAULT_DRAWING_DIVS = 4
DRAWING_INSET_U = 0.5
DRAWING_BAND_U = 0.75  # fixed top/bottom mid-page bands on the BACK only, in units
TITLE_MIN_IN = 0.32  # compact title bar reserved on the BACK only
# Front: keep at least half a cell of mid-page drawing above and below the
# writing block, in addition to the 0.5-unit trim inset, so the art bands
# stay usable after auto-fitting as many shared-padded rows as possible.
MIN_FRONT_DRAW_BAND_U = 0.5
# Frozen back-page writing-frame constants (kept for compatibility).
# The back table itself no longer uses the front's drawing-grid frame;
# it fills the page inside BACK_MARGIN_IN.
BACK_ROWS = 12
BACK_PADDING = 0.5
BACK_SHARED_PADDING = False
BACK_LAYOUT = (2, 14, 4, 14, 2)
BACK_MARGIN_IN = 0.30  # print-safe margin on the back; no drawing-grid frame
BACK_TITLE_H = 22.0  # px, compact title band
NAME_PT = 8.5  # target printed size for letter names (cased scripts)
NAME_PT_MIN = 7.5  # floor when a long capital name must shrink to fit
NAME_PT_UNICAMERAL = 9.0  # Hebrew/Arabic have a single name line

PRESETS = {
    "14+14": (2, 14, 4, 14, 2),
    "13+13": (3, 13, 4, 13, 3),
    "13+14": (3, 13, 3, 14, 3),
    "14+13": (3, 14, 3, 13, 3),
}

# Print-friendly colors.
COLOR_BORDER = "#6E7F94"
COLOR_BORDER_OUTER = "#5B6C82"
COLOR_HELPER = "#A9B8C9"
COLOR_THIRDS = "#C0CDDA"
COLOR_PADDING = "#B5C2CF"
COLOR_DRAWING = "#D0D7DF"
COLOR_DRAWING_EDGE = "#C2CBD4"
COLOR_MARGIN = "#C5CBD3"
COLOR_TITLE = "#243140"
COLOR_SUB = "#4A5968"
COLOR_LABEL = "#6A7A8A"
COLOR_RULE = "#7B8B9C"
COLOR_LETTERS = "#1F2A36"
COLOR_SECTION = "#4A5968"

# Noto families (Debian fonts-noto-core + already-installed Naskh).
FONT_UI = "Noto Sans, Liberation Sans, sans-serif"
FONT_LATIN = "Noto Serif, Noto Sans, serif"
FONT_HEBREW = "Noto Serif Hebrew, Noto Sans Hebrew, serif"
FONT_ARABIC = "Noto Naskh Arabic, Noto Sans Arabic, serif"

FONT_FILES = {
    "latin": Path("/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"),
    "greek": Path("/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"),
    "cyrillic": Path("/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"),
    "hebrew": Path("/usr/share/fonts/truetype/noto/NotoSerifHebrew-Regular.ttf"),
    "arabic": Path("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"),
}

# ---------------------------------------------------------------------------
# Synchronized alphabet table (back page)
#
# 28 slots by order number: 1-9 units, 10-90 tens, 100-900 hundreds, 1000.
# Every script is written into the same slot list, top to bottom, so Alpha,
# Alef, and Alif share slot 1. Where a script has a classical numeral system
# the slot carries its real value (Hebrew gematria, Greek isopsephy, Arabic
# abjad, Church Slavonic numerals). Latin is aligned by order only.
# ---------------------------------------------------------------------------
SLOT_VALUES = [d * 10**p for p in range(3) for d in range(1, 10)] + [1000]

LATIN_UPPER = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + ["", ""]
LATIN_LOWER = list("abcdefghijklmnopqrstuvwxyz") + ["", ""]
# Greek isopsephy with archaic numerals: digamma 6, koppa 90, sampi 900.
GREEK_UPPER = list("ΑΒΓΔΕϜΖΗΘΙΚΛΜΝΞΟΠϞΡΣΤΥΦΧΨΩϠ") + [""]
GREEK_LOWER = list("αβγδεϝζηθικλμνξοπϟρστυφχψωϡ") + [""]
GREEK_ALT_UPPER = {5: "Ϛ"}  # stigma, the later form of slot 6
GREEK_ALT_LOWER = {5: "ϛ", 19: "ς"}  # stigma; final sigma under sigma
# Church Slavonic numerals (Cyrillic): 27 letters, true values 1-900.
CYRILLIC_UPPER = list("АВГДЕЅЗИѲІКЛМНѮОПЧРСТУФХѰѠЦ") + [""]
CYRILLIC_LOWER = list("авгдеѕзиѳіклмнѯопчрстуфхѱѡц") + [""]
CYRILLIC_EXTRA_UPPER = "БЖЙШЩЪЫЬЭЮЯЁ"  # modern Russian, no numeric value
CYRILLIC_EXTRA_LOWER = "бжйшщъыьэюяё"
# Hebrew: 22 letters (1-400) then the five finals as extended values 500-900.
HEBREW_LETTERS = list("אבגדהוזחטיכלמנסעפצקרשת") + list("ךםןףץ") + [""]
# Arabic: Mashriqi abjad order (أبجد هوز حطي كلمن سعفص قرشت ثخذ ضظغ).
ARABIC_LETTERS = list("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ")
ABJAD_WORDS = "أبجد هوز حطي كلمن سعفص قرشت ثخذ ضظغ"
LRM = "\u200e"

# Slots (0-based) that get the parchment tint: archaic numerals or extended
# values. Latin is tinted separately as "order only".
SPECIAL_SLOTS = {
    "greek": {5, 17, 26},
    "cyrillic": {5, 8, 9, 14, 24, 25},
    "hebrew": {22, 23, 24, 25, 26},
}

# Letter names in each script's own letters (unpointed, no romanization).
# Index-aligned with the 28 slots. An empty string means no name (or no letter).
LATIN_NAMES = [
    "a", "bee", "cee", "dee", "ee", "ef", "gee", "aitch", "i", "jay",
    "kay", "el", "em", "en", "oh", "pee", "cue", "ar", "ess", "tee",
    "you", "vee", "double-u", "ex", "wy", "zed", "", "",
]
GREEK_NAMES = [
    "αλφα", "βητα", "γαμμα", "δελτα", "εψιλον", "διγαμμα", "ζητα", "ητα", "θητα",
    "ιωτα", "καππα", "λαμβδα", "μυ", "νυ", "ξι", "ομικρον", "πι", "κοππα",
    "ρω", "σιγμα", "ταυ", "υψιλον", "φι", "χι", "ψι", "ωμεγα", "σαμπι", "",
]
CYRILLIC_NAMES = [
    "азъ", "вѣди", "глаголь", "добро", "есть", "зѣло", "земля", "иже", "ѳита",
    "ижеи", "како", "люди", "мыслите", "нашъ", "кси", "онъ", "покой", "червь",
    "рцы", "слово", "твердо", "укъ", "фертъ", "хѣръ", "пси", "омега", "цы", "",
]
HEBREW_NAMES = [
    "אלף", "בית", "גימל", "דלת", "הא", "וו", "זין", "חית", "טית",
    "יוד", "כף", "למד", "מם", "נון", "סמך", "עין", "פא", "צדי",
    "קוף", "ריש", "שין", "תו",
    "כף סופית", "מם סופית", "נון סופית", "פא סופית", "צדי סופית", "",
]
ARABIC_NAMES = [
    "ألف", "باء", "جيم", "دال", "هاء", "واو", "زاي", "حاء", "طاء",
    "ياء", "كاف", "لام", "ميم", "نون", "سين", "عين", "فاء", "صاد",
    "قاف", "راء", "شين", "تاء", "ثاء", "خاء", "ذال", "ضاد", "ظاء", "غين",
]

LATIN_NAMES_UPPER = [n.upper() if n else "" for n in LATIN_NAMES]
GREEK_NAMES_UPPER = [n.upper() if n else "" for n in GREEK_NAMES]
CYRILLIC_NAMES_UPPER = [n.upper() if n else "" for n in CYRILLIC_NAMES]

for _name, _col in (
    ("LATIN_UPPER", LATIN_UPPER), ("LATIN_LOWER", LATIN_LOWER),
    ("GREEK_UPPER", GREEK_UPPER), ("GREEK_LOWER", GREEK_LOWER),
    ("CYRILLIC_UPPER", CYRILLIC_UPPER), ("CYRILLIC_LOWER", CYRILLIC_LOWER),
    ("HEBREW_LETTERS", HEBREW_LETTERS), ("ARABIC_LETTERS", ARABIC_LETTERS),
    ("LATIN_NAMES", LATIN_NAMES), ("GREEK_NAMES", GREEK_NAMES),
    ("CYRILLIC_NAMES", CYRILLIC_NAMES), ("HEBREW_NAMES", HEBREW_NAMES),
    ("ARABIC_NAMES", ARABIC_NAMES),
    ("LATIN_NAMES_UPPER", LATIN_NAMES_UPPER),
    ("GREEK_NAMES_UPPER", GREEK_NAMES_UPPER),
    ("CYRILLIC_NAMES_UPPER", CYRILLIC_NAMES_UPPER),
):
    assert len(_col) == 28, (_name, len(_col))
assert len(SLOT_VALUES) == 28

COLOR_TINT_ORDER = "#E8EEF5"  # Latin: order only
COLOR_TINT_SPECIAL = "#F4ECDD"  # archaic or extended
COLOR_GRID_FAINT = "#D3DAE2"
COLOR_GRID_SUB = "#E1E6EC"
COLOR_HEAD_GROUP = "#DCE3EB"
COLOR_HEAD_COL = "#EDF1F5"
COLOR_NOTE = "#4A5968"

# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------


def fmt(n: float) -> str:
    s = f"{n:.6f}".rstrip("0").rstrip(".")
    return s if s and s != "-0" else "0"


def xml_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def path_from_segments(segments) -> str:
    return " ".join(segments)


def vertical_segments(xs: list[float], spans: list[tuple[float, float]]) -> str:
    parts: list[str] = []
    for y0, y1 in spans:
        for x in xs:
            parts.append(f"M {fmt(x)} {fmt(y0)} V {fmt(y1)}")
    return path_from_segments(parts)


def horizontals(ys: list[float], x0: float, x1: float) -> str:
    return path_from_segments(f"M {fmt(x0)} {fmt(y)} H {fmt(x1)}" for y in ys)


def unique_sorted(vals: list[float], ndigits: int = 6) -> list[float]:
    seen: set[float] = set()
    out: list[float] = []
    for v in sorted(vals):
        key = round(v, ndigits)
        if key not in seen:
            seen.add(key)
            out.append(v)
    return out


def grid_height_units(rows: int, padding: float, shared: bool) -> float:
    if padding <= 0:
        return float(rows)
    if shared:
        return rows * (1.0 + padding) + padding
    return rows * (1.0 + 2.0 * padding)


def row_bodies(
    y0: float, rows: int, unit: float, padding: float, shared: bool
) -> list[tuple[float, float]]:
    pad = max(padding, 0.0) * unit
    bodies: list[tuple[float, float]] = []
    if padding <= 0:
        for i in range(rows):
            top = y0 + i * unit
            bodies.append((top, top + unit))
        return bodies
    if shared:
        y = y0 + pad
        for _ in range(rows):
            bodies.append((y, y + unit))
            y += unit + pad
        return bodies
    pitch = unit + 2.0 * pad
    for i in range(rows):
        top = y0 + i * pitch + pad
        bodies.append((top, top + unit))
    return bodies


def padding_guide_ys(
    y0: float, rows: int, unit: float, padding: float, shared: bool
) -> list[float]:
    if padding <= 0 or rows < 1:
        return []
    pad = padding * unit
    bodies = row_bodies(y0, rows, unit, padding, shared)
    if shared:
        return unique_sorted([bodies[0][0] - pad, bodies[-1][1] + pad])
    ys: list[float] = []
    for body_top, body_bot in bodies:
        ys.append(body_top - pad)
        ys.append(body_bot + pad)
    return unique_sorted(ys)


def max_front_rows(padding: float, shared: bool, unit: float) -> int:
    """Rows that fit under the trim inset plus a usable top/bottom drawing band."""
    reserved = (DRAWING_INSET_U * 2 + MIN_FRONT_DRAW_BAND_U * 2) * unit
    available = PAGE_H - reserved
    if available < unit:
        return 0
    avail_u = available / unit
    if padding <= 0:
        return int(avail_u)
    if shared:
        return int((avail_u - padding) // (1.0 + padding))
    return int(avail_u // (1.0 + 2.0 * padding))


@dataclass
class PageFrame:
    """Shared landscape frame used by both sides so borders register on duplex."""

    unit: float
    left_u: int
    col_a_u: int
    gutter_u: int
    col_b_u: int
    right_u: int
    rows: int
    padding: float
    shared_padding: bool
    x_a: float
    x_gutter: float
    x_b: float
    x_right: float
    inset: float
    band_h: float
    title_y0: float
    title_h: float
    content_y0: float
    content_h: float
    content_y1: float
    bottom_draw_y: float
    top_draw_y: float


def build_frame(
    *,
    left_u: int,
    col_a_u: int,
    gutter_u: int,
    col_b_u: int,
    right_u: int,
    rows: int,
    padding: float,
    shared_padding: bool,
    units_across: int = UNITS_ACROSS,
) -> PageFrame:
    total = left_u + col_a_u + gutter_u + col_b_u + right_u
    if total != units_across:
        raise ValueError(
            f"Units must sum to {units_across}, got {total} "
            f"({left_u}+{col_a_u}+{gutter_u}+{col_b_u}+{right_u})"
        )
    if min(left_u, col_a_u, gutter_u, col_b_u, right_u) < 0:
        raise ValueError("Layout units cannot be negative")
    if col_a_u < 1 or col_b_u < 1 or rows < 1:
        raise ValueError("Each column and the row count must be at least 1")
    if padding < 0:
        raise ValueError("Padding must be zero or a positive fraction of cell height")

    unit = PAGE_W / units_across
    grid_h = grid_height_units(rows, padding, shared_padding) * unit
    inset = DRAWING_INSET_U * unit
    band_h = DRAWING_BAND_U * unit
    leftover = PAGE_H - grid_h - 2 * inset - 2 * band_h
    if leftover < TITLE_MIN_IN * DPI - 0.5:
        need = (grid_h + 2 * inset + 2 * band_h) / DPI + TITLE_MIN_IN
        raise ValueError(
            f"{rows} padded rows need {grid_h / DPI:.3f} in plus "
            f"drawing bands and a title bar ({need:.3f} in total), "
            f"but the page is only {PAGE_H_IN} in tall. "
            f"Max that fits: {max_front_rows(padding, shared_padding, unit)}"
        )
    title_h = leftover  # any leftover air goes into the compact title bar
    title_y0 = inset + band_h
    content_y0 = title_y0 + title_h
    content_h = grid_h
    content_y1 = content_y0 + content_h
    return PageFrame(
        unit=unit,
        left_u=left_u,
        col_a_u=col_a_u,
        gutter_u=gutter_u,
        col_b_u=col_b_u,
        right_u=right_u,
        rows=rows,
        padding=padding,
        shared_padding=shared_padding,
        x_a=left_u * unit,
        x_gutter=(left_u + col_a_u) * unit,
        x_b=(left_u + col_a_u + gutter_u) * unit,
        x_right=(left_u + col_a_u + gutter_u + col_b_u) * unit,
        inset=inset,
        band_h=band_h,
        title_y0=title_y0,
        title_h=title_h,
        content_y0=content_y0,
        content_h=content_h,
        content_y1=content_y1,
        bottom_draw_y=content_y1,
        top_draw_y=inset,
    )


def build_front_frame(
    *,
    left_u: int,
    col_a_u: int,
    gutter_u: int,
    col_b_u: int,
    right_u: int,
    rows: int,
    padding: float,
    shared_padding: bool,
    units_across: int = UNITS_ACROSS,
) -> PageFrame:
    """Front frame: no title bar. Writing block is centered; leftover is drawing grid."""
    # Reuse the validation in build_frame, then replace the vertical layout.
    # A dummy call would reserve a title bar, so validate the unit sum here.
    total = left_u + col_a_u + gutter_u + col_b_u + right_u
    if total != units_across:
        raise ValueError(
            f"Units must sum to {units_across}, got {total} "
            f"({left_u}+{col_a_u}+{gutter_u}+{col_b_u}+{right_u})"
        )
    if min(left_u, col_a_u, gutter_u, col_b_u, right_u) < 0:
        raise ValueError("Layout units cannot be negative")
    if col_a_u < 1 or col_b_u < 1 or rows < 1:
        raise ValueError("Each column and the row count must be at least 1")
    if padding < 0:
        raise ValueError("Padding must be zero or a positive fraction of cell height")

    unit = PAGE_W / units_across
    grid_h = grid_height_units(rows, padding, shared_padding) * unit
    inset = DRAWING_INSET_U * unit
    leftover = PAGE_H - grid_h
    min_margin = inset + MIN_FRONT_DRAW_BAND_U * unit
    if leftover < 2 * inset - 0.5:
        need = (grid_h + 2 * inset) / DPI
        raise ValueError(
            f"{rows} padded rows need {grid_h / DPI:.3f} in plus a "
            f"{DRAWING_INSET_U:g}-unit inset ({need:.3f} in total), "
            f"but the page is only {PAGE_H_IN} in tall. "
            f"Max that fits: {max_front_rows(padding, shared_padding, unit)}"
        )
    # Center the writing block. Leftover above and below, minus the trim
    # inset, becomes the mid-page drawing band.
    top_margin = leftover / 2.0
    content_y0 = top_margin
    content_y1 = content_y0 + grid_h
    band_h = max(0.0, top_margin - inset)
    return PageFrame(
        unit=unit,
        left_u=left_u,
        col_a_u=col_a_u,
        gutter_u=gutter_u,
        col_b_u=col_b_u,
        right_u=right_u,
        rows=rows,
        padding=padding,
        shared_padding=shared_padding,
        x_a=left_u * unit,
        x_gutter=(left_u + col_a_u) * unit,
        x_b=(left_u + col_a_u + gutter_u) * unit,
        x_right=(left_u + col_a_u + gutter_u + col_b_u) * unit,
        inset=inset,
        band_h=band_h,
        title_y0=0.0,
        title_h=0.0,
        content_y0=content_y0,
        content_h=grid_h,
        content_y1=content_y1,
        bottom_draw_y=content_y1,
        top_draw_y=inset,
    )


def build_back_page_frame() -> PageFrame:
    """Back page: no drawing-grid frame, just a print-safe margin and a title."""
    margin = BACK_MARGIN_IN * DPI
    unit = PAGE_W / UNITS_ACROSS
    title_h = BACK_TITLE_H
    title_y0 = margin
    content_y0 = title_y0 + title_h
    content_y1 = PAGE_H - margin
    if content_y1 <= content_y0 + 200:
        raise ValueError("Back margin and title leave too little room for the table")
    return PageFrame(
        unit=unit,
        left_u=0,
        col_a_u=UNITS_ACROSS,
        gutter_u=0,
        col_b_u=0,
        right_u=0,
        rows=0,
        padding=0.0,
        shared_padding=False,
        x_a=margin,
        x_gutter=margin,
        x_b=margin,
        x_right=PAGE_W - margin,
        inset=margin,
        band_h=0.0,
        title_y0=title_y0,
        title_h=title_h,
        content_y0=content_y0,
        content_h=content_y1 - content_y0,
        content_y1=content_y1,
        bottom_draw_y=content_y1,
        top_draw_y=margin,
    )


# ---------------------------------------------------------------------------
# Shared SVG pieces
# ---------------------------------------------------------------------------


def svg_header(frame: PageFrame, title: str, desc: str, docname: str, comment: str) -> str:
    origin_y = frame.content_y0 + (
        frame.padding * frame.unit if frame.padding > 0 else 0.0
    )
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!--
{comment}
-->
<svg
   width="{PAGE_W_IN:g}in"
   height="{PAGE_H_IN:g}in"
   viewBox="0 0 {fmt(PAGE_W)} {fmt(PAGE_H)}"
   version="1.1"
   id="svg-manuscript"
   xml:space="preserve"
   inkscape:version="1.4 (e7c3feb100, 2024-10-09)"
   sodipodi:docname="{xml_escape(docname)}"
   xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
   xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
   xmlns="http://www.w3.org/2000/svg">
  <title>{xml_escape(title)}</title>
  <desc>{xml_escape(desc)}</desc>
  <sodipodi:namedview
     id="namedview"
     pagecolor="#ffffff"
     bordercolor="#666666"
     borderopacity="1"
     inkscape:showpageshadow="2"
     inkscape:pageopacity="0"
     inkscape:pagecheckerboard="0"
     inkscape:deskcolor="#d4d4d4"
     inkscape:document-units="in"
     units="in"
     showgrid="false"
     inkscape:snap-global="true"
     inkscape:snap-grids="true"
     inkscape:window-maximized="1">
    <inkscape:grid
       id="grid-units"
       type="xygrid"
       originx="0"
       originy="{fmt(origin_y)}"
       spacingx="{fmt(frame.unit)}"
       spacingy="{fmt(frame.unit / 2.0 if frame.padding > 0 else frame.unit)}"
       units="px"
       visible="false"
       enabled="true"
       snapvisiblegridlinesonly="false" />
  </sodipodi:namedview>
  <defs>
    <style type="text/css"><![CDATA[
      text {{ font-style: normal; font-stretch: normal; }}
    ]]></style>
  </defs>
"""


def drawing_layer(
    frame: PageFrame,
    *,
    include_gutter: bool,
    include_top_bottom: bool,
    drawing_divs: int,
) -> str:
    unit = frame.unit
    tile = unit / drawing_divs
    # Align the fine grid to the first body top so it matches writing-cell edges.
    origin_y = frame.content_y0 + (frame.padding * unit if frame.padding > 0 else 0.0)
    inset = frame.inset
    draw_y = inset
    draw_h = PAGE_H - 2 * inset
    regions = [
        ("draw-left", "Left margin", inset, draw_y, frame.x_a - inset, draw_h),
        (
            "draw-right",
            "Right margin",
            frame.x_right,
            draw_y,
            (PAGE_W - inset) - frame.x_right,
            draw_h,
        ),
    ]
    if include_gutter:
        regions.append(
            (
                "draw-gutter",
                "Gutter",
                frame.x_gutter,
                frame.content_y0,
                frame.gutter_u * unit,
                frame.content_h,
            )
        )
    if include_top_bottom:
        regions.append(
            (
                "draw-top",
                "Top margin",
                frame.x_a,
                frame.top_draw_y,
                frame.x_right - frame.x_a,
                frame.band_h,
            )
        )
        regions.append(
            (
                "draw-bottom",
                "Bottom margin",
                frame.x_a,
                frame.bottom_draw_y,
                frame.x_right - frame.x_a,
                frame.band_h,
            )
        )
    rects: list[str] = []
    for rid, label, rx, ry, rw, rh in regions:
        if rw < 1 or rh < 1:
            continue
        rects.append(
            f'      <rect id="{rid}" inkscape:label="{xml_escape(label)}" '
            f'x="{fmt(rx)}" y="{fmt(ry)}" width="{fmt(rw)}" height="{fmt(rh)}" '
            f'fill="url(#drawing-grid)" stroke="{COLOR_DRAWING_EDGE}" '
            f'stroke-width="{fmt(0.25 * PT)}" />'
        )
    if not rects:
        return ""
    return "\n".join(
        [
            '    <g id="layer-drawing" inkscape:groupmode="layer" '
            'inkscape:label="Drawing areas">',
            "      <title>Fine drawing grids for manuscript-style ornament "
            "and sketches. Toggle this layer in Inkscape.</title>",
            "      <defs>",
            f'        <pattern id="drawing-grid" patternUnits="userSpaceOnUse" '
            f'x="0" y="{fmt(origin_y)}" width="{fmt(tile)}" height="{fmt(tile)}">',
            f'          <path d="M {fmt(tile)} 0 H 0 V {fmt(tile)}" fill="none" '
            f'stroke="{COLOR_DRAWING}" stroke-width="{fmt(0.22 * PT)}" />',
            "        </pattern>",
            "      </defs>",
            *rects,
            "    </g>",
        ]
    )


def title_bar(frame: PageFrame, title: str, *, show_name_date: bool) -> str:
    # Single compact line: title on the left, Name/Date on the right.
    baseline = frame.title_y0 + frame.title_h * 0.62
    rule_y = frame.title_y0 + frame.title_h - 3
    title_size = 14 * PT if frame.title_h >= 34 else 12 * PT
    bits = [
        '    <g id="layer-labels" inkscape:groupmode="layer" inkscape:label="Labels">',
        "      <title>Title and name/date lines</title>",
        f'      <text id="title-en" x="{fmt(frame.x_a)}" y="{fmt(baseline)}" '
        f'font-family="{FONT_UI}" font-size="{fmt(title_size)}" font-weight="700" '
        f'fill="{COLOR_TITLE}">{xml_escape(title)}</text>',
    ]
    if show_name_date:
        name_label_x = 700
        bits += [
            f'      <text x="{fmt(name_label_x)}" y="{fmt(baseline)}" '
            f'font-family="{FONT_UI}" font-size="{fmt(8.5 * PT)}" fill="{COLOR_LABEL}" '
            f'text-anchor="start">Name</text>',
            f'      <line x1="{fmt(name_label_x + 48)}" y1="{fmt(baseline)}" '
            f'x2="888" y2="{fmt(baseline)}" stroke="{COLOR_RULE}" '
            f'stroke-width="{fmt(0.5 * PT)}" />',
            f'      <text x="908" y="{fmt(baseline)}" '
            f'font-family="{FONT_UI}" font-size="{fmt(8.5 * PT)}" fill="{COLOR_LABEL}" '
            f'text-anchor="start">Date</text>',
            f'      <line x1="948" y1="{fmt(baseline)}" '
            f'x2="{fmt(frame.x_right)}" y2="{fmt(baseline)}" stroke="{COLOR_RULE}" '
            f'stroke-width="{fmt(0.5 * PT)}" />',
        ]
    bits += [
        f'      <line id="header-rule" x1="{fmt(frame.x_a)}" y1="{fmt(rule_y)}" '
        f'x2="{fmt(frame.x_right)}" y2="{fmt(rule_y)}" stroke="{COLOR_RULE}" '
        f'stroke-width="{fmt(0.6 * PT)}" />',
        "    </g>",
    ]
    return "\n".join(bits)


# ---------------------------------------------------------------------------
# Front
# ---------------------------------------------------------------------------


def build_front_svg(
    frame: PageFrame,
    *,
    drawing_grid: bool = True,
    drawing_divs: int = DEFAULT_DRAWING_DIVS,
) -> str:
    unit = frame.unit
    bodies = row_bodies(
        frame.content_y0, frame.rows, unit, frame.padding, frame.shared_padding
    )
    layers: list[str] = []

    if drawing_grid:
        layers.append(
            drawing_layer(
                frame,
                include_gutter=True,
                include_top_bottom=True,
                drawing_divs=drawing_divs,
            )
        )

    def column_group(col_id: str, label: str, x: float, cells: int) -> str:
        inner_v = [x + i * unit for i in range(1, cells)]
        width = cells * unit
        rects = [
            f'      <rect id="{col_id}-row-{i:02d}" x="{fmt(x)}" y="{fmt(by0)}" '
            f'width="{fmt(width)}" height="{fmt(by1 - by0)}" fill="none" '
            f'stroke="{COLOR_BORDER_OUTER}" stroke-width="{fmt(0.85 * PT)}" />'
            for i, (by0, by1) in enumerate(bodies, start=1)
        ]
        return "\n".join(
            [
                f'    <g id="layer-{col_id}" inkscape:groupmode="layer" '
                f'inkscape:label="{label}">',
                f'      <title>{cells} x {frame.rows} square writing bodies</title>',
                *rects,
                f'      <path id="{col_id}-v-lines" fill="none" stroke="{COLOR_BORDER}" '
                f'stroke-width="{fmt(0.55 * PT)}" stroke-linecap="butt" '
                f'd="{vertical_segments(inner_v, bodies)}" />',
                "    </g>",
            ]
        )

    layers.append(column_group("col-a", "Column A", frame.x_a, frame.col_a_u))
    layers.append(column_group("col-b", "Column B", frame.x_b, frame.col_b_u))

    # Midlines only inside the body squares.
    def helper(prefix: str, x: float, cells: int) -> list[str]:
        mids_h = [(a + b) / 2.0 for a, b in bodies]
        mids_v = [x + (i + 0.5) * unit for i in range(cells)]
        return [
            f'      <path id="{prefix}-mid-h" fill="none" stroke="{COLOR_HELPER}" '
            f'stroke-width="{fmt(0.35 * PT)}" stroke-linecap="butt" '
            f'd="{horizontals(mids_h, x, x + cells * unit)}" />',
            f'      <path id="{prefix}-mid-v" fill="none" stroke="{COLOR_HELPER}" '
            f'stroke-width="{fmt(0.35 * PT)}" stroke-linecap="butt" '
            f'd="{vertical_segments(mids_v, bodies)}" />',
        ]

    layers.append(
        "\n".join(
            [
                '    <g id="layer-helpers" inkscape:groupmode="layer" '
                'inkscape:label="Helper lines">',
                "      <title>Faint midlines inside each square body</title>",
                *helper("col-a", frame.x_a, frame.col_a_u),
                *helper("col-b", frame.x_b, frame.col_b_u),
                "    </g>",
            ]
        )
    )

    if frame.padding > 0:
        pad_ys = padding_guide_ys(
            frame.content_y0, frame.rows, unit, frame.padding, frame.shared_padding
        )
        dash = f"{fmt(0.7 * PT)} {fmt(1.15 * PT)}"
        paths = []
        for prefix, x, cells in (
            ("col-a", frame.x_a, frame.col_a_u),
            ("col-b", frame.x_b, frame.col_b_u),
        ):
            paths.append(
                f'      <path id="{prefix}-pad-h" fill="none" stroke="{COLOR_PADDING}" '
                f'stroke-width="{fmt(0.32 * PT)}" stroke-linecap="butt" '
                f'stroke-dasharray="{dash}" d="{horizontals(pad_ys, x, x + cells * unit)}" />'
            )
        layers.append(
            "\n".join(
                [
                    '    <g id="layer-padding" inkscape:groupmode="layer" '
                    'inkscape:label="Ascender and descender">',
                    "      <title>Dotted guides at the top of the first ascender "
                    "zone and the bottom of the last descender zone. Adjacent "
                    "rows share a single half-cell band, bounded by the solid "
                    "body edges.</title>",
                    *paths,
                    "    </g>",
                ]
            )
        )

    # Hidden thirds, body only.
    thirds: list[float] = []
    for top, bot in bodies:
        h = bot - top
        thirds += [top + h / 3.0, top + 2.0 * h / 3.0]
    third_paths = []
    for prefix, x, cells in (
        ("col-a", frame.x_a, frame.col_a_u),
        ("col-b", frame.x_b, frame.col_b_u),
    ):
        third_paths.append(
            f'      <path id="{prefix}-thirds-h" fill="none" stroke="{COLOR_THIRDS}" '
            f'stroke-width="{fmt(0.28 * PT)}" stroke-linecap="butt" '
            f'stroke-dasharray="{fmt(1.6 * PT)} {fmt(1.1 * PT)}" '
            f'd="{horizontals(thirds, x, x + cells * unit)}" />'
        )
    layers.append(
        "\n".join(
            [
                '    <g id="layer-thirds" inkscape:groupmode="layer" '
                'inkscape:label="Proportion guides" style="display:none">',
                "      <title>Optional 1/3 and 2/3 guides (hidden by default)</title>",
                *third_paths,
                "    </g>",
            ]
        )
    )

    # No title, name/date, or row numbers: that space is drawing grid.

    unit_in = PAGE_W_IN / UNITS_ACROSS
    pad_words = (
        "no extra padding"
        if frame.padding <= 0
        else (
            f"{frame.padding:g}-cell padding, "
            + (
                "shared band between rows"
                if frame.shared_padding
                else "separate zones (not shared)"
            )
        )
    )
    comment = f"""  Manuscript practice template, FRONT (script-neutral writing grid)
  Page: {PAGE_W_IN:g} in x {PAGE_H_IN:g} in landscape (US Letter)
  viewBox: 0 0 {fmt(PAGE_W)} {fmt(PAGE_H)}  (96 px per inch)
  Unit: 1/{UNITS_ACROSS} of page width = {unit_in:.6f} in
  Rows: {frame.rows}  ·  body = 1 unit square  ·  {pad_words}
  Horizontal (units): margin {frame.left_u} | A {frame.col_a_u} | gutter {frame.gutter_u} | B {frame.col_b_u} | margin {frame.right_u}
  Writing block is centered vertically. Leftover top and bottom, plus the
  side margins and gutter, are drawing grids. No title, name/date, or row numbers.

  Print duplex, flip on the long edge (the 11 in edge). Flip the sheet over
  the top; the back is then right-side up.

  Regenerate with make_template.py
"""
    desc = (
        "Front of a two-sided manuscript practice template. Script-neutral writing "
        f"grid on US Letter landscape, {frame.rows} rows of {frame.col_a_u}+{frame.col_b_u} "
        f"square cells ({unit_in:.5f} in), with a shared half-cell padding band "
        "between rows. No title or name/date: leftover top and bottom, the side "
        "margins, and the gutter are drawing grids."
    )
    header = svg_header(
        frame,
        "Manuscript Writing Grid",
        desc,
        "front.svg",
        comment,
    )
    return header + "\n".join(layers) + "\n</svg>\n"


# ---------------------------------------------------------------------------
# Back (synchronized alphabet table)
# ---------------------------------------------------------------------------

# (key, heading, tag, font, glyph size in px)
SCRIPTS = [
    ("latin", "LATIN", "order only", FONT_LATIN, 17.0),
    ("greek", "GREEK", "isopsephy", FONT_LATIN, 17.0),
    ("cyrillic", "CYRILLIC", "Slavonic", FONT_LATIN, 16.5),
    ("hebrew", "HEBREW", "gematria", FONT_HEBREW, 20.0),
    ("arabic", "ARABIC", "abjad", FONT_ARABIC, 21.0),
]
VALUE_COL_W = 28.0
GROUPS = [
    ("UNITS", "1\u20139", 0, 9),
    ("TENS", "10\u201390", 9, 18),
    ("HUNDREDS", "100\u2013900  \u00b7  1000", 18, 28),
]


def slot_text(key: str, sub: str, i: int) -> str:
    table = {
        ("latin", "upper"): LATIN_UPPER,
        ("latin", "lower"): LATIN_LOWER,
        ("greek", "upper"): GREEK_UPPER,
        ("greek", "lower"): GREEK_LOWER,
        ("cyrillic", "upper"): CYRILLIC_UPPER,
        ("cyrillic", "lower"): CYRILLIC_LOWER,
        ("hebrew", "only"): HEBREW_LETTERS,
        ("arabic", "only"): ARABIC_LETTERS,
    }
    return table[(key, sub)][i]


def letter_entry(key: str, i: int) -> dict | None:
    """Glyphs, variants, and the native-script name for one slot."""
    if key == "latin":
        upper, lower = LATIN_UPPER[i], LATIN_LOWER[i]
        name_upper, name_lower = LATIN_NAMES_UPPER[i], LATIN_NAMES[i]
        alts: tuple[str, ...] = ()
        font, rtl, cased = FONT_LATIN, False, True
    elif key == "greek":
        upper, lower = GREEK_UPPER[i], GREEK_LOWER[i]
        name_upper, name_lower = GREEK_NAMES_UPPER[i], GREEK_NAMES[i]
        alts = tuple(
            g for g in (GREEK_ALT_UPPER.get(i), GREEK_ALT_LOWER.get(i)) if g
        )
        font, rtl, cased = FONT_LATIN, False, True
    elif key == "cyrillic":
        upper, lower = CYRILLIC_UPPER[i], CYRILLIC_LOWER[i]
        name_upper, name_lower = CYRILLIC_NAMES_UPPER[i], CYRILLIC_NAMES[i]
        alts = ()
        font, rtl, cased = FONT_LATIN, False, True
    elif key == "hebrew":
        upper, lower = HEBREW_LETTERS[i], ""
        name_upper, name_lower = "", HEBREW_NAMES[i]
        alts = ()
        font, rtl, cased = FONT_HEBREW, True, False
    elif key == "arabic":
        upper, lower = ARABIC_LETTERS[i], ""
        name_upper, name_lower = "", ARABIC_NAMES[i]
        alts = ()
        font, rtl, cased = FONT_ARABIC, True, False
    else:
        raise KeyError(key)
    if not upper and not lower:
        return None
    return {
        "upper": upper,
        "lower": lower,
        "alts": alts,
        "name_upper": name_upper,
        "name_lower": name_lower,
        "font": font,
        "rtl": rtl,
        "cased": cased,
    }


def txt(
    x: float,
    y: float,
    s: str,
    *,
    font: str = FONT_UI,
    size: float = 10.0,
    fill: str = COLOR_NOTE,
    anchor: str = "start",
    weight: str = "400",
    extra: str = "",
    indent: str = "        ",
) -> str:
    return (
        f'{indent}<text x="{fmt(x)}" y="{fmt(y)}" text-anchor="{anchor}" '
        f'font-family="{font}" font-size="{fmt(size)}" font-weight="{weight}" '
        f'fill="{fill}"{(" " + extra) if extra else ""}>{s}</text>'
    )


def tspan(s: str, *, font: str | None = None, size: float | None = None,
          weight: str | None = None, fill: str | None = None,
          dx: float | None = None) -> str:
    attrs = ""
    if font:
        attrs += f' font-family="{font}"'
    if size:
        attrs += f' font-size="{fmt(size)}"'
    if weight:
        attrs += f' font-weight="{weight}"'
    if fill:
        attrs += f' fill="{fill}"'
    if dx is not None:
        attrs += f' dx="{fmt(dx)}"'
    return f"<tspan{attrs}>{xml_escape(s)}</tspan>"


def spaced(glyphs: str, sep: str = " ") -> str:
    # Left-to-right marks keep Hebrew/Arabic runs in the order written here.
    return sep.join(ch + LRM for ch in glyphs)


def _advance_width(text: str, font_key: str, size: float) -> float:
    """Approximate advance width in px. Falls back to a generous estimate."""
    path = FONT_FILES.get(font_key)
    if path is None or not path.exists():
        return len(text) * size * 0.6
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return len(text) * size * 0.6
    cache = getattr(_advance_width, "_cache", {})
    packed = cache.get(str(path))
    if packed is None:
        font = TTFont(path)
        packed = (font.getBestCmap() or {}, font["hmtx"], font["head"].unitsPerEm)
        font.close()
        cache[str(path)] = packed
        _advance_width._cache = cache
    cmap, hmtx, upem = packed
    total = 0.0
    for ch in text:
        if ch == " ":
            total += 0.3 * upem
            continue
        name = cmap.get(ord(ch))
        if name:
            total += hmtx[name][0]
        else:
            total += 0.5 * upem
    return total * size / upem


def fit_name_size(
    text: str,
    font_key: str,
    target_px: float,
    max_w: float,
    floor_px: float,
) -> float:
    """Keep a name at target size, shrinking toward floor_px if it would overflow."""
    if not text:
        return target_px
    width = _advance_width(text, font_key, target_px)
    if width <= max_w or width <= 0:
        return target_px
    return max(floor_px, target_px * max_w / width)


def render_letter_cell(
    entry: dict,
    *,
    key: str,
    cx: float,
    ry: float,
    w: float,
    h: float,
) -> list[str]:
    """Draw one square: glyph(s) plus the name under them. Variants stay inside."""
    out: list[str] = []
    rtl = ' direction="rtl" unicode-bidi="isolate"' if entry["rtl"] else ""
    font = entry["font"]
    upper, lower, alts = entry["upper"], entry["lower"], entry["alts"]
    name_upper = entry.get("name_upper") or ""
    name_lower = entry.get("name_lower") or ""
    cased = bool(entry.get("cased")) and bool(name_upper or name_lower)

    # Names: two lines (CAPITAL / lowercase) for cased scripts; one line otherwise.
    # Target 8 pt (8.5 pt for a single Hebrew/Arabic name), never below 7 pt.
    floor_px = NAME_PT_MIN * PT
    target_px = (NAME_PT if cased else NAME_PT_UNICAMERAL) * PT
    max_name_w = max(8.0, w - 6.0)
    name_lines: list[tuple[str, float, str]] = []  # text, size, weight
    if cased:
        if name_upper:
            name_lines.append(
                (
                    name_upper,
                    fit_name_size(name_upper, key, target_px, max_name_w, floor_px),
                    "600",
                )
            )
        if name_lower:
            name_lines.append(
                (
                    name_lower,
                    fit_name_size(name_lower, key, target_px, max_name_w, floor_px),
                    "400",
                )
            )
    elif name_lower:
        name_lines.append(
            (
                name_lower,
                fit_name_size(name_lower, key, target_px, max_name_w, floor_px),
                "400",
            )
        )

    # Reserve a band at the bottom of the cell for the name line(s).
    if name_lines:
        sizes = [sz for _, sz, _ in name_lines]
        leading = 2.4 if len(name_lines) > 1 else 0.0
        name_block = sum(sizes) + leading * (len(name_lines) - 1)
        bottom_pad = 4.5
        name_base0 = ry + h - bottom_pad  # baseline of the last name line
        # First name baseline is further up by the later lines + leading.
        first_name_y = name_base0 - (name_block - sizes[0])
        glyph_band_bottom = first_name_y - sizes[0] * 0.25 - 3.5
    else:
        sizes = []
        name_base0 = ry + h
        first_name_y = name_base0
        glyph_band_bottom = ry + h - 4.0
    glyph_band_top = ry + 3.0
    band_h = max(12.0, glyph_band_bottom - glyph_band_top)

    main = " ".join(p for p in (upper, lower) if p)
    alt_s = " ".join(alts)
    # Put stigma / final sigma on the same line when they fit (shrinking
    # slightly if needed); otherwise stack them under the main glyphs,
    # still inside this square.
    same_line = False
    unicameral = not (upper and lower)
    max_glyph_pt = 22.0 if unicameral else 19.0
    size = min(max_glyph_pt * PT, band_h * 0.78)
    if alts:
        needed = _advance_width(main + "  " + alt_s, key, size)
        if needed <= w - 6.0:
            same_line = True
        else:
            fitted = size * (w - 6.0) / needed if needed else size
            if fitted >= 15.0 * PT:
                size = fitted
                same_line = True
            else:
                same_line = False
                size = min(size, max(16.0, (band_h - 12.0) * 0.72))

    if alts and not same_line:
        main_y = glyph_band_top + band_h * 0.40 + size * 0.18
        alt_y = glyph_band_top + band_h * 0.82
        alt_size = max(12.0, size * 0.68)
    else:
        mid = (glyph_band_top + glyph_band_bottom) / 2.0
        main_y = mid + size * 0.28
        alt_y = None
        alt_size = max(12.0, size * 0.72)

    # Main letter(s): capital then small, slightly smaller lowercase.
    parts: list[str] = []
    if upper:
        parts.append(tspan(upper, size=size, fill=COLOR_LETTERS))
    if lower:
        dx = 2.2 if upper else None
        parts.append(
            tspan(lower, size=size * (0.88 if upper else 1.0), fill=COLOR_LETTERS, dx=dx)
        )
    if alts and same_line:
        for k, g in enumerate(alts):
            parts.append(
                tspan(g, size=alt_size, fill=COLOR_SUB, dx=3.2 if k == 0 else 1.8)
            )
    out.append(
        txt(
            cx, main_y, "".join(parts),
            font=font, size=size, fill=COLOR_LETTERS, anchor="middle",
            extra=rtl,
        )
    )
    if alts and not same_line:
        alt_parts = []
        for k, g in enumerate(alts):
            alt_parts.append(
                tspan(g, size=alt_size, fill=COLOR_SUB, dx=None if k == 0 else 1.8)
            )
        out.append(
            txt(
                cx, alt_y, "".join(alt_parts),
                font=font, size=alt_size, fill=COLOR_SUB, anchor="middle",
                extra=rtl,
            )
        )
    y = first_name_y
    for k, (ntext, nsize, weight) in enumerate(name_lines):
        out.append(
            txt(
                cx, y, xml_escape(ntext),
                font=font, size=nsize, fill=COLOR_SUB, anchor="middle",
                weight=weight, extra=rtl,
            )
        )
        if k + 1 < len(name_lines):
            y += nsize + 2.4
    return out


def build_back_svg(
    frame: PageFrame,
    *,
    drawing_grid: bool = True,
    drawing_divs: int = DEFAULT_DRAWING_DIVS,
) -> str:
    x0, x1 = frame.x_a, frame.x_right
    y0, y1 = frame.content_y0, frame.content_y1
    width = x1 - x0

    gap = 12.0
    value_w = VALUE_COL_W
    n_scripts = len(SCRIPTS)
    # Only the UNITS group keeps the row-number strip. Tens and hundreds
    # use the freed width so every letter cell is the same, larger size.
    script_w = (width - 2 * gap - value_w) / (3 * n_scripts)
    units_w = value_w + n_scripts * script_w
    plain_w = n_scripts * script_w
    group_widths = (units_w, plain_w, plain_w)
    group_x = [
        x0,
        x0 + units_w + gap,
        x0 + units_w + gap + plain_w + gap,
    ]

    gh_h = 16.0  # group heading band
    ch_h = 22.0  # column heading band
    top = y0 + 4.0
    body_y = top + gh_h + ch_h
    # One tint line plus five script notes, compact.
    footer_h = 72.0
    n_rows = 10  # nine slots plus the 1000 row in the last group
    row_h = (y1 - 2.0 - footer_h - 6.0 - body_y) / n_rows
    footer_y = body_y + n_rows * row_h + 6.0

    def columns_for(has_value: bool) -> tuple[list[dict], list[tuple[str, str, str, float, float, float]]]:
        cols: list[dict] = []
        spans: list[tuple[str, str, str, float, float, float]] = []
        dx = 0.0
        if has_value:
            cols.append({"key": "value", "dx": 0.0, "w": value_w})
            dx = value_w
        for key, head, tag, font, size in SCRIPTS:
            cols.append({"key": key, "dx": dx, "w": script_w, "font": font, "size": size})
            spans.append((key, head, tag, dx, dx + script_w, size))
            dx += script_w
        return cols, spans

    grid: list[str] = [
        '    <g id="layer-table-grid" inkscape:groupmode="layer" inkscape:label="Table grid">',
        "      <title>Slot table frames, tints, and rules (three groups of 9, plus 1000)</title>",
    ]
    heads: list[str] = [
        '    <g id="layer-table-headings" inkscape:groupmode="layer" '
        'inkscape:label="Table headings">',
        "      <title>Group and column headings</title>",
    ]
    cells: list[str] = [
        '    <g id="layer-alphabets" inkscape:groupmode="layer" inkscape:label="Alphabets">',
        "      <title>Each square holds a letter and its name. Text is editable; "
        "a path copy is also exported.</title>",
    ]
    notes: list[str] = [
        '    <g id="layer-notes" inkscape:groupmode="layer" inkscape:label="Notes">',
        "      <title>Reading guide, tint key, and per-script notes</title>",
    ]

    for gi, (gname, grange, s_from, s_to) in enumerate(GROUPS):
        gx = group_x[gi]
        gw = group_widths[gi]
        has_value = gi == 0  # row numbers only on UNITS (1-9)
        cols, script_spans = columns_for(has_value)
        rows_here = s_to - s_from
        grid_rows = rows_here
        body_h = grid_rows * row_h
        frame_h = gh_h + ch_h + body_h

        # Heading bands
        grid.append(
            f'      <rect x="{fmt(gx)}" y="{fmt(top)}" width="{fmt(gw)}" '
            f'height="{fmt(gh_h)}" fill="{COLOR_HEAD_GROUP}" />'
        )
        grid.append(
            f'      <rect x="{fmt(gx)}" y="{fmt(top + gh_h)}" width="{fmt(gw)}" '
            f'height="{fmt(ch_h)}" fill="{COLOR_HEAD_COL}" />'
        )

        # Tints (Latin column = order only; archaic or extended letters)
        for c in cols:
            if c["key"] == "latin":
                grid.append(
                    f'      <rect x="{fmt(gx + c["dx"])}" y="{fmt(body_y)}" '
                    f'width="{fmt(c["w"])}" height="{fmt(body_h)}" '
                    f'fill="{COLOR_TINT_ORDER}" />'
                )
        for c in cols:
            special = SPECIAL_SLOTS.get(c["key"])
            if not special:
                continue
            for i in range(s_from, s_to):
                if i in special:
                    ry = body_y + (i - s_from) * row_h
                    grid.append(
                        f'      <rect x="{fmt(gx + c["dx"])}" y="{fmt(ry)}" '
                        f'width="{fmt(c["w"])}" height="{fmt(row_h)}" '
                        f'fill="{COLOR_TINT_SPECIAL}" />'
                    )

        # Row rules
        for k in range(1, grid_rows):
            ry = body_y + k * row_h
            grid.append(
                f'      <path fill="none" stroke="{COLOR_GRID_FAINT}" '
                f'stroke-width="{fmt(0.4 * PT)}" '
                f'd="M {fmt(gx)} {fmt(ry)} H {fmt(gx + gw)}" />'
            )
        # Vertical rules (value strip and script cells)
        for c in cols[1:]:
            vx = gx + c["dx"]
            grid.append(
                f'      <path fill="none" stroke="{COLOR_GRID_SUB}" '
                f'stroke-width="{fmt(0.35 * PT)}" '
                f'd="M {fmt(vx)} {fmt(top + gh_h)} V {fmt(body_y + body_h)}" />'
            )
        # Outer frame
        grid.append(
            f'      <rect x="{fmt(gx)}" y="{fmt(top)}" width="{fmt(gw)}" '
            f'height="{fmt(frame_h)}" fill="none" stroke="{COLOR_BORDER_OUTER}" '
            f'stroke-width="{fmt(0.85 * PT)}" />'
        )
        # Hairline under the column headings
        grid.append(
            f'      <path fill="none" stroke="{COLOR_BORDER}" '
            f'stroke-width="{fmt(0.5 * PT)}" '
            f'd="M {fmt(gx)} {fmt(body_y)} H {fmt(gx + gw)}" />'
        )

        # Group heading text + a small downward arrow (reading direction)
        heads.append(
            txt(
                gx + 8, top + 11.0,
                tspan(gname, weight="700") + tspan("   " + grange),
                size=8.0 * PT, fill=COLOR_TITLE, indent="      ",
                extra='letter-spacing="0.8"',
            )
        )
        ax = gx + gw - 11
        heads.append(
            f'      <path fill="none" stroke="{COLOR_TITLE}" stroke-width="{fmt(0.8 * PT)}" '
            f'stroke-linecap="round" stroke-linejoin="round" '
            f'd="M {fmt(ax)} {fmt(top + 3.5)} V {fmt(top + 11.5)} '
            f'M {fmt(ax - 3)} {fmt(top + 8.5)} L {fmt(ax)} {fmt(top + 11.5)} '
            f'L {fmt(ax + 3)} {fmt(top + 8.5)}" />'
        )
        # Column headings. The "#" row-number heading is only on UNITS.
        if has_value:
            heads.append(
                txt(gx + value_w / 2, top + gh_h + 14.5, "#",
                    size=7 * PT, fill=COLOR_TITLE, anchor="middle", weight="700",
                    indent="      ")
            )
        for key, head, tag, start, end, _size in script_spans:
            cx = gx + (start + end) / 2.0
            heads.append(
                txt(cx, top + gh_h + 9.5, head, size=6.4 * PT, fill=COLOR_TITLE,
                    anchor="middle", weight="700",
                    indent="      ")
            )
            heads.append(
                txt(cx, top + gh_h + 18.5, tag, size=5.6 * PT,
                    fill=COLOR_LABEL, anchor="middle", indent="      ")
            )

        # Rows
        for i in range(s_from, s_to):
            ry = body_y + (i - s_from) * row_h
            if has_value:
                # Units: the strip is the shared row number (1-9), not a value.
                cells.append(
                    txt(gx + value_w / 2, ry + row_h * 0.58, str(i + 1), size=10.0,
                        fill=COLOR_TITLE, anchor="middle", weight="700")
                )
            elif SLOT_VALUES[i] == 1000:
                # The 1000 row has no units counterpart; label it in the
                # empty left of the row so the value stays clear.
                cells.append(
                    txt(
                        gx + 5, ry + row_h * 0.58, "1000",
                        size=8 * PT, fill=COLOR_TITLE, anchor="start", weight="700",
                    )
                )
            for c in cols:
                if c["key"] == "value":
                    continue
                entry = letter_entry(c["key"], i)
                if not entry:
                    continue
                cx = gx + c["dx"] + c["w"] / 2.0
                cells.extend(
                    render_letter_cell(
                        entry, key=c["key"], cx=cx, ry=ry, w=c["w"], h=row_h,
                    )
                )


    # Footer: compact one-line tint legend, then one note per script.
    notes.append(
        f'      <line x1="{fmt(x0)}" y1="{fmt(footer_y - 4)}" x2="{fmt(x1)}" '
        f'y2="{fmt(footer_y - 4)}" stroke="{COLOR_RULE}" stroke-width="{fmt(0.5 * PT)}" />'
    )
    # Tint legend on a single line.
    fy_tint = footer_y + 10.0
    sw, sh = 12.0, 8.0
    notes.append(
        f'      <rect x="{fmt(x0)}" y="{fmt(fy_tint - 7)}" width="{fmt(sw)}" height="{fmt(sh)}" '
        f'fill="{COLOR_TINT_ORDER}" stroke="{COLOR_GRID_FAINT}" '
        f'stroke-width="{fmt(0.4 * PT)}" />'
    )
    notes.append(
        txt(x0 + 16, fy_tint, "Order only: no classical numeric value (Latin)",
            size=7 * PT, indent="      ")
    )
    tint2_x = x0 + 320
    notes.append(
        f'      <rect x="{fmt(tint2_x)}" y="{fmt(fy_tint - 7)}" width="{fmt(sw)}" height="{fmt(sh)}" '
        f'fill="{COLOR_TINT_SPECIAL}" stroke="{COLOR_GRID_FAINT}" '
        f'stroke-width="{fmt(0.4 * PT)}" />'
    )
    notes.append(
        txt(
            tint2_x + 16, fy_tint,
            xml_escape("Archaic numeral or extended value (Greek, Cyrillic, Hebrew finals)"),
            size=7 * PT, indent="      ",
        )
    )

    body_x = x0 + 64
    note_size = 7.2 * PT
    serif = FONT_LATIN
    footer_rows: list[tuple[str, str]] = [
        (
            "LATIN",
            xml_escape(
                "Alphabetical order only: A\u2013Z fill slots 1\u201326. Latin has no "
                "classical numeric values. English names sit under the letters (Z as zed)."
            ),
        ),
        (
            "GREEK",
            xml_escape("Isopsephy, archaic numerals in the gaps: ")
            + tspan("\u03dc \u03dd", font=serif, size=11)
            + xml_escape(" digamma 6 (stigma ")
            + tspan("\u03da \u03db", font=serif, size=11)
            + xml_escape(" stays in the same square), ")
            + tspan("\u03de \u03df", font=serif, size=11)
            + xml_escape(" koppa 90, ")
            + tspan("\u03e0 \u03e1", font=serif, size=11)
            + xml_escape(" sampi 900. Final sigma ")
            + tspan("\u03c2", font=serif, size=11)
            + xml_escape(" stays in the sigma square. Theta is 9."),
        ),
        (
            "CYRILLIC",
            xml_escape("Church Slavonic numerals give true values 1\u2013900. Modern Russian letters with no value: ")
            + tspan(" ".join(CYRILLIC_EXTRA_UPPER), font=serif, size=11)
            + xml_escape("   ")
            + tspan(" ".join(CYRILLIC_EXTRA_LOWER), font=serif, size=11),
        ),
        (
            "HEBREW",
            xml_escape("Gematria. The final forms ")
            + tspan(spaced("\u05da\u05dd\u05df\u05e3\u05e5"), font=FONT_HEBREW, size=13)
            + xml_escape(" take the extended values 500\u2013900 (parchment tint)."),
        ),
        (
            "ARABIC",
            xml_escape("Abjad, Mashriqi order (the mnemonic itself reads right to left): ")
            + tspan(ABJAD_WORDS, font=FONT_ARABIC, size=13),
        ),
    ]
    for k, (label, body) in enumerate(footer_rows):
        fy = footer_y + 22 + k * 11.4
        notes.append(txt(x0, fy, label, size=6.5 * PT, fill=COLOR_TITLE, weight="700",
                         extra='letter-spacing="0.7"', indent="      "))
        notes.append(txt(body_x, fy, body, size=note_size, indent="      "))

    for block in (grid, heads, cells, notes):
        block.append("    </g>")

    layers: list[str] = []
    layers.append(title_bar(frame, "Alphabet Reference  \u00b7  Order and Value", show_name_date=False))
    layers += ["\n".join(grid), "\n".join(heads), "\n".join(cells), "\n".join(notes)]

    comment = f"""  Manuscript practice template, BACK (synchronized alphabet table)
  Page: {PAGE_W_IN:g} in x {PAGE_H_IN:g} in landscape (US Letter)
  No drawing-grid frame. Print-safe margin of {BACK_MARGIN_IN:g} in.
  Print duplex, flip on the long edge (the 11 in edge). Flip the sheet
  over the top; this side is then right-side up.

  Table: 28 slots by order number in three groups (units 1-9, tens 10-90,
  hundreds 100-900 plus 1000). Each square holds the letter and its name
  in that script's own letters (capital and lowercase spellings where
  the script has case). Capitals and small letters share a cell.
  Row numbers 1-9 sit at the left of the UNITS group only. The 1000 row
  is labeled in place. Latin, Greek, Cyrillic,
  Hebrew, Arabic share each slot. Every column reads top to bottom.
  Fonts: Noto Serif (Latin, Greek, Cyrillic), Noto Serif Hebrew,
  Noto Naskh Arabic, Noto Sans (labels).

  Regenerate with make_template.py
"""
    desc = (
        "Back of a two-sided manuscript practice template: a synchronized alphabet "
        "table filling the page inside a 0.3 in print-safe margin, with no drawing-grid "
        "frame. Each square holds a letter and its name in that script (capital and "
        "lowercase spellings where the script has case). Latin (order only), Greek "
        "(isopsephy with archaic digamma, koppa, sampi; stigma and final sigma stay in "
        "the same square), Cyrillic (Church Slavonic numerals), Hebrew (gematria with "
        "finals as 500-900), and Arabic (abjad, 1-1000) share 28 slots in groups of 9. "
        "All columns read top to bottom. US Letter landscape."
    )
    header = svg_header(frame, "Alphabet Reference", desc, "back.svg", comment)
    return header + "\n".join(layers) + "\n</svg>\n"


# ---------------------------------------------------------------------------
# Glyph coverage (no tofu)
# ---------------------------------------------------------------------------


def verify_fonts() -> list[str]:
    """Return a list of problem strings; empty means all glyphs are present."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return [
            "fontTools is not installed; cannot pre-check cmap coverage. "
            "Visual inspection of the preview is still required."
        ]
    problems: list[str] = []
    joined = lambda *cols: "".join("".join(c) for c in cols)
    sets = {
        "latin": joined(LATIN_UPPER, LATIN_LOWER, LATIN_NAMES, LATIN_NAMES_UPPER),
        "greek": joined(GREEK_UPPER, GREEK_LOWER, GREEK_ALT_UPPER.values(), GREEK_ALT_LOWER.values(), GREEK_NAMES, GREEK_NAMES_UPPER),
        "cyrillic": joined(CYRILLIC_UPPER, CYRILLIC_LOWER, [CYRILLIC_EXTRA_UPPER, CYRILLIC_EXTRA_LOWER], CYRILLIC_NAMES, CYRILLIC_NAMES_UPPER),
        "hebrew": joined(HEBREW_LETTERS, HEBREW_NAMES),
        "arabic": joined(ARABIC_LETTERS, ARABIC_NAMES) + ABJAD_WORDS.replace(" ", ""),
    }
    for key, chars in sets.items():
        path = FONT_FILES[key]
        if not path.exists():
            problems.append(f"{key}: font file missing: {path}")
            continue
        font = TTFont(path)
        cmap = font.getBestCmap() or {}
        font.close()
        missing = sorted({c for c in chars if ord(c) not in cmap})
        if missing:
            problems.append(
                f"{key}: missing glyphs in {path.name}: "
                + " ".join(f"U+{ord(c):04X}({c})" for c in missing)
            )
    return problems


# ---------------------------------------------------------------------------
# Export (PNG previews, path SVGs, two-page PDF)
# ---------------------------------------------------------------------------


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def export_outputs(out_dir: Path, front: Path, back: Path) -> list[Path]:
    produced: list[Path] = []
    inkscape = shutil.which("inkscape")
    if not inkscape:
        print("note: inkscape not found; skipping PNG, path SVG, and PDF export", file=sys.stderr)
        return produced

    preview_front = out_dir / "preview_front.png"
    preview_back = out_dir / "preview_back.png"
    for src, dest in ((front, preview_front), (back, preview_back)):
        run(
            [
                inkscape,
                str(src),
                "--export-type=png",
                f"--export-filename={dest}",
                "--export-dpi=180",
                "--export-area-page",
            ]
        )
        produced.append(dest)

    front_paths = out_dir / "front_paths.svg"
    back_paths = out_dir / "back_paths.svg"
    for src, dest in ((front, front_paths), (back, back_paths)):
        run(
            [
                inkscape,
                str(src),
                "--export-text-to-path",
                "--export-plain-svg",
                f"--export-filename={dest}",
            ]
        )
        produced.append(dest)

    front_pdf = out_dir / "_front.pdf"
    back_pdf = out_dir / "_back.pdf"
    final_pdf = out_dir / "manuscript_template.pdf"
    for src, dest in ((front_paths, front_pdf), (back_paths, back_pdf)):
        run(
            [
                inkscape,
                str(src),
                "--export-type=pdf",
                f"--export-filename={dest}",
                "--export-area-page",
            ]
        )
    pdfunite = shutil.which("pdfunite")
    if pdfunite:
        run([pdfunite, str(front_pdf), str(back_pdf), str(final_pdf)])
    else:
        # Ghostscript fallback.
        gs = shutil.which("gs")
        if not gs:
            raise RuntimeError("neither pdfunite nor gs is available to merge the PDF")
        run(
            [
                gs,
                "-dBATCH",
                "-dNOPAUSE",
                "-q",
                "-sDEVICE=pdfwrite",
                f"-sOutputFile={final_pdf}",
                str(front_pdf),
                str(back_pdf),
            ]
        )
    front_pdf.unlink(missing_ok=True)
    back_pdf.unlink(missing_ok=True)
    produced.append(final_pdf)
    return produced


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def export_front_and_pdf(out_dir: Path, front: Path) -> list[Path]:
    """Export the front preview, a path SVG, and a two-page PDF.

    Leaves back.svg, back_paths.svg, and preview_back.png untouched, and
    builds the PDF from the new front_paths.svg plus the existing back_paths.svg.
    """
    produced: list[Path] = []
    inkscape = shutil.which("inkscape")
    if not inkscape:
        print("note: inkscape not found; skipping PNG, path SVG, and PDF export", file=sys.stderr)
        return produced

    preview_front = out_dir / "preview_front.png"
    run(
        [
            inkscape,
            str(front),
            "--export-type=png",
            f"--export-filename={preview_front}",
            "--export-dpi=180",
            "--export-area-page",
        ]
    )
    produced.append(preview_front)

    front_paths = out_dir / "front_paths.svg"
    run(
        [
            inkscape,
            str(front),
            "--export-text-to-path",
            "--export-plain-svg",
            f"--export-filename={front_paths}",
        ]
    )
    produced.append(front_paths)

    back_paths = out_dir / "back_paths.svg"
    if not back_paths.exists():
        back = out_dir / "back.svg"
        if not back.exists():
            raise RuntimeError("back_paths.svg (and back.svg) missing; cannot build the two-page PDF")
        run(
            [
                inkscape,
                str(back),
                "--export-text-to-path",
                "--export-plain-svg",
                f"--export-filename={back_paths}",
            ]
        )
        produced.append(back_paths)

    front_pdf = out_dir / "_front.pdf"
    back_pdf = out_dir / "_back.pdf"
    final_pdf = out_dir / "manuscript_template.pdf"
    run(
        [
            inkscape,
            str(front_paths),
            "--export-type=pdf",
            f"--export-filename={front_pdf}",
            "--export-area-page",
        ]
    )
    run(
        [
            inkscape,
            str(back_paths),
            "--export-type=pdf",
            f"--export-filename={back_pdf}",
            "--export-area-page",
        ]
    )
    pdfunite = shutil.which("pdfunite")
    if pdfunite:
        run([pdfunite, str(front_pdf), str(back_pdf), str(final_pdf)])
    else:
        gs = shutil.which("gs")
        if not gs:
            raise RuntimeError("neither pdfunite nor gs is available to merge the PDF")
        run(
            [
                gs,
                "-dBATCH",
                "-dNOPAUSE",
                "-q",
                "-sDEVICE=pdfwrite",
                f"-sOutputFile={final_pdf}",
                str(front_pdf),
                str(back_pdf),
            ]
        )
    front_pdf.unlink(missing_ok=True)
    back_pdf.unlink(missing_ok=True)
    produced.append(final_pdf)
    return produced


def export_back_and_pdf(out_dir: Path, back: Path) -> list[Path]:
    """Export the back preview, a path SVG, and a two-page PDF.

    Leaves front.svg, front_paths.svg, and preview_front.png untouched, and
    builds the PDF from the existing front_paths.svg plus the new back_paths.svg.
    """
    produced: list[Path] = []
    inkscape = shutil.which("inkscape")
    if not inkscape:
        print("note: inkscape not found; skipping PNG, path SVG, and PDF export", file=sys.stderr)
        return produced

    preview_back = out_dir / "preview_back.png"
    run(
        [
            inkscape,
            str(back),
            "--export-type=png",
            f"--export-filename={preview_back}",
            "--export-dpi=180",
            "--export-area-page",
        ]
    )
    produced.append(preview_back)

    back_paths = out_dir / "back_paths.svg"
    run(
        [
            inkscape,
            str(back),
            "--export-text-to-path",
            "--export-plain-svg",
            f"--export-filename={back_paths}",
        ]
    )
    produced.append(back_paths)

    front_paths = out_dir / "front_paths.svg"
    if not front_paths.exists():
        front = out_dir / "front.svg"
        if not front.exists():
            raise RuntimeError("front_paths.svg (and front.svg) missing; cannot build the two-page PDF")
        run(
            [
                inkscape,
                str(front),
                "--export-text-to-path",
                "--export-plain-svg",
                f"--export-filename={front_paths}",
            ]
        )
        produced.append(front_paths)

    front_pdf = out_dir / "_front.pdf"
    back_pdf = out_dir / "_back.pdf"
    final_pdf = out_dir / "manuscript_template.pdf"
    run(
        [
            inkscape,
            str(front_paths),
            "--export-type=pdf",
            f"--export-filename={front_pdf}",
            "--export-area-page",
        ]
    )
    run(
        [
            inkscape,
            str(back_paths),
            "--export-type=pdf",
            f"--export-filename={back_pdf}",
            "--export-area-page",
        ]
    )
    pdfunite = shutil.which("pdfunite")
    if pdfunite:
        run([pdfunite, str(front_pdf), str(back_pdf), str(final_pdf)])
    else:
        gs = shutil.which("gs")
        if not gs:
            raise RuntimeError("neither pdfunite nor gs is available to merge the PDF")
        run(
            [
                gs,
                "-dBATCH",
                "-dNOPAUSE",
                "-q",
                "-sDEVICE=pdfwrite",
                f"-sOutputFile={final_pdf}",
                str(front_pdf),
                str(back_pdf),
            ]
        )
    front_pdf.unlink(missing_ok=True)
    back_pdf.unlink(missing_ok=True)
    produced.append(final_pdf)
    return produced


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Generate a two-sided manuscript practice template.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory for front.svg, back.svg, previews, and the PDF",
    )
    p.add_argument("--preset", choices=sorted(PRESETS), default="14+14")
    p.add_argument("--margin", type=int, default=None)
    p.add_argument("--margin-right", type=int, default=None)
    p.add_argument("--col-a", type=int, default=None)
    p.add_argument("--col-b", type=int, default=None)
    p.add_argument("--gutter", type=int, default=None)
    p.add_argument(
        "--rows",
        type=int,
        default=None,
        help="Writing rows on the front (default: as many as fit with shared padding)",
    )
    p.add_argument("--padding", type=float, default=DEFAULT_PADDING)
    p.add_argument(
        "--shared-padding",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Shared half-cell band between adjacent rows (default). "
        "Use --no-shared-padding for exclusive pads above and below each row.",
    )
    p.add_argument("--no-drawing-grid", action="store_true")
    p.add_argument("--drawing-divs", type=int, default=DEFAULT_DRAWING_DIVS)
    p.add_argument(
        "--no-export",
        action="store_true",
        help="Write the editable SVGs only (no PNG, path SVG, or PDF)",
    )
    p.add_argument(
        "--back-only",
        action="store_true",
        help="Regenerate back.svg, preview_back.png, and the two-page PDF; "
        "leave front.svg and preview_front.png unchanged.",
    )
    return p.parse_args(argv)


def resolve_layout(args: argparse.Namespace) -> tuple[int, int, int, int, int]:
    left, a, gutter, b, right = PRESETS[args.preset]
    if args.margin is not None:
        left = args.margin
        if args.margin_right is None:
            right = args.margin
    if args.margin_right is not None:
        right = args.margin_right
    if args.col_a is not None:
        a = args.col_a
    if args.col_b is not None:
        b = args.col_b
    if args.gutter is not None:
        gutter = args.gutter
    return left, a, gutter, b, right


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    left, a, gutter, b, right = resolve_layout(args)
    unit = PAGE_W / UNITS_ACROSS
    padding = args.padding
    shared = bool(args.shared_padding)
    fitted = max_front_rows(padding, shared, unit)
    rows = args.rows if args.rows is not None else fitted
    if rows < 1:
        print("error: no rows fit with the current padding and drawing bands", file=sys.stderr)
        return 2

    problems = verify_fonts()
    if problems:
        for msg in problems:
            print(f"error: {msg}", file=sys.stderr)
        if any("missing" in m.lower() for m in problems):
            return 3

    out_dir: Path = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    front_path = out_dir / "front.svg"
    back_path = out_dir / "back.svg"
    drawing = not args.no_drawing_grid

    def write_back() -> None:
        back_frame = build_back_page_frame()
        back_path.write_text(
            build_back_svg(back_frame),
            encoding="utf-8",
        )

    if args.back_only:
        write_back()
        print(f"Wrote {back_path} (back only; front left unchanged)")
        if not args.no_export:
            try:
                produced = export_back_and_pdf(out_dir, back_path)
            except subprocess.CalledProcessError as exc:
                err = (exc.stderr or b"").decode("utf-8", "replace")[-800:]
                print(f"error: export failed: {err}", file=sys.stderr)
                return 4
            for out in produced:
                print(f"Wrote {out}")
        return 0

    try:
        front_frame = build_front_frame(
            left_u=left,
            col_a_u=a,
            gutter_u=gutter,
            col_b_u=b,
            right_u=right,
            rows=rows,
            padding=padding,
            shared_padding=shared,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    front_path.write_text(
        build_front_svg(front_frame, drawing_grid=drawing, drawing_divs=args.drawing_divs),
        encoding="utf-8",
    )
    # The approved back uses a frozen frame so a regenerate does not reflow it.
    if not back_path.exists():
        write_back()
        print(f"Wrote {back_path} (frozen alphabet-table frame)")

    unit_in = PAGE_W_IN / UNITS_ACROSS
    print(
        f"Wrote {front_path}\n"
        f"  front layout: margin {left} | A {a} | gutter {gutter} | B {b} | margin {right}\n"
        f"  {rows} rows"
        f"{'' if args.rows is not None else f' (auto-fit, max {fitted})'}  ·  "
        f"cell {unit_in:.5f} in square  ·  padding {padding:g} "
        f"{'shared' if shared else 'separate'}\n"
        f"  writing block {front_frame.content_h / DPI:.3f} in, centered  ·  "
        f"top/bottom drawing bands {front_frame.band_h / DPI:.3f} in  ·  "
        f"side inset {DRAWING_INSET_U:g} unit"
    )

    if not args.no_export:
        try:
            produced = export_front_and_pdf(out_dir, front_path)
        except subprocess.CalledProcessError as exc:
            err = (exc.stderr or b"").decode("utf-8", "replace")[-800:]
            print(f"error: export failed: {err}", file=sys.stderr)
            return 4
        for out in produced:
            print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
