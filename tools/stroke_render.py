"""Draw stroke-order guides (numbered strokes, start dots, direction arrows)."""

from __future__ import annotations

import math
import re

import stroke_data as sd
import toolkit_lib as t
from toolkit_lib import fmt

COLORS = ["#1F4E79", "#B5462E", "#2E7D5B", "#7A4E9C", "#8A6D1E", "#2B7A8C"]


def marker_defs() -> str:
    """<defs> block with one arrowhead marker per stroke colour."""
    ms = []
    for i, c in enumerate(COLORS):
        ms.append(
            f'<marker id="sg-arrow-{i}" orient="auto" markerUnits="strokeWidth" markerWidth="3.6" '
            f'markerHeight="3.6" viewBox="0 0 10 10" refX="6" refY="5" style="overflow:visible">'
            f'<path d="M 0 0 L 10 5 L 0 10 Z" style="fill:{c};stroke:none" /></marker>'
        )
    return "  <defs>\n    " + "\n    ".join(ms) + "\n  </defs>\n"


_TOK = re.compile(r"[MLCQ]|-?\d+(?:\.\d+)?")


def _parse(path):
    toks = _TOK.findall(path)
    pts, cmds, cur = [], [], None
    buf = []
    for tok in toks:
        if tok.isalpha():
            cur = tok
            continue
        buf.append(float(tok))
        if len(buf) == 2:
            pts.append((cur, buf[0], buf[1]))
            buf = []
    return pts


def _transform(path, X, Y):
    out = []
    last = None
    for cmd, x, y in _parse(path):
        if cmd != last:
            out.append(cmd)
            last = cmd
        out.append(f"{fmt(X(x))} {fmt(Y(y))}")
    return " ".join(out)


def stroke_guide(ch, x, y_top, body, *, numbers=True, sw=None, base=None, clip=None):
    """Guide for letter ch.

    Coordinates 0–100 map onto an em of size `body` px. By default the
    baseline is at y_top+body (so y=0 is the top of that em square). Pass
    `base` (px from y_top) to sit the baseline elsewhere — for a 3-square
    cell, base=2*u and body=u puts y=0 at the top of the middle square and
    leaves the top and bottom squares for ascenders, descenders and badges.
    `clip` is an optional (x0,y0,x1,y1) used to keep number badges inside.
    """
    strokes = sd.ALL.get(ch)
    if not strokes:
        return []
    sw = sw or max(1.1, body * 0.032)
    if base is None:
        base = body
    X = lambda v: x + v / 100 * body
    Y = lambda v: y_top + base + (v - 100) / 100 * body
    bits, labels = [], []
    r_num = max(4.2, body * 0.075)
    # group consecutive dots into one numbered step (dots are added together)
    steps = []
    for s in strokes:
        if isinstance(s, tuple) and steps and isinstance(steps[-1], list):
            steps[-1].append(s)
        elif isinstance(s, tuple):
            steps.append([s])
        else:
            steps.append(s)
    for i, s in enumerate(steps):
        c = COLORS[i % len(COLORS)]
        if isinstance(s, list):
            for _, px, py in s:
                bits.append(t.circle(X(px), Y(py), sw * 1.9, fill=c))
            mx = sum(X(p[1]) for p in s) / len(s)
            top = min(Y(p[2]) for p in s)
            ox, oy = mx + (r_num + sw * 2 if len(s) == 1 else 0), top - r_num - sw * 2.5
        else:
            d = _transform(s, X, Y)
            bits.append(
                f'<path d="{d}" style="fill:none;stroke:{c};stroke-width:{fmt(sw)};stroke-linecap:round;'
                f'stroke-linejoin:round;marker-end:url(#sg-arrow-{i % len(COLORS)})" />'
            )
            pts = _parse(s)
            x0, y0 = pts[0][1], pts[0][2]
            dx = dy = 0.0
            for _, px, py in pts[1:]:
                dx, dy = px - x0, py - y0
                if abs(dx) + abs(dy) > 1:
                    break
            n = math.hypot(dx, dy) or 1.0
            ux, uy = dx / n, dy / n
            sx, sy = X(x0), Y(y0)
            bits.append(t.circle(sx, sy, sw * 1.5, fill=c))
            off = r_num + sw * 1.8
            ox, oy = sx - ux * off, sy - uy * off
        if numbers:
            if clip:
                x0, y0, x1, y1 = clip
                ox = min(max(ox, x0 + r_num + 0.5), x1 - r_num - 0.5)
                oy = min(max(oy, y0 + r_num + 0.5), y1 - r_num - 0.5)
            labels.append(t.circle(ox, oy, r_num, fill="#FFFFFF", stroke=c, sw=0.5 * t.PT))
            labels.append(t.text(ox, oy + r_num * 0.42, str(i + 1), size=r_num * 1.2, fill=c, anchor="middle", weight="700"))
    return ['<g class="ms-glyph">\n' + "\n".join(bits + labels) + "</g>"]
