#!/usr/bin/env python3
"""Impose a PDF as a saddle-stitch booklet (2-up, signature order).

    python3 make_booklet.py pages.pdf -o booklet.pdf
    python3 make_booklet.py pages.pdf -o booklet.pdf --sheet tabloid   # full size for Letter pages
    python3 make_booklet.py pages.pdf -o booklet.pdf --no-rotate       # keep pages upright (smaller)
    python3 make_booklet.py pages.pdf -o booklet.pdf --rtl             # opens right to left

Output sheets are landscape (Letter 11 x 8.5 in by default). Each sheet side
holds two pages; blank pages are added at the end to reach a multiple of 4.
Print double-sided, FLIP ON SHORT EDGE, at 100% / actual size, then stack
the sheets in order, fold in half and staple on the fold.

A plan (sheet by sheet page numbers) is written next to the output as
<output>_plan.txt and printed to the screen.

Landscape source pages are turned 90 degrees to fill each half sheet
(the booklet then opens top-to-bottom, like a calendar). With --no-rotate
they stay upright at about half size. --sheet tabloid prints Letter pages at
100% on 11 x 17 in paper.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from pypdf import PageObject, PdfReader, PdfWriter, Transformation

SHEETS = {"letter": (792.0, 612.0), "tabloid": (1224.0, 792.0), "a4": (841.89, 595.28)}


def order(n_pages: int) -> tuple[int, list[tuple[tuple[int, int], tuple[int, int]]]]:
    """Return padded page count and, per sheet, ((front L, front R), (back L, back R)), 0-based."""
    N = max(4, math.ceil(n_pages / 4) * 4)
    plan = []
    for s in range(N // 4):
        plan.append(((N - 1 - 2 * s, 2 * s), (2 * s + 1, N - 2 - 2 * s)))
    return N, plan


def place(sheet: PageObject, page: PageObject, x0: float, half_w: float, half_h: float, rotate: bool, margin: float):
    w = float(page.mediabox.width)
    h = float(page.mediabox.height)
    aw, ah = half_w - 2 * margin, half_h - 2 * margin
    s0 = min(aw / w, ah / h)
    s90 = min(aw / h, ah / w)
    if rotate and s90 > s0 * 1.01:
        s = s90
        dx = x0 + margin + (aw - h * s) / 2 + h * s
        dy = margin + (ah - w * s) / 2
        tr = Transformation().translate(-float(page.mediabox.left), -float(page.mediabox.bottom)).rotate(90).scale(s, s).translate(dx, dy)
    else:
        s = s0
        dx = x0 + margin + (aw - w * s) / 2
        dy = margin + (ah - h * s) / 2
        tr = Transformation().translate(-float(page.mediabox.left), -float(page.mediabox.bottom)).scale(s, s).translate(dx, dy)
    sheet.merge_transformed_page(page, tr)
    return s


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", type=Path)
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--sheet", choices=sorted(SHEETS), default="letter")
    p.add_argument("--no-rotate", action="store_true")
    p.add_argument("--rtl", action="store_true", help="Right-to-left booklet (Hebrew/Arabic): page 1 on the left of the cover side")
    p.add_argument("--margin", type=float, default=0.0, help="Extra margin inside each half, in inches")
    a = p.parse_args(argv)
    out = a.output or a.input.with_name(a.input.stem + "_booklet.pdf")
    reader = PdfReader(str(a.input))
    n = len(reader.pages)
    N, plan = order(n)
    W, H = SHEETS[a.sheet]
    half = W / 2
    writer = PdfWriter()
    lines = [f"Booklet plan for {a.input.name}: {n} pages + {N - n} blank = {N} pages on {N // 4} sheet(s), "
             f"{a.sheet} landscape.",
             "Print double-sided, flip on SHORT edge, 100% / actual size. Stack sheets in order, fold, staple.", ""]
    scale = None
    for i, (front, back) in enumerate(plan, 1):
        for side, (l, r) in (("front", front), ("back", back)):
            sheet = PageObject.create_blank_page(width=W, height=H)
            if a.rtl:
                l, r = r, l
            for idx, x0 in ((l, 0.0), (r, half)):
                if idx < n:
                    scale = place(sheet, reader.pages[idx], x0, half, H, not a.no_rotate, a.margin * 72)
            writer.add_page(sheet)
            lab = lambda k: str(k + 1) if k < n else f"{k + 1} (blank)"
            lines.append(f"Sheet {i} {side:5}: left = page {lab(l)}, right = page {lab(r)}")
    with open(out, "wb") as f:
        writer.write(f)
    if scale:
        lines += ["", f"Pages are printed at {scale * 100:.0f}% of their original size."]
    plan_path = out.with_name(out.stem + "_plan.txt")
    plan_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"Wrote {out}\nWrote {plan_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
