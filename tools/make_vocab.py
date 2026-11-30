#!/usr/bin/env python3
"""Vocabulary sheets from a word list (CSV).

    python3 make_vocab.py words.csv --title "Unit 3 · Food" --pdf --png
    python3 make_vocab.py vocab_hebrew.csv -o out/vocab_hebrew.svg --pdf

CSV columns (header row required): word, transliteration, meaning, script
(script is optional: hebrew, arabic, greek, cyrillic, latin; detected from
the letters when it is missing). Each word gets: number, transliteration and
meaning; a model word cell (solid); a tracing word cell (gray outline); then
practice squares to the end of the row. Six words per page; more words
make more pages. Hebrew and Arabic rows are mirrored (right to left).
"""

from __future__ import annotations

import argparse
import csv
import math
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import make_worksheet as mw
import toolkit_lib as t
from toolkit_lib import U, fmt, esc, MARGIN as M, PAGE_W as W, PAGE_H as H

PER_PAGE = 6
INFO_W = 7 * U


def detect_script(word):
    for ch in word:
        o = ord(ch)
        if 0x0590 <= o <= 0x05FF:
            return "hebrew"
        if 0x0600 <= o <= 0x06FF:
            return "arabic"
        if 0x0370 <= o <= 0x03FF or 0x1F00 <= o <= 0x1FFF:
            return "greek"
        if 0x0400 <= o <= 0x052F:
            return "cyrillic"
    return "latin"


def read_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
            if not r.get("word"):
                continue
            r["script"] = (r.get("script") or detect_script(r["word"])).lower()
            if r["script"] not in mw.SCRIPTS:
                raise SystemExit(f"error: unknown script {r['script']!r} for {r['word']}")
            rows.append(r)
    return rows


def word_metrics(word, script):
    css, fpath, rtl, ref, ref_h, base_u = mw.SCRIPTS[script]
    size = ref_h / mw.glyph_height_em(fpath, ref) * U
    f = mw.font(fpath)
    cmap, hmtx, upem = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    w_em = sum(hmtx[cmap[ord(c)]][0] / upem for c in word if ord(c) in cmap
               and not unicodedata.category(c).startswith("M"))
    k = max(2, min(10, math.ceil(w_em * size * 1.1 / U + 0.4)))
    if w_em * size > 0.9 * k * U:
        size = 0.9 * k * U / w_em
    return size, k


def word_text(word, cx, cell_top, size, script, mode):
    css, fpath, rtl, ref, ref_h, _default_base = mw.SCRIPTS[script]
    y = cell_top + t.TALL_BASE_U * U
    if mode == "trace":
        style = f"fill:{t.C_TRACE_FILL};stroke:{t.C_TRACE_STROKE};stroke-width:{fmt(0.45 * t.PT)};stroke-linejoin:round"
    else:
        style = f"fill:{t.C_LETTER}"
    d = ' direction="rtl" unicode-bidi="isolate"' if rtl else ""
    return (f'<text class="ms-glyph" x="{fmt(cx)}" y="{fmt(y)}" text-anchor="middle" font-family="{css}" font-size="{fmt(size)}"{d} '
            f'style="{style}">{esc(word)}</text>')


