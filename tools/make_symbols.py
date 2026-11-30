#!/usr/bin/env python3
"""Build an Inkscape symbol library from the manuscript template pieces.

Writes manuscript_symbols.svg (and, if Inkscape is available, preview_symbols.png).

    python3 make_symbols.py
    python3 make_symbols.py --no-export
"""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
from pathlib import Path

import make_template as mt

UNIT = mt.PAGE_W / mt.UNITS_ACROSS  # 11/36 in at 96 px/in
PADDING = mt.DEFAULT_PADDING  # 0.5
ROWS = 16
COLS = 14
DIVS = mt.DEFAULT_DRAWING_DIVS  # 4
TILE = UNIT / DIVS
PT = mt.PT

# Stroke widths, matching front.svg / back.svg.
SW_BODY = 0.85 * PT  # #5B6C82 cell/column border
SW_CELL = 0.55 * PT  # #6E7F94 vertical cell rules
SW_MID = 0.35 * PT  # #A9B8C9 midlines
SW_PAD = 0.32 * PT  # #B5C2CF dotted padding guides
SW_GRID = 0.22 * PT  # #D0D7DF fine drawing grid
SW_EDGE = 0.25 * PT  # #C2CBD4 drawing-panel edge
SW_CELL_FRAME = 0.50 * PT  # empty alphabet-cell frame

PAD_DASH = f"{mt.fmt(0.7 * PT)} {mt.fmt(1.15 * PT)}"

FONT_UI = mt.FONT_UI


def block_height() -> float:
    return mt.grid_height_units(ROWS, PADDING, True) * UNIT


def side_width() -> float:
    # Front side drawing panel: margin 2u minus 0.5u trim inset = 1.5u.
    return (2.0 - mt.DRAWING_INSET_U) * UNIT


def side_height() -> float:
    inset = mt.DRAWING_INSET_U * UNIT
    return mt.PAGE_H - 2 * inset


def band_size() -> tuple[float, float]:
    """Top/bottom drawing band, matching the current front page."""
    frame = mt.build_front_frame(
        left_u=2, col_a_u=COLS, gutter_u=4, col_b_u=COLS, right_u=2,
        rows=ROWS, padding=PADDING, shared_padding=True,
    )
    return frame.x_right - frame.x_a, frame.band_h


def back_cell_size() -> tuple[float, float]:
    """Empty alphabet-reference cell, matching the current back table."""
    frame = mt.build_back_page_frame()
    width = frame.x_right - frame.x_a
    gap = 12.0
    value_w = mt.VALUE_COL_W
    n_scripts = 5
    script_w = (width - 2 * gap - value_w) / (3 * n_scripts)
    y0, y1 = frame.content_y0, frame.content_y1
    gh_h, ch_h = 16.0, 22.0
    footer_h = 72.0
    top = y0 + 4.0
    body_y = top + gh_h + ch_h
    row_h = (y1 - 2.0 - footer_h - 6.0 - body_y) / 10
    return script_w, row_h


def style(**kwargs: object) -> str:
    parts = [f"{k.replace('_', '-')}:{v}" for k, v in kwargs.items() if v is not None]
    return ";".join(parts)


def path(d: str, **st) -> str:
    return f'<path d="{d}" style="{style(**st)}" />'


def rect(x: float, y: float, w: float, h: float, **st) -> str:
    return (
        f'<rect x="{mt.fmt(x)}" y="{mt.fmt(y)}" width="{mt.fmt(w)}" '
        f'height="{mt.fmt(h)}" style="{style(**st)}" />'
    )


def grid_lines(w: float, h: float, tile: float, ox: float = 0.0, oy: float = 0.0) -> str:
    """Fine-grid path covering [0,w] x [0,h], phase-aligned to (ox, oy)."""

    def ticks(start: float, length: float, phase: float, step: float) -> list[float]:
        if length <= 0 or step <= 0:
            return []
        end = start + length
        n0 = math.ceil((start - phase) / step - 1e-9)
        t = phase + n0 * step
        out: list[float] = []
        while t <= end + 1e-9:
            if start - 1e-9 <= t <= end + 1e-9:
                out.append(t)
            t += step
        return out

    segs: list[str] = []
    for x in ticks(0.0, w, ox, tile):
        segs.append(f"M {mt.fmt(x)} 0 V {mt.fmt(h)}")
    for y in ticks(0.0, h, oy, tile):
        segs.append(f"M 0 {mt.fmt(y)} H {mt.fmt(w)}")
    return " ".join(segs)


