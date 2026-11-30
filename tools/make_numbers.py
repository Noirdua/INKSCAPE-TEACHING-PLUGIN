#!/usr/bin/env python3
"""Numeral practice sheets for any numbers, in any numeral system.

    python3 make_numbers.py 1987 5786 2026 --pdf --png
    python3 make_numbers.py 1-12 100 --systems hebrew,greek,roman --title "Unit 4" -o out/unit4.svg --pdf
    python3 make_numbers.py 2026 --convert                 # just print the conversions
    python3 make_numbers.py 1987 5786 --mode blank --key   # blank write rows plus an answer key

Systems: western, arabic (Eastern Arabic-Indic), persian (Persian / Urdu), hebrew, greek, roman,
slavonic (Church Slavonic) and abjad (Arabic letters, 1-1999). Default: every system except abjad.
Numbers can be written 1987, 5, or as ranges 1-12. Each number gets a row: the number and
a model cell, a tracing cell and writing squares to the end of the row, 3 squares tall,
mirrored right to left for Hebrew and Arabic. Six numbers per page; one file per system
(_hebrew_p1.svg ...). Conventions: Hebrew 15 = ט״ו and 16 = ט״ז; Greek keraia ʹ and lower sign ͵;
Roman vinculum above thousands; Slavonic titlo and the ҂ thousands sign.

--mode model  model + tracing + blank cells (default)
--mode trace  tracing + blank cells (no model)
--mode blank  blank cells only (the answer is in the key)
--key         add an answer-key page with every number in every chosen system
--free N      N extra "your number" rows on the last page of each system (default 1)
"""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
from pathlib import Path

import make_toolkit_numerals as mn
import make_worksheet as mw
import numerals as nm
import toolkit_lib as t
from toolkit_lib import U

PER_PAGE = 6
SHORT = {"western": "Western", "arabic": "Arabic-Indic", "persian": "Persian / Urdu", "hebrew": "Hebrew",
         "greek": "Greek", "roman": "Roman", "slavonic": "Slavonic", "abjad": "Abjad"}
DEFAULT_SYSTEMS = [s for s in nm.SYSTEMS if s != "abjad"]
FOOT = {
    "western": "Digits are written left to right; the place gives the value.",
    "arabic": "Eastern Arabic-Indic digits: words run right to left but numbers still read left to right.",
    "persian": "Persian / Urdu digits: 4, 5 and 6 differ from Arabic-Indic.",
    "hebrew": "Hebrew: additive, largest first from the right; geresh after one letter, gershayim before the last; 15 = ⟦he|ט״ו⟧, 16 = ⟦he|ט״ז⟧.",
    "greek": "Greek: keraia ⟦gr|ʹ⟧ closes the numeral; thousands take the lower sign ⟦gr|͵⟧; ⟦gr|ϛ⟧ = 6, ⟦gr|ϟ⟧ = 90, ⟦gr|ϡ⟧ = 900.",
    "roman": "Roman: subtractive pairs IV IX XL XC CD CM; a bar (vinculum) multiplies by 1000.",
    "slavonic": "Church Slavonic: titlo over the numeral, ⟦cy|҂⟧ before thousands, teens read units first.",
    "abjad": "Abjad: Arabic letters in abjad order, largest first, written right to left (up to 1999).",
}


def parse_numbers(tokens):
    out = []
    for tok in tokens:
        for part in tok.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part[1:]:
                a, b = part.split("-", 1)
                a, b = int(a), int(b)
                if b < a or b - a > 500:
                    raise SystemExit(f"bad range {part}")
                out += list(range(a, b + 1))
            else:
                out.append(int(part))
    return out


def sheet_svg(sysname, numbers, page_no, pages, title, mode, free):
    rtl = mn.STYLE[sysname]["rtl"]
    mn.PRACTICE_TITLES.setdefault(sysname, nm.NAMES[sysname])
    head = mn.page_head(f"{title} · {nm.NAMES[sysname]}", "Compose each number in this system",
                        [("Name", 2.4), ("Date", 1.3), ("Script", 1.2), ("Page", 0.6)], page_no, pages)
    acc = mn.Acc()
    y = mn.Y0
    mn.section_title(acc, mn.X1 if rtl else mn.X0, y + 8, "Model  ·  trace  ·  write",
                     anchor="end" if rtl else "start")
    y += 16
    for v in numbers:
        s = mn.ref_text(sysname, v)
        sub = "" if s is not None else "out of range"
        mn.compose_row(acc, sysname, str(v), s, y, rtl, sub=sub or None, show_model=(mode == "model"),
                       show_trace=(mode in ("model", "trace")))
        y += mn.ROW_PITCH
    if page_no == pages:
        for _ in range(free):
            if y + 3 * U > mn.YB - 14:
                break
            mn.free_row(acc, y, rtl)
            y += mn.ROW_PITCH
    acc.labels += mn.rich_text(mn.X0, mn.YB - 3, FOOT[sysname], size=7 * t.PT, fill=t.C_SUB)
    return mn.doc(f"Manuscript – Numbers ({nm.NAMES[sysname]}) {page_no}/{pages}", f"{title} · {nm.NAMES[sysname]}",
                  f"Numeral practice sheet: {nm.NAMES[sysname]}.", [("layer-frame", "Frame & header", head)] + acc.layers(),
                  "Numeral practice sheet")