def build_page(entries, start_no, page_no, pages, title):
    fields = [("Name", 2.4), ("Date", 1.3), ("Topic", 2.0), ("Page", 0.6)]
    head = t.page_title(M, M + 12, title) + t.header_bar(M, M + 24, W - 2 * M, fields)
    head.append(t.text(W - M - 8, M + 24 + 1.5 * U - 12, f"{page_no} / {pages}", size=9 * t.PT, fill=t.C_SUB, anchor="end"))
    head.append(t.text(W - M, M + 12, "model · trace · practice", size=7.5 * t.PT, fill=t.C_LABEL, anchor="end"))
    head += t.footer_mark(label="Manuscript Practice vocabulary")
    cells, words, labels = [], [], []
    y = M + 24 + 1.5 * U + 14
    ncols = int((W - 2 * M - INFO_W - 0.5 * U) // U)
    grid_w = ncols * U
    for i, e in enumerate(entries):
        script = e["script"]
        rtl = mw.SCRIPTS[script][2]
        size, k = word_metrics(e["word"], script)
        k = min(k, (ncols - 2) // 3)
        if rtl:
            info_x0 = W - M - INFO_W
            gx0 = info_x0 - 0.5 * U - grid_w
        else:
            info_x0 = M
            gx0 = M + INFO_W + 0.5 * U
        # 3-square-tall cells; baseline at the bottom of the middle square
        def span(start, n):
            if rtl:
                return gx0 + grid_w - (start + n) * U
            return gx0 + start * U
        mx = span(0, k)
        w_, h_, b, base = t.tall_cells(k, kind="writing", merged=True)
        cells.append(f'<g transform="translate({fmt(mx)},{fmt(y)})">' + "".join(b) + "</g>")
        words.append(word_text(e["word"], mx + k * U / 2, y, size, script, "model"))
        tx = span(k + 1, k)
        w_, h_, b, _ = t.tall_cells(k, kind="tracing", merged=True)
        cells.append(f'<g transform="translate({fmt(tx)},{fmt(y)})">' + "".join(b) + "</g>")
        words.append(word_text(e["word"], tx + k * U / 2, y, size, script, "trace"))
        rest = ncols - (2 * k + 2)
        if rest > 0:
            px = span(2 * k + 2, rest)
            w_, h_, b, _ = t.tall_cells(rest, kind="writing", merged=False)
            cells.append(f'<g transform="translate({fmt(px)},{fmt(y)})">' + "".join(b) + "</g>")
        # info, vertically centred on the 3-square row
        num = start_no + i
        mid = y + 1.5 * U
        mxr = info_x0 if not rtl else info_x0 + INFO_W - 0.64 * U
        labels.append(f'<g transform="translate({fmt(mxr)},{fmt(mid - 0.32 * U)})">' + "".join(t.marker(num, r=0.32 * U)) + "</g>")
        tx_info = info_x0 + 0.9 * U if not rtl else info_x0 + INFO_W - 0.9 * U
        anchor = "start" if not rtl else "end"
        if e.get("transliteration"):
            labels.append(t.text(tx_info, mid - 2, e["transliteration"], size=9 * t.PT, fill=t.C_TITLE, weight="700", anchor=anchor))
        if e.get("meaning"):
            labels.append(t.text(tx_info, mid + 14, e["meaning"], size=8 * t.PT, fill=t.C_SUB, anchor=anchor))
        y += 3 * U + 0.25 * U
    return t.svg_doc(w=W, h=H, title=f"{title} ({page_no}/{pages})",
                     desc="Vocabulary sheet generated by make_vocab.py: model word cell, tracing word cell, practice squares.",
                     layers=[("layer-frame", "Frame & header", head), ("layer-cells", "Writing cells", cells),
                             ("layer-words", "Words & tracing guides", words), ("layer-labels", "Labels", labels)])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", type=Path)
    p.add_argument("--title", default="Vocabulary")
    p.add_argument("-o", "--output", type=Path, help="Output SVG (pages 2+ get _p2, _p3 ...)")
    p.add_argument("--pdf", action="store_true", help="Export PDF per page plus one combined PDF")
    p.add_argument("--png", action="store_true", help="Export PNG previews")
    a = p.parse_args(argv)
    rows = read_csv(a.csv)
    if not rows:
        p.error("no words found")
    for r in rows:
        fpath = mw.SCRIPTS[r["script"]][1]
        missing = mw.check_coverage(fpath, [c for c in r["word"] if not __import__("unicodedata").category(c).startswith("M")])
        if missing:
            p.error(f"{fpath.name} has no glyph for {' '.join(missing)} in {r['word']}")
    out = a.output or a.csv.with_suffix(".svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    chunks = [rows[i:i + PER_PAGE] for i in range(0, len(rows), PER_PAGE)]
    written = []
    for n, ch in enumerate(chunks, 1):
        path = out if n == 1 else out.with_name(f"{out.stem}_p{n}{out.suffix}")
        path.write_text(build_page(ch, (n - 1) * PER_PAGE + 1, n, len(chunks), a.title), encoding="utf-8")
        mw.export(path, a.pdf, a.png)
        written.append(path)
        print(f"Wrote {path}")
    if a.pdf:
        combo = out.with_name(f"{out.stem}_all.pdf")
        pdfs = [str(w.with_suffix(".pdf")) for w in written]
        if len(pdfs) == 1:
            shutil.copy(pdfs[0], combo)
        else:
            subprocess.run(["pdfunite", *pdfs, str(combo)], check=True)
        print(f"Wrote {combo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
