#!/usr/bin/env python3
"""Check that prefilled model/trace glyphs stay inside their cell rectangles.

    python3 check_overflow.py page.svg [more.svg]
    python3 check_overflow.py --dir toolkit/templates --dir toolkit/samples

Converts text to paths with Inkscape, then compares the bounding box of every
element marked class="ms-glyph" with the rectangles marked data-cell="1".
A glyph may be covered by the union of the cells it overlaps (word cells, rows).
"""

from __future__ import annotations

import argparse
import math
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {
    "svg": "http://www.w3.org/2000/svg",
    "inkscape": "http://www.inkscape.org/namespaces/inkscape",
    "xlink": "http://www.w3.org/1999/xlink",
}
for p, u in NS.items():
    ET.register_namespace(p if p != "svg" else "", u)

# allow this much overflow (px at 96 px/in) for stroke width + hinting
TOL = 3.0


def local(tag):
    return tag.split("}", 1)[-1] if tag.startswith("{") else tag


def parse_style(el):
    s = el.get("style") or ""
    d = {}
    for part in s.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip()] = v.strip()
    return d


# ---- transforms ----
def mat_mul(a, b):
    return (
        a[0] * b[0] + a[2] * b[1],
        a[1] * b[0] + a[3] * b[1],
        a[0] * b[2] + a[2] * b[3],
        a[1] * b[2] + a[3] * b[3],
        a[0] * b[4] + a[2] * b[5] + a[4],
        a[1] * b[4] + a[3] * b[5] + a[5],
    )


def mat_apply(m, x, y):
    return m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]


IDENT = (1, 0, 0, 1, 0, 0)

_TF_RE = re.compile(
    r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(\s*([^)]*)\)"
)


def parse_transform(s):
    if not s:
        return IDENT
    m = IDENT
    for name, args in _TF_RE.findall(s):
        nums = [float(x) for x in re.split(r"[,\s]+", args.strip()) if x]
        if name == "matrix" and len(nums) == 6:
            t = tuple(nums)
        elif name == "translate":
            t = (1, 0, 0, 1, nums[0], nums[1] if len(nums) > 1 else 0)
        elif name == "scale":
            sx = nums[0]
            sy = nums[1] if len(nums) > 1 else sx
            t = (sx, 0, 0, sy, 0, 0)
        elif name == "rotate":
            a = math.radians(nums[0])
            c, s_ = math.cos(a), math.sin(a)
            if len(nums) == 3:
                cx, cy = nums[1], nums[2]
                t = mat_mul((1, 0, 0, 1, cx, cy), mat_mul((c, s_, -s_, c, 0, 0), (1, 0, 0, 1, -cx, -cy)))
            else:
                t = (c, s_, -s_, c, 0, 0)
        else:
            continue
        m = mat_mul(m, t)
    return m


# ---- path bbox (cubic-accurate enough: sample beziers) ----
def _bez(pts, n=12):
    # pts: list of (x,y) control points, degree = len-1
    out = []
    for i in range(n + 1):
        t = i / n
        ps = list(pts)
        while len(ps) > 1:
            ps = [(ps[j][0] * (1 - t) + ps[j + 1][0] * t,
                    ps[j][1] * (1 - t) + ps[j + 1][1] * t) for j in range(len(ps) - 1)]
        out.append(ps[0])
    return out


_PATH_CMD = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|(-?\d*\.?\d+(?:[eE][-+]?\d+)?)")


def path_points(d):
    tokens = []
    for m in _PATH_CMD.finditer(d):
        if m.group(1):
            tokens.append(m.group(1))
        else:
            tokens.append(float(m.group(2)))
    pts = []
    i = 0
    cx = cy = sx = sy = 0.0
    lx = ly = 0.0  # last control for S/T
    cmd = None
    while i < len(tokens):
        t = tokens[i]
        if isinstance(t, str):
            cmd = t
            i += 1
            if cmd in "Zz":
                cx, cy = sx, sy
                pts.append((cx, cy))
            continue
        rel = cmd is not None and cmd.islower()
        c = cmd.lower() if cmd else "l"

        def pair(k):
            x, y = tokens[k], tokens[k + 1]
            if rel:
                return cx + x, cy + y
            return x, y

        if c == "m":
            cx, cy = pair(i)
            sx, sy = cx, cy
            pts.append((cx, cy))
            i += 2
            cmd = "L" if cmd == "M" else "l"
        elif c == "l":
            cx, cy = pair(i)
            pts.append((cx, cy))
            i += 2
        elif c == "h":
            x = tokens[i]
            cx = cx + x if rel else x
            pts.append((cx, cy))
            i += 1
        elif c == "v":
            y = tokens[i]
            cy = cy + y if rel else y
            pts.append((cx, cy))
            i += 1
        elif c == "c":
            x1, y1 = pair(i)
            x2, y2 = pair(i + 2)
            x, y = pair(i + 4)
            pts.extend(_bez([(cx, cy), (x1, y1), (x2, y2), (x, y)]))
            lx, ly = x2, y2
            cx, cy = x, y
            i += 6
        elif c == "s":
            x2, y2 = pair(i)
            x, y = pair(i + 2)
            x1, y1 = 2 * cx - lx, 2 * cy - ly
            pts.extend(_bez([(cx, cy), (x1, y1), (x2, y2), (x, y)]))
            lx, ly = x2, y2
            cx, cy = x, y
            i += 4
        elif c == "q":
            x1, y1 = pair(i)
            x, y = pair(i + 2)
            pts.extend(_bez([(cx, cy), (x1, y1), (x, y)], n=8))
            lx, ly = x1, y1
            cx, cy = x, y
            i += 4
        elif c == "t":
            x, y = pair(i)
            x1, y1 = 2 * cx - lx, 2 * cy - ly
            pts.extend(_bez([(cx, cy), (x1, y1), (x, y)], n=8))
            lx, ly = x1, y1
            cx, cy = x, y
            i += 2
        elif c == "a":
            # sample the endpoint only plus the end; good enough with a few midpoints skipped
            rx, ry, ang, laf, swp = tokens[i:i + 5]
            x, y = pair(i + 5)
            pts.append((x, y))
            cx, cy = x, y
            i += 7
        else:
            i += 1
            continue
        if c not in "csqt":
            lx, ly = cx, cy
    return pts