def key_svg(numbers, systems, page_no, pages, title):
    acc = mn.Acc()
    head = mn.page_head(f"{title} · answer key", "Every number in every chosen system",
                        [("Name", 2.4), ("Date", 1.3), ("Lesson #", 0.9), ("Page", 0.6)], page_no, pages)
    n = len(systems)
    val_w = 3.0 * U
    col_w = (mn.CW - val_w) / n
    rows = len(numbers)
    hdr_h = 1.3 * U
    row_h = min(2.2 * U, (mn.YB - 16 - mn.Y0 - hdr_h) / max(rows, 1))
    y = mn.Y0
    acc.cells.append(t.rect(mn.X0, y, mn.CW, hdr_h, fill=t.C_HEAD_GROUP, stroke=t.C_OUTER, sw=t.SW_BOX))
    acc.labels.append(t.text(mn.X0 + val_w / 2, y + hdr_h * 0.62, "NUMBER", size=7 * t.PT, fill=t.C_TITLE, weight="700",
                             anchor="middle", spacing=0.8))
    for j, sname in enumerate(systems):
        acc.labels.append(t.text(mn.X0 + val_w + (j + 0.5) * col_w, y + hdr_h * 0.62, SHORT[sname].upper(),
                                 size=6.8 * t.PT, fill=t.C_TITLE, weight="700", anchor="middle", spacing=0.4))
        acc.labels.append(t.line(mn.X0 + val_w + j * col_w, y, mn.X0 + val_w + j * col_w, y + hdr_h, stroke=t.C_BORDER,
                                 sw=0.4 * t.PT))
    y += hdr_h
    for i, v in enumerate(numbers):
        ry = y + i * row_h
        acc.tints.append(t.rect(mn.X0, ry, val_w, row_h, fill=t.C_TINT, stroke=None))
        acc.labels.append(t.text(mn.X0 + val_w / 2, ry + row_h / 2 + 4, str(v), size=11 * t.PT, fill=t.C_TITLE, weight="700",
                                 anchor="middle"))
        for j, sname in enumerate(systems):
            cx0 = mn.X0 + val_w + j * col_w
            s = mn.ref_text(sname, v)
            acc.cells.append(t.rect(cx0, ry, col_w, row_h, fill="#FFFFFF" if (i + j) % 2 == 0 else "#F8FAFC",
                                    stroke=t.C_FAINT, sw=0.5 * t.PT, extra=t.CELL_ATTR))
            if s is None:
                acc.labels.append(t.text(cx0 + col_w / 2, ry + row_h / 2 + 3, "—", size=9 * t.PT, fill=t.C_HELPER,
                                         anchor="middle"))
                continue
            acc.glyphs.append(mn.num_text(s, cx0 + col_w / 2, ry, sname, box_w=col_w, base_u=(row_h / U) * 0.68,
                                          scale=0.62 * (0.82 if sname == "abjad" else 1.0), max_frac=0.9))
    acc.cells.append(t.rect(mn.X0, mn.Y0, mn.CW, hdr_h + rows * row_h, fill="none", stroke=t.C_OUTER, sw=t.SW_BOX))
    return mn.doc("Manuscript – Numbers answer key", f"{title} · answer key", "Answer key for the numeral practice sheets.",
                  [("layer-frame", "Frame & header", head)] + acc.layers(), "Numeral answer key")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("numbers", nargs="+", help="numbers or ranges, e.g. 1987 5786 1-12")
    p.add_argument("--systems", default="default", help="comma list, 'all' or 'default'")
    p.add_argument("--title", default="Numerals")
    p.add_argument("--mode", choices=("model", "trace", "blank"), default="model")
    p.add_argument("--free", type=int, default=1)
    p.add_argument("--key", action="store_true", help="add an answer-key page")
    p.add_argument("--convert", action="store_true", help="print the conversions and exit")
    p.add_argument("-o", "--output", type=Path, help="Output SVG stem (files get _<system>_pN)")
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--png", action="store_true")
    a = p.parse_args(argv)
    numbers = parse_numbers(a.numbers)
    if a.systems == "default":
        systems = DEFAULT_SYSTEMS
    elif a.systems == "all":
        systems = list(nm.SYSTEMS)
    else:
        systems = [s.strip() for s in a.systems.split(",") if s.strip()]
        for s in systems:
            if s not in nm.SYSTEMS:
                p.error(f"unknown system {s}; choose from {', '.join(nm.SYSTEMS)}")
    if a.convert:
        for v in numbers:
            print(v, "  ".join(f"{s}={nm.convert(s, v) if nm.in_range(s, v) else '—'}" for s in systems))
        return 0
    out = a.output or Path("numbers_out") / "numbers.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    written = []
    for sname in systems:
        mod_ok = [v for v in numbers if nm.in_range(sname, v)]
        if not mod_ok:
            print(f"skip {sname}: none of the numbers are in range {nm.LIMITS[sname]}", file=sys.stderr)
            continue
        chunks = [mod_ok[i:i + PER_PAGE] for i in range(0, len(mod_ok), PER_PAGE)]
        for n, ch in enumerate(chunks, 1):
            path = out.with_name(f"{out.stem}_{sname}_p{n}{out.suffix}")
            path.write_text(sheet_svg(sname, ch, n, len(chunks), a.title, a.mode, a.free), encoding="utf-8")
            mw.export(path, a.pdf, a.png)
            written.append(path)
            print(f"Wrote {path}")
    if a.key:
        per = 14
        pages = [numbers[i:i + per] for i in range(0, len(numbers), per)]
        for n, ch in enumerate(pages, 1):
            path = out.with_name(f"{out.stem}_key_p{n}{out.suffix}")
            path.write_text(key_svg(ch, systems, n, len(pages), a.title), encoding="utf-8")
            mw.export(path, a.pdf, a.png)
            written.append(path)
            print(f"Wrote {path}")
    if a.pdf and written:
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
