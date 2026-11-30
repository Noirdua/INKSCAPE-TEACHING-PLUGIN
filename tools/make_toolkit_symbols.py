#!/usr/bin/env python3
"""Build the themed Inkscape symbol libraries for the teaching toolkit.

    symbols/manuscript_grids.svg      "Manuscript – Grids"
    symbols/manuscript_teaching.svg   "Manuscript – Teaching"
    symbols/manuscript_ornaments.svg  "Manuscript – Ornaments"
    symbols/manuscript_numerals.svg   "Manuscript – Numerals"
"""

from __future__ import annotations

from pathlib import Path

import make_symbols as ms
import toolkit_lib as t
from toolkit_lib import U, fmt, esc

PREVIEW_W = 12 * t.DPI


def symbol_xml(sid, title, desc, bits):
    inner = "\n      ".join(bits)
    return (
        f'    <symbol id="{sid}" style="overflow:visible">\n'
        f"      <title>{esc(title)}</title>\n"
        f"      <desc>{esc(desc)}</desc>\n"
        f"      {inner}\n"
        f"    </symbol>"
    )


def short_title(stitle):
    for sep in (" · drop", " (drop"):
        if sep in stitle:
            return stitle.split(sep)[0].rstrip(" ·")
    return stitle


def library(title, desc, items, preview_w=None):
    """items: list of (id, title, desc, w, h, bits). Flow-layout preview page."""
    PREVIEW_W = preview_w or globals()["PREVIEW_W"]
    gap_x, gap_y, cap_h = 26.0, 14.0, 20.0
    x0 = 30.0
    y = 64.0
    x = x0
    row_h = 0.0
    uses, caps = [], []
    for sid, stitle, _d, w, h, _b in items:
        if x + max(w, len(short_title(stitle)) * 5.4) > PREVIEW_W - 30 and x > x0:
            x = x0
            y += row_h + cap_h + gap_y
            row_h = 0.0
        uses.append(f'<use xlink:href="#{sid}" x="{fmt(x)}" y="{fmt(y)}" />')
        caps.append(t.text(x, y + h + 13, short_title(stitle), size=7 * t.PT, fill=t.C_LABEL))
        x += max(w, 70, len(short_title(stitle)) * 5.4) + gap_x
        row_h = max(row_h, h)
    page_h = y + row_h + cap_h + 30
    syms = "\n".join(symbol_xml(*it[:3], it[5]) for it in items)
    head = [
        t.text(30, 34, title, size=14 * t.PT, fill=t.C_TITLE, weight="700"),
        t.text(30, 50, "Inkscape symbol library · unit 11/36 in · drag pieces from Object › Symbols", size=7.5 * t.PT, fill=t.C_LABEL),
    ]
    body = "\n  ".join(head + uses + caps)
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg
   xmlns="http://www.w3.org/2000/svg"
   xmlns:xlink="http://www.w3.org/1999/xlink"
   width="{fmt(PREVIEW_W / t.DPI)}in"
   height="{fmt(page_h / t.DPI)}in"
   viewBox="0 0 {fmt(PREVIEW_W)} {fmt(page_h)}"
   version="1.1">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
  <defs>
{syms}
  </defs>
  <rect x="0" y="0" width="{fmt(PREVIEW_W)}" height="{fmt(page_h)}" style="fill:#ffffff" />
  {body}
