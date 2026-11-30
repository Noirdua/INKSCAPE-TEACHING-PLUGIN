#!/usr/bin/env python3
"""Tracing worksheet generator (gray outline guide letters in template squares).

    python3 make_worksheet.py --script hebrew --letters אבג
    python3 make_worksheet.py --script latin --letters "Aa Bb" --title "Week 1"
    python3 make_worksheet.py --script arabic --letters ابت --pdf
    python3 make_worksheet.py --script latin --letters abc --stroke-guides --pdf

Each letter gets a section: a solid model glyph with its name in a
3-square-tall cell, and one 3-square-tall practice row (first half traced,
then blank squares). A final row traces the whole letter string. RTL scripts (Hebrew,
Arabic) mirror the layout: model on the right, rows start at the right.
Up to five letters per page; more letters make more pages.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

import make_template as mt
import stroke_data
import stroke_render
import toolkit_lib as t
from toolkit_lib import U, fmt, MARGIN as M, PAGE_W as W, PAGE_H as H

SCRIPTS = {
    # font css, font file, rtl, reference char, reference height in units, baseline (units below body top)
    "hebrew": (t.FONT_HEBREW, mt.FONT_FILES["hebrew"], True, "ב", 0.78, 0.9),
    "arabic": (t.FONT_ARABIC, mt.FONT_FILES["arabic"], True, "ا", 1.05, 0.78),
    "latin": (t.FONT_SERIF, mt.FONT_FILES["latin"], False, "H", 0.86, 0.93),
    "greek": (t.FONT_SERIF, mt.FONT_FILES["greek"], False, "Η", 0.86, 0.93),
    "cyrillic": (t.FONT_SERIF, mt.FONT_FILES["cyrillic"], False, "Н", 0.86, 0.93),
}

NAME_LISTS = {
    "hebrew": (mt.HEBREW_LETTERS, mt.HEBREW_NAMES),
    "arabic": (mt.ARABIC_LETTERS, mt.ARABIC_NAMES),
    "latin": (mt.LATIN_UPPER + mt.LATIN_LOWER, mt.LATIN_NAMES + mt.LATIN_NAMES),
    "greek": (mt.GREEK_UPPER + mt.GREEK_LOWER, mt.GREEK_NAMES + mt.GREEK_NAMES),
    "cyrillic": (mt.CYRILLIC_UPPER + mt.CYRILLIC_LOWER, mt.CYRILLIC_NAMES + mt.CYRILLIC_NAMES),
}

PER_PAGE = 5
SECTION_GAP = 0.5 * U


@lru_cache(maxsize=None)
def font(path):
    return TTFont(str(path))


def glyph_height_em(path, ch):
    f = font(path)
    gs = f.getGlyphSet()
    name = f.getBestCmap().get(ord(ch))
    if name is None:
        raise SystemExit(f"error: {ch!r} is not in {path.name}")
    pen = BoundsPen(gs)
    gs[name].draw(pen)
    b = pen.bounds or (0, 0, 0, 0)
    return (b[3] - b[1]) / f["head"].unitsPerEm


def glyph_width_em(path, ch):
    f = font(path)
    gs = f.getGlyphSet()
    name = f.getBestCmap().get(ord(ch))
    pen = BoundsPen(gs)
    gs[name].draw(pen)
    b = pen.bounds or (0, 0, 0, 0)
    return (b[2] - b[0]) / f["head"].unitsPerEm


MAX_W_U = 0.80  # a guide glyph may use at most this share of the square's width


def fit_size(path, ch, size_per_u, u):
    w = glyph_width_em(path, ch) * size_per_u * u
    size = size_per_u * u
    return size * min(1.0, MAX_W_U * u / w) if w > 0 else size


def check_coverage(path, chars):
    cmap = font(path).getBestCmap()
    return [c for c in chars if not c.isspace() and ord(c) not in cmap]


def letter_name(script, ch):
    letters, names = NAME_LISTS[script]
    for l, n in zip(letters, names):
        if l == ch and n:
            return n
    return ""


def glyph(cx, top, ch, size, baseline_u, u, *, css, rtl, mode, fpath=None):
    if fpath is not None:
        size = fit_size(fpath, ch, size / u, u)
    y = top + baseline_u * u
    if mode == "trace":
        style = f'style="fill:{t.C_TRACE_FILL};stroke:{t.C_TRACE_STROKE};stroke-width:{fmt(0.45 * t.PT)};stroke-linejoin:round"'
    else:
        style = f'style="fill:{t.C_LETTER}"'
    d = ' direction="rtl" unicode-bidi="isolate"' if rtl else ""
    return (f'<text class="ms-glyph" x="{fmt(cx)}" y="{fmt(y)}" text-anchor="middle" font-family="{css}" '
            f'font-size="{fmt(size)}"{d} {style}>{t.esc(ch)}</text>')


def build_page(script, letters, page_no, pages, title, all_letters, stroke_guides=False):
    css, fpath, rtl, ref, ref_h, base_u = SCRIPTS[script]
    size_per_u = ref_h / glyph_height_em(fpath, ref)  # font-size per unit of cell
    model_w = 5 * U
    cols = int((W - 2 * M - model_w - 0.5 * U) // U)
    grid_w = cols * U
    if rtl:
        gx = M
        mx = W - M - model_w
    else:
        mx = M
        gx = W - M - grid_w
    y0 = M + 24 + 1.5 * U + 12
    fields = [("Name", 2.4), ("Date", 1.3), ("Script", 1.2), ("Letters", 1.8), ("Page", 0.6)]
    head = t.page_title(M, M + 12, title) + t.header_bar(M, M + 24, W - 2 * M, fields)
    tot = sum(w for _, w in fields)
    fx = [M + (W - 2 * M) * sum(w for _, w in fields[:i]) / tot for i in range(len(fields))]
    fy = M + 24 + 1.5 * U - 12
    head.append(t.text(fx[2] + 6, fy, script.capitalize(), size=9 * t.PT, fill=t.C_SUB))
    head.append(t.text(fx[3] + 6, fy + 1, " ".join(all_letters), size=11 * t.PT, fill=t.C_LETTER, font=css,
                       rtl=rtl, anchor="start" if not rtl else "end") if not rtl else
                t.text(fx[4] - 8, fy + 1, " ".join(all_letters), size=11 * t.PT, fill=t.C_LETTER, font=css, rtl=True, anchor="start"))
    head.append(t.text(fx[4] + 6, fy, f"{page_no} / {pages}", size=9 * t.PT, fill=t.C_SUB))
    head.append(t.text(W - M, M + 12, f"{script.capitalize()} · {'right to left' if rtl else 'left to right'}",
                       size=7.5 * t.PT, fill=t.C_LABEL, anchor="end"))
    head += t.footer_mark(label="Manuscript Practice tracing worksheet")
    cells, guides, models = [], [], []
    sec_h = 3 * U
    SECTION_GAP = 0.15 * U

    def col_x(i):  # cell i in writing order
        return gx + (cols - 1 - i) * U if rtl else gx + i * U

    y = y0
    for ch in letters:
        # model panel: 3x3 cell, baseline at the bottom of the middle square
        models.append(t.rect(mx, y, model_w, sec_h, fill="#FFFFFF", stroke=t.C_BORDER, sw=t.SW_BOX))
        sq = 3 * U
        sq_x = mx + model_w - sq - 0.15 * U if not rtl else mx + 0.15 * U
        w_, h_, b, base = t.tall_cells(3, u=U)
        models.append(f'<g transform="translate({fmt(sq_x)},{fmt(y)})">' + "".join(b) + "</g>")
        if stroke_guides and ch in stroke_data.ALL:
            models += stroke_render.stroke_guide(ch, sq_x, y, U, base=base,
                                                 clip=(sq_x, y, sq_x + sq, y + sq))
        else:
            models.append(glyph(sq_x + 1.5 * U, y, ch, size_per_u * U, t.TALL_BASE_U, U,
                                css=css, rtl=rtl, mode="model", fpath=fpath))
        nm = letter_name(script, ch)
        tx = mx + 8 if not rtl else mx + model_w - 8
        # Inkscape: RTL + text-anchor="start" places the right edge at x (text runs left).
        if nm:
            models.append(t.text(tx, y + 16, nm, size=10 * t.PT, fill=t.C_TITLE, anchor="start", font=css, rtl=rtl))
        models.append(t.text(tx, y + sec_h - 18, "strokes", size=6.5 * t.PT, fill=t.C_LABEL,
                             anchor="start" if not rtl else "end"))
        models.append(t.line(tx if not rtl else tx - 40, y + sec_h - 6, (tx + 40) if not rtl else tx, y + sec_h - 6, stroke=t.C_RULE))
        # one 3-square-tall practice row: first half traced, the rest blank
        n_trace = min(cols, max(8, cols // 2))
        n_blank = cols - n_trace
        if rtl:
            # writing order starts at the right: traced block on the right
            bx_trace = gx + n_blank * U
            bx_blank = gx
        else:
            bx_trace = gx
            bx_blank = gx + n_trace * U
        w_, h_, b, _ = t.tall_cells(n_trace, kind="tracing", merged=False)
        cells.append(f'<g transform="translate({fmt(bx_trace)},{fmt(y)})">' + "".join(b) + "</g>")
        if n_blank > 0:
            w_, h_, b, _ = t.tall_cells(n_blank, kind="writing", merged=False)
            cells.append(f'<g transform="translate({fmt(bx_blank)},{fmt(y)})">' + "".join(b) + "</g>")
        for i in range(n_trace):
            x = col_x(i)
            guides.append(glyph(x + U / 2, y, ch, size_per_u * U, t.TALL_BASE_U, U,
                                css=css, rtl=rtl, mode="trace", fpath=fpath))
        y += sec_h + SECTION_GAP
    # word row: the whole letter string, traced cell by cell in 3-square-tall cells
    if page_no == pages:
        word = [c for c in all_letters if not c.isspace()]
        guides.append(t.text(gx if not rtl else gx + grid_w, y + 9, "Trace the letters, then write them again",
                             size=6.8 * t.PT, fill=t.C_LABEL, weight="700", anchor="start" if not rtl else "end"))
        top = y + 14
        w_, h_, b, _ = t.tall_cells(cols, kind="tracing", merged=False)
        cells.append(f'<g transform="translate({fmt(gx)},{fmt(top)})">' + "".join(b) + "</g>")
        for i, ch in enumerate(word[:cols]):
            x = col_x(i)
            guides.append(glyph(x + U / 2, top, ch, size_per_u * U, t.TALL_BASE_U, U,
                                css=css, rtl=rtl, mode="trace", fpath=fpath))
        y = top + 3 * U + SECTION_GAP
    # fill the rest of the page with free-practice 3-square-tall rows
    free = int((H - M - 18 - y - 14) // (3 * U))
    if free > 0:
        guides.append(t.text(gx if not rtl else gx + grid_w, y + 9, "Free practice", size=6.8 * t.PT,
                             fill=t.C_LABEL, weight="700", anchor="start" if not rtl else "end"))
        for i in range(free):
            w_, h_, b, _ = t.tall_cells(cols, kind="writing", merged=False)
            cells.append(f'<g transform="translate({fmt(gx)},{fmt(y + 14 + i * 3 * U)})">' + "".join(b) + "</g>")
    desc = (f"Tracing worksheet, {script}, letters {''.join(letters)}. Gray outline guides are text "
            f"in layer 'Tracing guides' (fill {t.C_TRACE_FILL}, stroke {t.C_TRACE_STROKE}).")
    return t.svg_doc(w=W, h=H, title=f"{title} ({page_no}/{pages})", desc=desc,
                     body_extra=stroke_render.marker_defs() if stroke_guides else "", layers=[
        ("layer-frame", "Frame & header", head),
        ("layer-cells", "Writing cells", cells),
        ("layer-models", "Model letters", models),
        ("layer-guides", "Tracing guides", guides),
    ])


def export(svg, pdf, png):
    ink = shutil.which("inkscape")
    if not ink:
        print("note: inkscape not found; SVG only", file=sys.stderr)
        return
    if pdf:
        subprocess.run([ink, str(svg), "--export-type=pdf", f"--export-filename={svg.with_suffix('.pdf')}",
                        "--export-text-to-path"], check=True, capture_output=True)
    if png:
        subprocess.run([ink, str(svg), "--export-type=png", f"--export-filename={svg.with_suffix('.png')}",
                        "--export-dpi=110", "--export-area-page"], check=True, capture_output=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--script", choices=sorted(SCRIPTS), required=True)
    p.add_argument("--letters", required=True, help="Letters to practice; spaces are ignored")
    p.add_argument("--title", default="Tracing Practice")
    p.add_argument("-o", "--output", type=Path, help="Output SVG path (pages get _p2, _p3 ...)")
    p.add_argument("--pdf", action="store_true", help="Also export PDF (text converted to paths)")
    p.add_argument("--png", action="store_true", help="Also export a PNG preview")
    p.add_argument("--stroke-guides", action="store_true",
                   help="Show the numbered stroke-order guide in each model square instead of the solid letter")
    a = p.parse_args(argv)
    letters = [c for c in a.letters if not c.isspace()]
    if not letters:
        p.error("no letters given")
    css, fpath, *_ = SCRIPTS[a.script]
    missing = check_coverage(fpath, letters)
    if missing:
        p.error(f"{fpath.name} has no glyph for: {' '.join(missing)}")
    out = a.output or Path(f"worksheet_{a.script}.svg")
    chunks = [letters[i:i + PER_PAGE] for i in range(0, len(letters), PER_PAGE)]
    if len(chunks[-1]) == PER_PAGE:
        chunks[-1:] = [chunks[-1][:-1], chunks[-1][-1:]]  # leave room for the word row
    pages = len(chunks)
    written = []
    for n, chunk in enumerate(chunks, 1):
        path = out if n == 1 else out.with_name(f"{out.stem}_p{n}{out.suffix}")
        path.write_text(build_page(a.script, chunk, n, pages, a.title, letters, a.stroke_guides), encoding="utf-8")
        export(path, a.pdf, a.png)
        written.append(path)
        print(f"Wrote {path}")
    if a.pdf and len(written) > 1 and shutil.which("pdfunite"):
        combo = out.with_name(f"{out.stem}_all.pdf")
        subprocess.run(["pdfunite", *[str(w.with_suffix(".pdf")) for w in written], str(combo)], check=True)
        print(f"Wrote {combo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