def bbox_union(boxes):
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def points_bbox(pts, m):
    if not pts:
        return None
    xs, ys = zip(*(mat_apply(m, x, y) for x, y in pts))
    return min(xs), min(ys), max(xs), max(ys)


def has_class(el, name):
    return name in (el.get("class") or "").split()


def is_cell(el):
    return el.get("data-cell") == "1" or "ms-cell" in (el.get("class") or "").split()


def walk(el, m=IDENT, in_glyph=False, cells=None, glyphs=None, current=None):
    """Collect cell rects and union-bboxes of ms-glyph subtrees."""
    cells = [] if cells is None else cells
    glyphs = [] if glyphs is None else glyphs
    m = mat_mul(m, parse_transform(el.get("transform")))
    tag = local(el.tag)
    glyph_here = in_glyph or has_class(el, "ms-glyph")
    # skip hidden layers
    style = parse_style(el)
    if style.get("display") == "none" or el.get("display") == "none":
        return cells, glyphs
    if tag == "use":
        return cells, glyphs  # symbols checked on their preview uses only if expanded
    boxes = []
    if tag == "rect":
        x, y = float(el.get("x") or 0), float(el.get("y") or 0)
        w, h = float(el.get("width") or 0), float(el.get("height") or 0)
        box = points_bbox([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], m)
        if is_cell(el) and not glyph_here:
            cells.append(box)
        if glyph_here:
            boxes.append(box)
    elif tag == "circle":
        if glyph_here:
            cx, cy, r = float(el.get("cx") or 0), float(el.get("cy") or 0), float(el.get("r") or 0)
            boxes.append(points_bbox([(cx - r, cy - r), (cx + r, cy + r)], m))
    elif tag == "path":
        if glyph_here:
            boxes.append(points_bbox(path_points(el.get("d") or ""), m))
    # recurse
    child_unions = []
    for child in list(el):
        _, g2 = walk(child, m, glyph_here, cells, glyphs, current)
        # walk appends to glyphs when a glyph subtree *root* finishes; we handle below
    if glyph_here:
        union = bbox_union(boxes)
        # also collect child path boxes: we need to gather from descendants
        # re-walk is messy; instead accumulate in a stack via current list
    return cells, glyphs


def collect(root):
    cells = []
    # glyph stack: list of box lists, one per open ms-glyph ancestor; we only
    # record the outermost ms-glyph subtree as one glyph.
    glyphs = []

    def rec(el, m, depth):
        m = mat_mul(m, parse_transform(el.get("transform")))
        style = parse_style(el)
        if style.get("display") == "none" or el.get("display") == "none":
            return
        tag = local(el.tag)
        start_glyph = has_class(el, "ms-glyph") and depth == 0
        ndepth = depth + (1 if has_class(el, "ms-glyph") or depth else 0)
        if start_glyph:
            glyphs.append([])
        target = glyphs[-1] if ndepth else None
        if tag == "rect":
            x, y = float(el.get("x") or 0), float(el.get("y") or 0)
            w, h = float(el.get("width") or 0), float(el.get("height") or 0)
            box = points_bbox([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], m)
            if is_cell(el) and ndepth == 0:
                cells.append(box)
            if target is not None and box:
                target.append(box)
        elif tag == "circle" and target is not None:
            cx, cy, r = float(el.get("cx") or 0), float(el.get("cy") or 0), float(el.get("r") or 0)
            box = points_bbox([(cx - r, cy - r), (cx + r, cy + r)], m)
            if box:
                target.append(box)
        elif tag == "path" and target is not None:
            box = points_bbox(path_points(el.get("d") or ""), m)
            if box:
                target.append(box)
        for child in list(el):
            rec(child, m, ndepth)
        if start_glyph and glyphs and glyphs[-1] is not target:
            pass

    rec(root, IDENT, 0)
    return cells, [bbox_union(bs) for bs in glyphs if bs]