</svg>
"""


def place(bits, x, y):
    return [f'<g transform="translate({fmt(x)},{fmt(y)})">' + "".join(bits) + "</g>"]


HINT = " Contains text: drop it, press Shift+Alt+D to unlink, then edit the text."


def teaching_items():
    items = []

    def add(sid, title, desc, w, h, bits):
        items.append((sid, title, desc, w, h, bits))

    w, h, b, _ = t.cells_block(1, 1, padded=False, kind="tracing")
    add("trace-cell", "Tracing cell", "Dashed light square for a gray guide letter (1u).", w, h, b)
    w, h, b, _ = t.cells_block(1, 1, padded=True, kind="tracing")
    add("trace-cell-padded", "Tracing cell, padded", "Tracing square with half-cell ascender/descender guides.", w, h, b)
    w, h, b, _ = t.cells_block(14, 1, padded=True, kind="tracing")
    add("trace-row-14", "Tracing row (14)", "14 tracing squares with padding, the width of one front column.", w, h, b)
    w, h, b, _ = t.tall_cells(1, kind="writing")
    add("tall-cell", "Tall cell (3 rows)", "3-square-tall writing cell. Baseline is the bottom of the middle square; room for Arabic and Latin descenders.", w, h, b)
    w, h, b, _ = t.tall_cells(1, kind="tracing")
    add("tall-cell-trace", "Tall tracing cell (3 rows)", "3-square-tall dashed cell for a gray guide letter.", w, h, b)
    w, h, b, _ = t.tall_cells(2, kind="writing", merged=True)
    add("tall-cell-2", "Tall cell, 2 wide", "3-square-tall, 2-square-wide merged cell (Arabic letter forms).", w, h, b)
    w, h, b, _ = t.tall_cells(14, kind="writing", merged=False)
    add("tall-row-14", "Tall row (14)", "14 writing cells, each 3 squares tall.", w, h, b)
    w, h, b, _ = t.tall_cells(14, kind="tracing", merged=False)
    add("tall-row-14-trace", "Tall tracing row (14)", "14 tracing cells, each 3 squares tall.", w, h, b)

    r = 0.32 * U
    add("stroke-marker", "Stroke marker · drop, Shift+Alt+D to unlink, then edit text",
        "Stroke-order marker with a generic # placeholder." + HINT, 2 * r, 2 * r, t.marker("#", r=r))
    add("stroke-marker-solid", "Stroke marker, solid · drop, Shift+Alt+D to unlink, then edit text",
        "Filled stroke-order marker with a generic # placeholder." + HINT, 2 * r, 2 * r, t.marker("#", r=r, filled=True))
    L = 2 * U
    add("arrow-straight", "Arrow, straight", "The one straight stroke-direction arrow (2u, pointing right). Rotate with Object > Transform or flip with H / V.",
        L, L, t.arrow_straight(L, angle_deg=0))
    add("arrow-dashed", "Arrow, dashed", "Dashed straight arrow for a lifted pen move. Rotate or flip as needed.", L, L, t.arrow_straight(L, dashed=True))
    S = 1.6 * U
    add("arrow-curve", "Arrow, curved", "The one curved stroke arrow (270°, clockwise). Flip with H or V for counter-clockwise; rotate as needed.",
        S, S, t.arrow_curved(S, clockwise=True))

    # Letter-model cell: 4u glyph square with guides, plus a 4-square practice strip.
    gw, gh, gb, _ = t.cells_block(1, 1, u=4 * U, padded=False, kind="writing")
    pw, ph, pb, _ = t.cells_block(4, 1, padded=True, kind="writing")
    model = gb + [t.rect(0, 0, 4 * U, 4 * U, stroke=t.C_OUTER, sw=t.SW_OUTER)]
    model += place(pb, 0, 4 * U + 0.25 * U)
    add("letter-model", "Letter model cell", "Large 4u glyph square with midlines and a 4-square practice strip below.",
        4 * U, 4 * U + 0.25 * U + ph, model)

    add("checkbox", "Checkbox", "0.5u checkbox.", 0.5 * U, 0.5 * U, t.checkbox())
    add("stars-3", "3 stars", "Self-assessment: color in 1–3 stars.", 3 * U, U, t.stars3())
    add("smileys-3", "Smileys", "Self-assessment faces: happy, okay, not yet.", 3 * U, U, t.smileys3())
    add("scale-1-5", "Scale 1–5", "Self-assessment scale: circle 1–5." + HINT, 5 * U, U, t.scale_1_to_5())
    add("note-box", "Teacher note box", "8u × 4u note box with ruled lines." + HINT, 8 * U, 4 * U, t.note_box())
    add("note-box-small", "Teacher note, small", "6u × 3u note box." + HINT, 6 * U, 3 * U, t.note_box(w=6 * U, h=3 * U, title="Note"))

    hb = t.header_bar(0, 0, 32 * U, [("Lesson #", 0.9), ("Date", 1.4), ("Student", 2.4), ("Script", 1.6), ("Focus letters", 2.4)])
    add("lesson-header", "Lesson header bar", "32u header: lesson #, date, student, script, focus letters." + HINT, 32 * U, 1.5 * U, hb)

    for n in (3, 4, 5):
        w, h, b = t.word_cell(n)
        add(f"word-cell-{n}", f"Word cell ({n})", f"One word box spanning {n} squares, with padding guides.", w, h, b)
    w, h, b = t.word_cell(5, kind="tracing")
    add("word-cell-5-trace", "Word cell, tracing (5)", "Dashed 5-square word box for a gray guide word.", w, h, b)
    w, h, b = t.word_cell(5, tall=True)
    add("word-cell-5-tall", "Tall word cell (5)", "5-square word box, 3 squares tall, baseline at 2u.", w, h, b)
    w, h, b = t.word_cell(5, kind="tracing", tall=True)
    add("word-cell-5-tall-trace", "Tall word cell, tracing (5)", "Dashed 5-square, 3-square-tall word box.", w, h, b)

    add("dictation-line", "Dictation line", "14u handwriting line: top, midline, baseline.", 14 * U, 1.5 * U, t.dictation_line())
    block = []
    for i in range(5):
        block += place(t.dictation_line(14 * U), 0, i * 1.5 * U)
    add("dictation-5", "Dictation, 5 lines", "Five dictation lines. Drop a Stroke marker at the start of a line and unlink it if you want it numbered.", 14 * U, 7.5 * U, block)

    add("matching-5", "Matching column (5)", "Connect-the-letters: letter boxes with dots, and answer lines.", 10 * U, 7.5 * U, t.matching_column(5))
    add("dir-rtl", "Direction marker (RTL)", "Reading/writing direction marker, right to left. Flip with H for left to right.", 3 * U, U, t.direction_marker(True))

    rc = t.rubric_cell()
    add("rubric-cell", "Rubric cell", "3u × 1.5u rubric cell with writing lines.", 3 * U, 1.5 * U, rc)
    row = [t.rect(0, 0, 6 * U, 1.5 * U, fill=t.C_HEAD, stroke=t.C_BORDER, sw=t.SW_BOX)]
    for i in range(4):
        row += place(t.rubric_cell(), 6 * U + i * 3 * U, 0)
        row.append(t.text(6 * U + i * 3 * U + 3 * U - 5, 10, str(i + 1), size=6.5 * t.PT, fill=t.C_LABEL, anchor="end", weight="700"))
    add("rubric-row", "Rubric row", "Criterion cell plus four level cells (1–4)." + HINT, 18 * U, 1.5 * U, row)
    add("stamp", "Stamp / sticker circle", "2.5u circle for a stamp or sticker.", 2.5 * U, 2.5 * U, t.stamp_circle())
    return items


def ornament_items():
    items = []

    def add(sid, title, desc, w, h, bits):
        items.append((sid, title, desc, w, h, bits))

    add("initial-box", "Initial box (3u)", "Parchment box for a decorated initial, with faint centre guides.", 3 * U, 3 * U, t.initial_box())
    add("initial-box-2", "Initial box (2u)", "Smaller 2u initial box.", 2 * U, 2 * U, t.initial_box(2 * U))
    add("illuminated-4", "Illuminated frame (4u)", "4u illumination frame with corner flourishes and a dashed letter area.", 4 * U, 4 * U, t.illuminated_frame())
    add("illuminated-6", "Illuminated frame (6u)", "Large 6u illumination frame.", 6 * U, 6 * U, t.illuminated_frame(6 * U))
    S = 2 * U
    add("corner-flourish", "Corner flourish", "Corner flourish (2u, top-left). Flip with H / V and rotate for the other three corners.", S, S, t.corner_flourish(S))
    L = 3 * U
    add("corner-flourish-large", "Corner flourish, large", "3u corner flourish for page frames. Flip with H / V for the other corners.", L, L, t.corner_flourish(L))
    add("fleuron", "Fleuron", "Small four-petal ornament (1u).", U, U, t.fleuron())
    add("fleuron-small", "Fleuron, small", "0.5u ornament for line ends.", 0.5 * U, 0.5 * U, t.fleuron(0.5 * U))
    add("divider-14", "Divider (14u)", "Column-width section divider with a centre diamond.", 14 * U, 0.6 * U, t.divider())
    add("divider-6", "Divider (6u)", "Short divider.", 6 * U, 0.6 * U, t.divider(6 * U))
    add("vine-8", "Margin vine (8u)", "Vertical vine for the side margins, 1.5u wide.", 1.5 * U, 8 * U, t.margin_vine())
    add("vine-16", "Margin vine (16u)", "Taller margin vine.", 1.5 * U, 16 * U, t.margin_vine(h=16 * U))
    return items


# Everything parametric is now made by the Extensions > Manuscript menu (extensions/), so the symbol
# library keeps only artwork that is easier to drag than to generate: the 32 glyph outlines
# (planets, zodiac, elements, alchemical signs, nodes) and two ornaments.
OLD_COUNTS = {"grids": 10, "teaching": 39, "ornaments": 12, "arabic_forms": 3, "numerals": 38, "geometry": 182,
              "esoteric": 37}
KEEP_ORNAMENTS = ("corner-flourish", "fleuron")
TREE_PIECES = ("eso-tree-skeleton", "eso-tree-editable", "eso-tree-letters", "eso-sephirah", "eso-path-disc")
OBSOLETE_FILES = ("manuscript_grids.svg", "manuscript_teaching.svg", "manuscript_ornaments.svg",
                  "manuscript_arabic_forms.svg", "manuscript_numerals.svg", "manuscript_geometry.svg",
                  "manuscript_esoteric.svg")


def build(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in OBSOLETE_FILES:
        (out_dir / name).unlink(missing_ok=True)
    import make_toolkit_esoteric as esoteric
    glyphs = [it for it in esoteric.symbol_items() if it[0] not in TREE_PIECES]
    orn = [it for it in ornament_items() if it[0] in KEEP_ORNAMENTS]
    items = glyphs + orn
    (out_dir / "manuscript_glyphs.svg").write_text(
        library("Manuscript – Glyphs", "The 32 astrological, alchemical and elemental glyph outlines (planets, zodiac, "
                "lunar nodes, fire/water/air/earth, spirit, sulfur, salt, circled cross) and two ornaments (corner flourish, "
                "fleuron). Everything geometric, every grid, cell, numeral cell, teaching piece and the Tree of Life is "
                "made by the Extensions > Manuscript menu instead.", items, preview_w=1100.0),
        encoding="utf-8")
    return {"glyphs": len(glyphs), "ornaments": len(orn), "total": len(items), "old_total": sum(OLD_COUNTS.values()),
            "old": dict(OLD_COUNTS)}


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "toolkit" / "symbols"
    print(build(out))