def drawing_panel(w: float, h: float, origin: tuple[float, float] = (0.0, 0.0)) -> list[str]:
    ox, oy = origin
    d = grid_lines(w, h, TILE, ox, oy)
    return [
        path(
            d,
            fill="none",
            stroke=mt.COLOR_DRAWING,
            stroke_width=mt.fmt(SW_GRID),
            stroke_linecap="butt",
        ),
        rect(
            0, 0, w, h,
            fill="none",
            stroke=mt.COLOR_DRAWING_EDGE,
            stroke_width=mt.fmt(SW_EDGE),
        ),
    ]


def writing_block(cols: int, rows: int, include_padding: bool) -> tuple[float, float, list[str]]:
    """Return (width, height, inner SVG) for a writing square/row/column."""
    w = cols * UNIT
    if include_padding:
        h = mt.grid_height_units(rows, PADDING, True) * UNIT
        y0 = 0.0
        pad = PADDING
        shared = True
    else:
        h = rows * UNIT
        y0 = 0.0
        pad = 0.0
        shared = True
    bodies = mt.row_bodies(y0, rows, UNIT, pad, shared)
    bits: list[str] = []
    for by0, by1 in bodies:
        bits.append(
            rect(
                0, by0, w, by1 - by0,
                fill="none",
                stroke=mt.COLOR_BORDER_OUTER,
                stroke_width=mt.fmt(SW_BODY),
            )
        )
    if cols > 1:
        inner_v = [i * UNIT for i in range(1, cols)]
        bits.append(
            path(
                mt.vertical_segments(inner_v, bodies),
                fill="none",
                stroke=mt.COLOR_BORDER,
                stroke_width=mt.fmt(SW_CELL),
                stroke_linecap="butt",
            )
        )
    mids_h = [(a + b) / 2.0 for a, b in bodies]
    mids_v = [(i + 0.5) * UNIT for i in range(cols)]
    bits.append(
        path(
            mt.horizontals(mids_h, 0, w),
            fill="none",
            stroke=mt.COLOR_HELPER,
            stroke_width=mt.fmt(SW_MID),
            stroke_linecap="butt",
        )
    )
    bits.append(
        path(
            mt.vertical_segments(mids_v, bodies),
            fill="none",
            stroke=mt.COLOR_HELPER,
            stroke_width=mt.fmt(SW_MID),
            stroke_linecap="butt",
        )
    )
    if include_padding:
        pad_ys = mt.padding_guide_ys(y0, rows, UNIT, pad, shared)
        bits.append(
            path(
                mt.horizontals(pad_ys, 0, w),
                fill="none",
                stroke=mt.COLOR_PADDING,
                stroke_width=mt.fmt(SW_PAD),
                stroke_linecap="butt",
                stroke_dasharray=PAD_DASH,
            )
        )
    return w, h, bits


def symbol(sid: str, title: str, desc: str, w: float, h: float, inner: list[str]) -> str:
    body = "\n    ".join(inner)
    return (
        f'    <symbol id="{sid}">\n'
        f"      <title>{mt.xml_escape(title)}</title>\n"
        f"      <desc>{mt.xml_escape(desc)}</desc>\n"
        f"      {body}\n"
        f"    </symbol>"
    )


def caption(x: float, y: float, text: str, size: float = 9.0) -> str:
    return (
        f'<text x="{mt.fmt(x)}" y="{mt.fmt(y)}" text-anchor="start" '
        f'font-family="{FONT_UI}" font-size="{mt.fmt(size)}" font-weight="500" '
        f'fill="{mt.COLOR_TITLE}">{mt.xml_escape(text)}</text>'
    )