def inflate(b, t):
    return (b[0] - t, b[1] - t, b[2] + t, b[3] + t)


def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def contained(inner, outer):
    return inner[0] >= outer[0] and inner[1] >= outer[1] and inner[2] <= outer[2] and inner[3] <= outer[3]


def overflow_amt(inner, outer):
    return (
        max(0, outer[0] - inner[0]),
        max(0, outer[1] - inner[1]),
        max(0, inner[2] - outer[2]),
        max(0, inner[3] - outer[3]),
    )


def check_tree(root, tol=TOL):
    cells, glyphs = collect(root)
    problems = []
    for i, g in enumerate(glyphs):
        if g is None:
            continue
        # ignore empty/degenerate
        if g[2] - g[0] < 0.2 and g[3] - g[1] < 0.2:
            continue
        grown = [inflate(c, tol) for c in cells]
        cover = [c for c, cg in zip(cells, grown) if overlaps(g, cg)]
        if not cover:
            # nearest cell, for the message
            def dist(c):
                dx = max(c[0] - g[2], g[0] - c[2], 0)
                dy = max(c[1] - g[3], g[1] - c[3], 0)
                return dx * dx + dy * dy
            if cells:
                near = min(cells, key=dist)
                amt = overflow_amt(g, inflate(near, 0))
                problems.append((g, near, amt, "no overlapping cell"))
            else:
                problems.append((g, None, None, "no cells in file"))
            continue
        union = bbox_union(cover)
        bag = inflate(union, tol)
        if not contained(g, bag):
            amt = overflow_amt(g, union)
            problems.append((g, union, amt, "spills out of cell"))
    return cells, glyphs, problems


def to_paths(svg: Path, dest: Path):
    ink = shutil.which("inkscape")
    if not ink:
        raise SystemExit("inkscape is required for check_overflow.py")
    subprocess.run(
        [ink, str(svg), "--export-type=svg", f"--export-filename={dest}", "--export-text-to-path"],
        check=True, capture_output=True,
    )


def check_file(svg: Path, tol=TOL, keep=None):
    with tempfile.TemporaryDirectory() as td:
        out = Path(keep) if keep else Path(td) / "paths.svg"
        to_paths(svg, out)
        root = ET.parse(out).getroot()
        cells, glyphs, problems = check_tree(root, tol=tol)
    return {
        "file": svg,
        "cells": len(cells),
        "glyphs": len(glyphs),
        "problems": problems,
    }


def fmt_box(b):
    if not b:
        return "-"
    return f"[{b[0]:.1f},{b[1]:.1f}–{b[2]:.1f},{b[3]:.1f}]"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("svg", nargs="*", type=Path)
    p.add_argument("--dir", action="append", type=Path, default=[])
    p.add_argument("--tol", type=float, default=TOL)
    a = p.parse_args(argv)
    files = list(a.svg)
    for d in a.dir:
        files += sorted(d.glob("*.svg"))
    # skip symbol libraries (glyphs live in <defs>/<symbol>, preview uses may not expand)
    files = [f for f in files if f.exists() and "symbols" not in f.parts or f.name.startswith("manuscript_0") or "sample" in f.as_posix() or "worksheet" in f.name or "vocab" in f.name]
    if not files:
        p.error("no SVG files")
    n_prob = 0
    n_skip = 0
    n_ok = 0
    for f in files:
        r = check_file(f, tol=a.tol)
        if r["glyphs"] == 0:
            n_skip += 1
            continue
        if r["problems"]:
            n_prob += 1
            print(f"FAIL {f.name}: {len(r['problems'])} overflow(s) of {r['glyphs']} glyphs, {r['cells']} cells")
            for g, cell, amt, why in r["problems"][:12]:
                if amt:
                    L, T, R, B = amt
                    print(f"    {why}: glyph {fmt_box(g)}  cell {fmt_box(cell)}  "
                          f"over L{L:.1f} T{T:.1f} R{R:.1f} B{B:.1f} px")
                else:
                    print(f"    {why}: glyph {fmt_box(g)}")
            if len(r["problems"]) > 12:
                print(f"    ... {len(r['problems']) - 12} more")
        else:
            n_ok += 1
            print(f"ok   {f.name}: {r['glyphs']} glyphs in {r['cells']} cells")
    print(f"summary: {n_ok} clean, {n_prob} with overflow, {n_skip} with no prefilled glyphs")
    return 1 if n_prob else 0


if __name__ == "__main__":
    raise SystemExit(main())