def build_svg() -> str:
    square_w, square_h, square_bits = writing_block(1, 1, include_padding=False)
    padded_w, padded_h, padded_bits = writing_block(1, 1, include_padding=True)
    row_w, row_h, row_bits = writing_block(COLS, 1, include_padding=True)
    col_w, col_h, col_bits = writing_block(COLS, ROWS, include_padding=True)

    gutter_w, gutter_h = 4 * UNIT, block_height()
    # Phase the gutter grid to the writing-body top (0.5u), as on the front.
    gutter_bits = drawing_panel(gutter_w, gutter_h, origin=(0.0, PADDING * UNIT))

    side_w, side_h = side_width(), side_height()
    side_bits = drawing_panel(side_w, side_h, origin=(0.0, 0.0))

    band_w, band_h = band_size()
    band_bits = drawing_panel(band_w, band_h, origin=(0.0, 0.0))

    tile_bits = drawing_panel(UNIT, UNIT, origin=(0.0, 0.0))

    blank_bits = [
        rect(
            0, 0, gutter_w, gutter_h,
            fill="#F7F8FA",
            stroke=mt.COLOR_DRAWING_EDGE,
            stroke_width=mt.fmt(SW_EDGE),
        )
    ]

    cell_w, cell_h = back_cell_size()
    cell_bits = [
        rect(
            0, 0, cell_w, cell_h,
            fill="#ffffff",
            stroke=mt.COLOR_BORDER,
            stroke_width=mt.fmt(SW_CELL_FRAME),
        )
    ]

    unit_in = mt.PAGE_W_IN / mt.UNITS_ACROSS
    symbols = [
        symbol(
            "writing-square",
            "Writing square (with midlines)",
            f"One 1×1 unit writing square ({unit_in:.5f} in) with faint midlines, "
            "matching the front template.",
            square_w, square_h, square_bits,
        ),
        symbol(
            "writing-square-padded",
            "Writing square (shared padding)",
            "One writing square with a half-cell ascender band above and a "
            "half-cell descender band below (shared-padding style). Dotted "
            "guides mark the outer edges of the padding.",
            padded_w, padded_h, padded_bits,
        ),
        symbol(
            "writing-row-14",
            "Writing row (14 squares, shared padding)",
            "A single padded row of 14 writing squares, the width of one "
            "front-page column.",
            row_w, row_h, row_bits,
        ),
        symbol(
            "writing-column-14x16",
            "Writing column (14 × 16, shared padding)",
            "A full front-page writing column: 16 rows of 14 squares with a "
            "shared half-cell padding band between rows (24.5 units tall).",
            col_w, col_h, col_bits,
        ),
        symbol(
            "drawing-gutter",
            "Drawing grid, gutter (4 × 24.5 units)",
            "Fine drawing grid for the 4-unit gutter, the height of the "
            "writing block. The grid is phased to the writing-body top so it "
            "aligns when placed beside the column symbol.",
            gutter_w, gutter_h, gutter_bits,
        ),
        symbol(
            "drawing-side",
            "Drawing grid, side border (1.5 units)",
            "Fine drawing grid for a front-page side margin panel: 1.5 units "
            "wide (2-unit margin minus the 0.5-unit trim inset) by the page "
            "height minus the two trim insets.",
            side_w, side_h, side_bits,
        ),
        symbol(
            "drawing-band",
            "Drawing grid, top/bottom band",
            "Fine drawing grid for a front-page top or bottom band: 32 units "
            "wide (the two writing columns plus the gutter) by the leftover "
            "band height of the current front page.",
            band_w, band_h, band_bits,
        ),
        symbol(
            "drawing-tile",
            "Drawing grid tile (1 × 1 unit)",
            "One 1-unit square of the fine drawing grid (4 subdivisions per "
            "unit). Tile this to fill a custom drawing area.",
            UNIT, UNIT, tile_bits,
        ),
        symbol(
            "gutter-blank",
            "Blank gutter (4 units)",
            "A blank 4-unit gutter strip the height of the writing block, "
            "with no drawing grid.",
            gutter_w, gutter_h, blank_bits,
        ),
        symbol(
            "alphabet-cell",
            "Alphabet reference cell (empty)",
            "Empty cell frame from the back-page alphabet table, for building "
            "new reference sheets. Size matches the current back table cell.",
            cell_w, cell_h, cell_bits,
        ),
    ]

    # Preview page: 12 in × 13 in, 96 px/in, so pieces appear at true size.
    page_w, page_h = 12.0 * mt.DPI, 13.0 * mt.DPI
    m = 36.0
    gap = 24.0

    uses: list[str] = [
        f'<rect x="0" y="0" width="{mt.fmt(page_w)}" height="{mt.fmt(page_h)}" '
        f'style="fill:#ffffff;stroke:none" />',
        f'<text x="{mt.fmt(m)}" y="48" font-family="{FONT_UI}" font-size="22" '
        f'font-weight="700" fill="{mt.COLOR_TITLE}">Manuscript Practice</text>',
        f'<text x="{mt.fmt(m)}" y="70" font-family="{FONT_UI}" font-size="11" '
        f'fill="{mt.COLOR_SUB}">Inkscape symbol library  ·  unit = 11/36 in '
        f'({unit_in:.5f} in, {mt.fmt(UNIT)} px at 96 px/in)  ·  '
        f'drag from Object › Symbols (Ctrl+Shift+Y)</text>',
    ]

    # Row of small symbols.
    y_small = 100.0
    small: list[tuple[str, str, float, float]] = [
        ("writing-square", "Writing square (with midlines)", square_w, square_h),
        ("writing-square-padded", "Writing square (shared padding)", padded_w, padded_h),
        ("drawing-tile", "Drawing grid tile (1 × 1 unit)", UNIT, UNIT),
        ("alphabet-cell", "Alphabet reference cell (empty)", cell_w, cell_h),
    ]
    x = m
    cap_y = y_small + max(h for *_, h in small) + 16
    for sid, title, w, h in small:
        uses.append(f'<use xlink:href="#{sid}" x="{mt.fmt(x)}" y="{mt.fmt(y_small)}" />')
        uses.append(caption(x, cap_y, title, 8.5))
        x += max(w, 140) + gap

    # Padded row of 14, under the small symbols.
    y_row = cap_y + 28
    uses.append(f'<use xlink:href="#writing-row-14" x="{mt.fmt(m)}" y="{mt.fmt(y_row)}" />')
    uses.append(caption(m, y_row + row_h + 16, "Writing row (14 squares, shared padding)", 8.5))

    # Large blocks: column, gutter, blank gutter, side strip.
    y_big = y_row + row_h + 40
    x = m
    big: list[tuple[str, str, float, float]] = [
        ("writing-column-14x16", "Writing column (14 × 16, shared padding)", col_w, col_h),
        ("drawing-gutter", "Gutter grid (4 × 24.5 u)", gutter_w, gutter_h),
        ("gutter-blank", "Blank gutter (4 u)", gutter_w, gutter_h),
        ("drawing-side", "Side border (1.5 u)", side_w, side_h),
    ]
    for sid, title, w, h in big:
        uses.append(f'<use xlink:href="#{sid}" x="{mt.fmt(x)}" y="{mt.fmt(y_big)}" />')
        uses.append(caption(x, y_big + h + 16, title, 8.5))
        x += w + gap

    # Top/bottom band along the bottom, after the tallest big symbol (the side strip).
    y_band = y_big + side_h + 36
    uses.append(f'<use xlink:href="#drawing-band" x="{mt.fmt(m)}" y="{mt.fmt(y_band)}" />')
    uses.append(caption(m, y_band + band_h + 16, "Drawing grid, top/bottom band", 8.5))

    comment = f"""  Manuscript Practice — Inkscape symbol library
  Unit: 1/36 of 11 in = {unit_in:.6f} in ({mt.fmt(UNIT)} px at 96 px/in)
  Writing pieces match the front page: {COLS} cells, {ROWS} rows,
  shared {PADDING:g}-cell padding. Drawing panels use the fine
  {DIVS}-divisions-per-unit grid.

  Open in Inkscape and use Object › Symbols (Ctrl+Shift+Y), or copy
  this file into the user symbols folder (see README_symbols.txt).

  Regenerate with make_symbols.py
"""
    uses_joined = "\n  ".join(uses)
    symbols_joined = "\n\n".join(symbols)
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!--
{comment}-->
<svg
   xmlns="http://www.w3.org/2000/svg"
   xmlns:xlink="http://www.w3.org/1999/xlink"
   width="{mt.fmt(page_w / mt.DPI)}in"
   height="{mt.fmt(page_h / mt.DPI)}in"
   viewBox="0 0 {mt.fmt(page_w)} {mt.fmt(page_h)}"
   version="1.1">
  <title>Manuscript Practice</title>
  <desc>Inkscape symbol library of writing squares, padded rows and columns,
drawing-grid panels, and an empty alphabet-reference cell from the
manuscript practice template. Unit = 11/36 in at 96 px/in.</desc>
  <defs>

{symbols_joined}

  </defs>

  {uses_joined}
</svg>
"""


def export_preview(svg_path: Path, png_path: Path) -> None:
    inkscape = shutil.which("inkscape")
    if not inkscape:
        print("note: inkscape not found; skipping preview PNG", file=sys.stderr)
        return
    subprocess.run(
        [
            inkscape,
            str(svg_path),
            "--export-type=png",
            f"--export-filename={png_path}",
            "--export-dpi=120",
            "--export-area-page",
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    print(f"Wrote {png_path}")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build the Manuscript Practice symbol library.")
    p.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory for manuscript_symbols.svg and preview_symbols.png",
    )
    p.add_argument("--no-export", action="store_true", help="Write the SVG only")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out_dir: Path = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "manuscript_symbols.svg"
    svg_path.write_text(build_svg(), encoding="utf-8")
    print(f"Wrote {svg_path}")
    if not args.no_export:
        try:
            export_preview(svg_path, out_dir / "preview_symbols.png")
        except subprocess.CalledProcessError as exc:
            err = (exc.stderr or b"").decode("utf-8", "replace")[-800:]
            print(f"error: export failed: {err}", file=sys.stderr)
            return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
