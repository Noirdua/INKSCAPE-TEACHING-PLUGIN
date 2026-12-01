#!/usr/bin/env python3
"""Build inkscape_tutorial.pdf: a practical Inkscape guide for the Manuscript Practice toolkit.

HTML with inline-SVG diagrams (no screenshots) printed to PDF with headless Chrome.
    python3 make_tutorial.py [out.pdf]
"""
from __future__ import annotations

import math
import shutil
import subprocess
import sys
import tempfile
from html import escape as esc
from math import cos, pi, sin, sqrt
from pathlib import Path

import make_toolkit_geometry as geo
import make_toolkit_esoteric as eso
import base64
import toolkit_lib as t

HERE = Path(__file__).resolve().parent
INK, SUB, LINE, HELP, GOLD, TINT = t.C_TITLE, t.C_SUB, t.C_OUTER, t.C_HELPER, t.C_GOLD, t.C_TINT
ACC = "#2F6F9F"          # accent for callouts
FONT = "Noto Sans, sans-serif"
PHI = (1 + sqrt(5)) / 2


# ---------------------------------------------------------------------------
# tiny SVG toolkit for diagrams
# ---------------------------------------------------------------------------
def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def svg(w, h, body, cls="fig"):
    return (f'<svg class="{cls}" viewBox="0 0 {f(w)} {f(h)}" width="{f(w)}" height="{f(h)}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="{FONT}">{body}</svg>')


def rect(x, y, w, h, fill="#fff", stroke=LINE, sw=1, r=0, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{f(sw)}"{d} {extra}/>')


def line(x1, y1, x2, y2, stroke=LINE, sw=1, dash=None, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" stroke-width="{f(sw)}" stroke-linecap="{cap}"{d}/>'


def poly(pts, fill="none", stroke=LINE, sw=1, close=True, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    tag = "polygon" if close else "polyline"
    return f'<{tag} points="{" ".join(f(x) + "," + f(y) for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{f(sw)}" stroke-linejoin="round"{d}/>'


def circ(x, y, r, fill="none", stroke=LINE, sw=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{f(sw)}"{d}/>'


def txt(x, y, s, size=11, fill=INK, anchor="start", weight="400", extra=""):
    return (f'<text x="{f(x)}" y="{f(y)}" font-size="{f(size)}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" {extra}>{esc(s)}</text>')


def arrow(x1, y1, x2, y2, stroke=ACC, sw=1.6, head=7):
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * cos(a - 0.4), y2 - head * sin(a - 0.4))
    p2 = (x2 - head * cos(a + 0.4), y2 - head * sin(a + 0.4))
    return (line(x1, y1, x2 - head * 0.6 * cos(a), y2 - head * 0.6 * sin(a), stroke, sw) +
            poly([(x2, y2), p1, p2], fill=stroke, stroke=stroke, sw=0.5))


def badge(x, y, n, r=9):
    return circ(x, y, r, ACC, "#fff", 1.2) + txt(x, y + 3.8, str(n), 10.5, "#fff", "middle", "700")


def caption(s):
    return f'<p class="cap">{s}</p>'


def figure(body, cap=None):
    return f'<div class="figure">{body}{caption(cap) if cap else ""}</div>'


def clock_pt(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * sin(a), c[1] - r * cos(a))


# ---------------------------------------------------------------------------
# figures
# ---------------------------------------------------------------------------
def fig_window():
    W, H = 640, 380
    b = [rect(0, 0, W, H, "#F4F6F9", "#9AA8B8", 1.2, 6)]
    b.append(rect(0, 0, W, 22, "#E3E8EE", "#9AA8B8"))
    for i, m in enumerate(("File", "Edit", "View", "Layer", "Object", "Path", "Text", "Filters", "Extensions", "Help")):
        b.append(txt(10 + i * 52, 15, m, 10, INK))
    b.append(rect(0, 22, W, 24, "#EDF0F4", "#C5CEDA"))
    b.append(txt(10, 38, "Commands bar:  new · open · save · print · undo · zoom …", 9.5, SUB))
    b.append(rect(0, 46, W, 26, "#fff", "#C5CEDA"))
    b.append(txt(10, 63, "Tool controls bar: changes with the active tool (X Y W H, Corners, Spoke ratio, Start/End …)", 9.5, SUB))
    b.append(rect(0, 72, 34, 286, "#E3E8EE", "#9AA8B8"))
    for i in range(9):
        b.append(rect(7, 82 + i * 30, 20, 20, "#fff", "#9AA8B8", 1, 3))
    b.append(txt(17, 342, "Toolbox", 8, SUB, "middle"))
    b.append(rect(34, 72, 410, 286, "#fff", "#9AA8B8"))
    b.append(rect(34, 72, 410, 14, "#EDF0F4", "#C5CEDA"))
    b.append(rect(34, 86, 14, 272, "#EDF0F4", "#C5CEDA"))
    b.append(txt(240, 82, "ruler", 8, SUB, "middle"))
    b.append(rect(110, 110, 250, 200, "#fff", "#5B6C82", 1.2, 0, extra='style="filter:drop-shadow(2px 2px 2px rgba(0,0,0,.25))"'))
    for gx in range(110, 361, 25):
        b.append(line(gx, 110, gx, 310, "#E1E7EE", 0.6))
    for gy in range(110, 311, 25):
        b.append(line(110, gy, 360, gy, "#E1E7EE", 0.6))
    b.append(txt(235, 296, "the page (canvas)", 12, SUB, "middle"))
    b.append(poly([(190, 270), (235, 150), (280, 270)], "none", LINE, 1.4))
    b.append(rect(444, 72, 196, 286, "#F4F6F9", "#9AA8B8"))
    for i, nm in enumerate(("Symbols", "Layers and Objects", "Fill and Stroke")):
        b.append(rect(448 + i * 62, 76, 60, 15, "#fff" if i == 0 else "#E3E8EE", "#9AA8B8", 1, 3))
    b.append(txt(478, 87, "Symbols", 7.2, INK, "middle")); b.append(txt(540, 87, "Layers…", 7.2, SUB, "middle")); b.append(txt(602, 87, "Fill…", 7.2, SUB, "middle"))
    b.append(txt(542, 120, "Docked dialogs (dock)", 9.5, SUB, "middle"))
    b.append(rect(456, 130, 172, 150, "#fff", "#C5CEDA"))
    b.append(rect(456, 290, 172, 56, "#fff", "#C5CEDA"))
    b.append(rect(600, 24, 38, 20, "#fff", "#9AA8B8", 1, 3))
    b.append(txt(619, 38, "Snap", 8, INK, "middle"))
    b.append(rect(0, 358, W, 22, "#E3E8EE", "#9AA8B8"))
    b.append(txt(10, 373, "Status bar:  X: Y: · zoom % · hints about the selected object · layer", 9.5, SUB))
    for n, (x, y) in enumerate(((548, 11), (300, 59), (17, 120), (200, 280), (545, 100), (619, 15), (330, 373)), 1):
        b.append(badge(x, y, n))
    legend = ["Menus", "Tool controls", "Toolbox", "Canvas + page", "Dock (dialogs)", "Snap controls", "Status bar"]
    return figure(svg(W, H, "".join(b)),
                  "Schematic of the Inkscape window (not a screenshot; details differ slightly between 1.2, 1.3 and 1.4). " +
                  " · ".join(f"<b>{i}</b> {n}" for i, n in enumerate(legend, 1)))


def fig_symbols_panel():
    W, H = 640, 300
    b = []
    b.append(rect(0, 0, 250, 290, "#F4F6F9", "#9AA8B8", 1.2, 6))
    b.append(txt(12, 20, "Symbols  (Object › Symbols,  Ctrl+Shift+Y)", 10, INK, weight="700"))
    b.append(rect(12, 30, 226, 22, "#fff", "#9AA8B8", 1, 3)); b.append(txt(20, 45, "Manuscript – Glyphs  ▾", 10, INK))
    b.append(rect(12, 58, 226, 22, "#fff", "#9AA8B8", 1, 3)); b.append(txt(20, 73, "🔍 search…", 10, SUB))
    cells = [(12 + (i % 3) * 76, 88 + (i // 3) * 62) for i in range(6)]
    its = eso.symbol_items()
    pick = {i[0]: i for i in its}
    ids = ["eso-sun", "eso-moon", "eso-aries", "eso-leo", "eso-fire", "eso-water"]
    for (x, y), sid in zip(cells, ids):
        _id, title, desc, w, h, bits = pick[sid]
        sc = min(62 / w, 50 / h)
        b.append(rect(x, y, 70, 56, "#fff", "#C5CEDA", 1, 3))
        b.append(f'<g transform="translate({f(x + 35 - w * sc / 2)},{f(y + 28 - h * sc / 2)}) scale({f(sc)})">{"".join(bits)}</g>')
    b.append(rect(12, 258, 24, 22, "#fff", "#9AA8B8", 1, 3)); b.append(txt(24, 274, "+", 14, INK, "middle", "700"))
    b.append(rect(42, 258, 24, 22, "#fff", "#9AA8B8", 1, 3)); b.append(txt(54, 273, "−", 14, INK, "middle", "700"))
    b.append(txt(76, 273, "← add / remove a symbol (1.4)", 8.5, SUB))
    b.append(rect(330, 20, 300, 250, "#fff", "#9AA8B8", 1.2))
    b.append(txt(480, 14, "canvas", 9.5, SUB, "middle"))
    b.append(arrow(150, 112, 380, 112))
    b.append(txt(262, 104, "drag & drop", 10, ACC, "middle", "700"))
    sc = 0.85
    _id, title, desc, w, h, bits = pick["eso-sun"]
    sc = 2.4
    b.append(f'<g transform="translate(400,130) scale({sc})">{"".join(bits)}</g>')
    b.append(rect(392, 122, w * sc + 16, h * sc + 16, "none", ACC, 1.2, dash="4 3"))
    b.append(txt(392, 112, "a clone (<use>) of the symbol", 9.5, ACC))
    for n, (x, y) in enumerate(((246, 41), (246, 70), (246, 160), (38, 268)), 1):
        pass
    for n, (x, y) in enumerate(((222, 41), (222, 69), (222, 172), (20, 247)), 1):
        b.append(badge(x, y, n))
    return figure(svg(W, H, "".join(b)),
                  "The Symbols dialog. <b>1</b> Library dropdown (starts on “Current document”; pick a “Manuscript – …” set). "
                  "<b>2</b> Search box. <b>3</b> Symbol list: drag a piece onto the canvas. <b>4</b> Add / remove symbol buttons (Inkscape 1.4).")


def fig_clones():
    W, H = 640, 190
    b = []
    tri = [(0, 56), (32, 0), (64, 56)]
    def tri_at(x, y, fill="none", stroke=LINE, cut=False):
        pts = [(x + a, y + c) for a, c in tri]
        s = poly(pts, fill, stroke, 1.6)
        if cut:
            s += line(x + 32, y, x + 32, y + 56, stroke, 1)
        return s
    b.append(txt(10, 18, "Copies (Ctrl+D)", 12, INK, weight="700"))
    b.append(txt(10, 34, "independent: edit one, the others stay", 9.5, SUB))
    for i, x in enumerate((20, 100, 180)):
        b.append(tri_at(x, 60, "none", LINE, cut=(i == 0)))
    b.append(txt(52, 140, "edited", 9, ACC, "middle")); b.append(txt(132, 140, "unchanged", 9, SUB, "middle")); b.append(txt(212, 140, "unchanged", 9, SUB, "middle"))
    b.append(line(320, 8, 320, 180, HELP, 1, "4 3"))
    b.append(txt(340, 18, "Clones (Alt+D) and symbol drops", 12, INK, weight="700"))
    b.append(txt(340, 34, "linked: edit the original, all follow", 9.5, SUB))
    for i, x in enumerate((350, 430, 510)):
        b.append(tri_at(x, 60, "#E9EDF2" if i else "#F7E8C8", "#2F6F9F" if i else GOLD, cut=True))
    b.append(txt(382, 140, "original", 9, GOLD, "middle")); b.append(txt(462, 140, "clone", 9, ACC, "middle")); b.append(txt(542, 140, "clone", 9, ACC, "middle"))
    b.append(arrow(382, 58, 462, 58, ACC, 1.2, 5)); b.append(arrow(382, 52, 542, 52, ACC, 1.2, 5))
    b.append(txt(10, 172, "Shift+D select original", 9, SUB)); b.append(txt(340, 172, "Shift+Alt+D unlink (turn a clone into plain shapes)", 9, SUB))
    return figure(svg(W, H, "".join(b)), "Copy versus clone. A symbol dropped from the Symbols dialog behaves like a clone of the library symbol.")


def fig_make_symbol():
    W, H = 640, 170
    b = []
    steps = [("1  Draw", "Draw the shape.\nGroup it:\nCtrl+G"), ("2  Name", "Object Properties\n(Ctrl+Shift+O):\nset ID and Title"),
             ("3  Add", "Symbols dialog:\nclick  +\n(Current document)"), ("4  Title", "Document title =\nlibrary name\n(Metadata)"),
             ("5  Save", "Save As SVG into\n…\\inkscape\\symbols\nthen restart")]
    for i, (h, body) in enumerate(steps):
        x = 6 + i * 128
        b.append(rect(x, 10, 112, 134, "#F4F6F9", "#9AA8B8", 1, 6))
        b.append(txt(x + 8, 30, h, 11, INK, weight="700"))
        for j, ln in enumerate(body.split("\n")):
            b.append(txt(x + 8, 52 + j * 15, ln, 9.5, SUB))
        if i < 4:
            b.append(arrow(x + 112, 77, x + 126, 77, ACC, 1.5, 6))
    for i in range(5):
        x = 6 + i * 128 + 56
        sh = [lambda x: poly([(x - 14, 128), (x, 104), (x + 14, 128)], "none", LINE, 1.4),
              lambda x: txt(x, 125, "ID · Title", 9, ACC, "middle"),
              lambda x: rect(x - 14, 106, 28, 22, "#fff", "#9AA8B8", 1, 3) + txt(x, 123, "+", 14, INK, "middle", "700"),
              lambda x: txt(x, 125, "“My symbols”", 9, ACC, "middle"),
              lambda x: rect(x - 12, 106, 24, 22, "#E3E8EE", "#9AA8B8", 1, 2) + txt(x, 121, "SVG", 8, INK, "middle")][i]
        b.append(sh(x))
    return figure(svg(W, H, "".join(b)), "Growing your own symbol collection: the five steps (full instructions in section 4).")


def fig_snap():
    W, H = 640, 190
    b = []
    labels = [("Node", "square marker at a corner", "node"), ("Midpoint", "triangle marker half way along a segment", "mid"),
              ("Path intersection", "cross where two paths meet", "inter"), ("Object centre", "dot at the middle of an object", "center"),
              ("Grid / guide", "lines you can lock on to", "grid")]
    for i, (name, desc, kind) in enumerate(labels):
        x0 = 8 + i * 126
        b.append(rect(x0, 8, 116, 120, "#fff", "#C5CEDA", 1, 4))
        cx, cy = x0 + 58, 66
        if kind == "node":
            b.append(poly([(cx - 36, cy + 26), (cx, cy - 26), (cx + 36, cy + 26)], "none", LINE, 1.4))
            b.append(rect(cx - 4, cy - 30, 8, 8, "none", ACC, 1.6))
        elif kind == "mid":
            b.append(line(cx - 40, cy, cx + 40, cy, LINE, 1.4))
            b.append(poly([(cx - 5, cy - 3), (cx + 5, cy - 3), (cx, cy - 12)], "none", ACC, 1.6))
        elif kind == "inter":
            b.append(line(cx - 38, cy - 24, cx + 38, cy + 24, LINE, 1.4)); b.append(line(cx - 38, cy + 24, cx + 38, cy - 24, LINE, 1.4))
            b.append(line(cx - 6, cy - 6, cx + 6, cy + 6, ACC, 1.8)); b.append(line(cx - 6, cy + 6, cx + 6, cy - 6, ACC, 1.8))
        elif kind == "center":
            b.append(rect(cx - 34, cy - 22, 68, 44, "none", LINE, 1.4)); b.append(circ(cx, cy, 3, ACC, ACC, 1)); b.append(circ(cx, cy, 6.5, "none", ACC, 1.4))
        else:
            for k in range(5):
                b.append(line(cx - 44 + k * 22, cy - 32, cx - 44 + k * 22, cy + 32, "#C5CEDA", 0.8))
                b.append(line(cx - 44, cy - 32 + k * 16, cx + 44, cy - 32 + k * 16, "#C5CEDA", 0.8))
            b.append(line(cx - 44, cy - 16 + 8, cx + 44, cy - 8, GOLD, 1.2, "5 3"))
        b.append(txt(x0 + 58, 144, name, 10, INK, "middle", "700"))
        b.append(txt(x0 + 58, 158, desc[:26], 7.6, SUB, "middle"))
        if len(desc) > 26:
            b.append(txt(x0 + 58, 168, desc[26:].strip(), 7.6, SUB, "middle"))
    return figure(svg(W, H, "".join(b)), "What the main snap targets look like when Inkscape catches one. Switch on only the ones you need.")


def fig_triangle_thirds():
    W, H = 640, 215
    b = []
    a = 150
    h = a * sqrt(3) / 2
    def base(x0):
        return (x0 + a / 2 * 0.62, 20), (x0 + 0, 20 + h * 0.62), (x0 + a * 0.62, 20 + h * 0.62)
    s = 0.62
    steps = ["1  Triangle", "2  Medians", "3  Centroid", "4  Three lines"]
    for i, name in enumerate(steps):
        x0 = 8 + i * 158
        A = (x0 + 66 + 20, 30); Bp = (x0 + 20, 30 + 111); C = (x0 + 152 - 20 + 0, 30 + 111)
        A = (x0 + 76, 28); Bp = (x0 + 10, 28 + 114); C = (x0 + 142, 28 + 114)
        b.append(rect(x0 - 4, 6, 150, 190, "#fff", "#C5CEDA", 1, 4))
        mA = ((Bp[0] + C[0]) / 2, Bp[1]); mB = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2); mC = ((A[0] + Bp[0]) / 2, (A[1] + Bp[1]) / 2)
        G = ((A[0] + Bp[0] + C[0]) / 3, (A[1] + Bp[1] + C[1]) / 3)
        if i == 3:
            for pts, col in (([A, Bp, G], "#F3E3C3"), ([Bp, C, G], "#D9E6F2"), ([C, A, G], "#E4EDD9")):
                b.append(poly(pts, col, "none", 0))
        b.append(poly([A, Bp, C], "none", LINE, 1.6))
        if i in (1, 2):
            for p, q in ((A, mA), (Bp, mB), (C, mC)):
                b.append(line(*p, *q, ACC, 1.1, "4 3" if i == 2 else None))
            for m in (mA, mB, mC):
                b.append(poly([(m[0] - 4, m[1] + 4), (m[0] + 4, m[1] + 4), (m[0], m[1] - 4)], "#fff", ACC, 1.2) if m is mA else circ(m[0], m[1], 3, "#fff", ACC, 1.2))
        if i >= 2:
            b.append(circ(G[0], G[1], 3.6, GOLD, GOLD, 1))
        if i == 3:
            for p in (A, Bp, C):
                b.append(line(*p, *G, LINE, 1.4))
            b.append(txt(x0 + 71, 160, "each part = 1/3 of the area", 8, SUB, "middle"))
        b.append(txt(x0 + 71, 182, name, 10.5, INK, "middle", "700"))
    return figure(svg(W, H, "".join(b)),
                  "Method A: dividing a triangle into three equal areas. Draw the medians (snap to node → midpoint), mark where they cross (the centroid), then keep only the three lines from the centroid to the corners.")


def tri_strips_fig():
    W, H = 640, 220
    b = []
    A, Bp, C = (110, 20), (20, 180), (200, 180)
    h = 160
    def chord(t_):
        y = A[1] + h * t_
        half = 90 * t_
        return (110 - half, y), (110 + half, y)
    for panel, (x0, name, ts, fills) in enumerate((
        (0, "equal HEIGHTS (Interpolate, exponent 1)", [1 / 3, 2 / 3], ("#F3E3C3", "#D9E6F2", "#E4EDF1")),
        (320, "equal AREAS (Interpolate, exponent 0.5)", [sqrt(1 / 3), sqrt(2 / 3)], ("#F3E3C3", "#D9E6F2", "#E4EDF1")))):
        sh = lambda p: (p[0] + x0, p[1])
        cuts = [chord(t_) for t_ in ts]
        b.append(poly([sh(A), sh(cuts[0][0]), sh(cuts[0][1])], fills[0], "none", 0))
        b.append(poly([sh(cuts[0][0]), sh(cuts[0][1]), sh(cuts[1][1]), sh(cuts[1][0])], fills[1], "none", 0))
        b.append(poly([sh(cuts[1][0]), sh(cuts[1][1]), sh(Bp if False else C), sh(Bp)], fills[2], "none", 0))
        b.append(poly([sh(A), sh(Bp), sh(C)], "none", LINE, 1.6))
        for (p, q) in cuts:
            b.append(line(*sh(p), *sh(q), ACC, 1.3))
        b.append(txt(x0 + 110, 205, name, 10, INK, "middle", "700"))
        areas = [ts[0] ** 2, ts[1] ** 2 - ts[0] ** 2, 1 - ts[1] ** 2]
        for k, (ya, ar) in enumerate(zip((A[1] + h * ts[0] * 0.62, A[1] + h * (ts[0] + ts[1]) / 2 + 4, A[1] + h * (ts[1] + 1) / 2 + 6), areas)):
            b.append(txt(x0 + 110, ya, f"{ar * 100:.0f}%", 9.5, INK, "middle", "700"))
    return figure(svg(W, H, "".join(b)),
                  "Slicing a triangle with lines parallel to its base. Equal spacing gives unequal areas (11%, 33%, 56%); spacing by √(k/n) gives three exactly equal parts.")


def fig_align():
    W, H = 640, 150
    b = []
    for panel in range(2):
        x0 = 20 + panel * 320
        b.append(rect(x0, 8, 280, 110, "#fff", "#C5CEDA", 1, 4))
        ws, ys = (60, 40, 80), ((20, 52, 30) if panel == 0 else (40, 40, 40))
        xs = (30, 110, 190) if panel == 0 else (30, 110, 190)
        for k in range(3):
            hh = (30, 44, 24)[k]
            y = (16, 58, 30)[k] if panel == 0 else 56 - hh / 2 + 4
            b.append(rect(x0 + xs[k], y + 12, (46, 46, 46)[k], hh, "#E9EDF2", LINE, 1.3))
        if panel == 1:
            b.append(line(x0 + 10, 72 + 4, x0 + 270, 72 + 4, ACC, 1, "4 3"))
        b.append(txt(x0 + 140, 138, ("before: scattered", "after: Align centres on horizontal axis + Distribute gaps")[panel], 9.5, INK, "middle", "700"))
    b.append(arrow(300, 60, 338, 60))
    return figure(svg(W, H, "".join(b)), "Align & Distribute (Ctrl+Shift+A): line pieces up on a shared axis and space them evenly.")


def fig_transform():
    W, H = 640, 245
    b = []
    b.append(rect(0, 0, 300, 235, "#F4F6F9", "#9AA8B8", 1.2, 6))
    b.append(txt(12, 20, "Transform  (Object › Transform,  Shift+Ctrl+M)", 10, INK, weight="700"))
    for i, nm in enumerate(("Move", "Scale", "Rotate", "Skew", "Matrix")):
        b.append(rect(10 + i * 56, 30, 54, 20, "#fff" if i == 0 else "#E3E8EE", "#9AA8B8", 1, 3))
        b.append(txt(37 + i * 56, 44, nm, 9.5, INK if i == 0 else SUB, "middle"))
    b.append(rect(14, 62, 12, 12, "#fff", ACC, 1.4)); b.append(txt(16, 72, "✓", 10, ACC)); b.append(txt(34, 72, "Relative move", 10, INK))
    for j, (lab, val) in enumerate((("Horizontal:", "0.30556"), ("Vertical:", "0.00000"))):
        b.append(txt(14, 96 + j * 30, lab, 10, SUB)); b.append(rect(90, 82 + j * 30, 80, 20, "#fff", "#9AA8B8", 1, 3)); b.append(txt(100, 96 + j * 30, val, 10, INK))
        b.append(rect(178, 82 + j * 30, 40, 20, "#fff", "#9AA8B8", 1, 3)); b.append(txt(188, 96 + j * 30, "in ▾", 10, INK))
    b.append(rect(14, 150, 12, 12, "#fff", "#9AA8B8", 1.4)); b.append(txt(34, 160, "Apply to each object separately", 10, INK))
    b.append(rect(14, 180, 70, 22, "#fff", "#9AA8B8", 1, 3)); b.append(txt(49, 195, "Clear", 10, INK, "middle"))
    b.append(rect(200, 180, 80, 22, ACC, ACC, 1, 3)); b.append(txt(240, 195, "Apply", 10, "#fff", "middle", "700"))
    b.append(txt(14, 222, "Tip: fields accept sums, e.g.  11/36  with unit “in”.", 9, SUB))
    # right: rotate
    b.append(rect(330, 0, 300, 235, "#F4F6F9", "#9AA8B8", 1.2, 6))
    b.append(txt(342, 20, "Rotate tab", 10, INK, weight="700"))
    b.append(txt(344, 52, "Angle:", 10, SUB)); b.append(rect(390, 38, 60, 20, "#fff", "#9AA8B8", 1, 3)); b.append(txt(400, 52, "36.00", 10, INK)); b.append(txt(458, 52, "°", 10, INK))
    b.append(txt(344, 82, "positive angles turn counter-clockwise by default;", 9, SUB)); b.append(txt(344, 94, "the two small arrow buttons switch direction", 9, SUB))
    c = (480, 160); R = 58
    b.append(circ(*c, R, "none", HELP, 1, "4 3"))
    for k in range(3):
        p, q = clock_pt(c, R, 36 * k), clock_pt(c, R, 36 * k + 180)
        b.append(line(*p, *q, LINE if k == 0 else ACC, 1.5))
    b.append(circ(*c, 3, GOLD, GOLD, 1))
    b.append(txt(c[0] + 66, c[1] - 52, "Ctrl+D, Apply", 9, ACC)); b.append(txt(c[0] + 66, c[1] - 40, "(repeat)", 9, ACC))
    b.append(txt(c[0], c[1] + R + 16, "diameter line rotated 36° each time → 10 sectors", 9, SUB, "middle"))
    return figure(svg(W, H, "".join(b)), "Left: Transform › Move with “Relative move” shifts a selection by exactly one square (11/36 in). Right: duplicating a diameter and rotating it divides a circle without any measuring.")


def fig_layers():
    W, H = 640, 190
    b = [rect(0, 0, 300, 180, "#F4F6F9", "#9AA8B8", 1.2, 6)]
    b.append(txt(12, 20, "Layers and Objects  (Ctrl+Shift+L)", 10, INK, weight="700"))
    rows = [("Tracing guides", False, True), ("Writing cells", False, False), ("Markers", False, False), ("Frame & header", True, False)]
    for i, (nm, locked, hidden) in enumerate(rows):
        y = 34 + i * 30
        b.append(rect(10, y, 280, 26, "#fff", "#C5CEDA", 1, 3))
        b.append(txt(40, y + 17, nm, 10.5, INK))
        b.append(txt(20, y + 17, "▾", 10, SUB))
        b.append(txt(238, y + 17, "◌" if hidden else "◉", 11, ACC if not hidden else SUB, "middle"))
        b.append(txt(268, y + 17, "🔒" if locked else "🔓", 10, ACC if locked else "#9AA8B8", "middle"))
    b.append(badge(238, 30, 1, 8)); b.append(badge(268, 30, 2, 8))
    b.append(txt(330, 50, "1  eye: show / hide the layer (hide guides to print blank)", 10, SUB))
    b.append(txt(330, 72, "2  padlock: lock the layer so clicks cannot move it", 10, SUB))
    b.append(txt(330, 110, "Lock the “Frame & header” layer before you start working.", 10, INK))
    b.append(txt(330, 128, "New layer: Layer › Add Layer…  Rename: double-click the name.", 10, SUB))
    b.append(txt(330, 146, "Move a selection to another layer: Layer › Move Selection", 10, SUB))
    b.append(txt(330, 160, "to Layer…  (or Shift+PageUp / Shift+PageDown).", 10, SUB))
    return figure(svg(W, H, "".join(b)), "Layer controls (schematic). In 1.2 and later, layers and objects share one dialog; in 1.0/1.1 it was a separate “Layers” dialog.")


def fig_star_table():
    # outlines of star polygons as the Star tool draws them
    W, H = 640, 150
    items = [(5, 2), (7, 2), (7, 3), (8, 3), (9, 4), (12, 5)]
    b = []
    for i, (n, k) in enumerate(items):
        c = (60 + i * 104, 60); R = 44
        ratio = cos(pi * k / n) / cos(pi * (k - 1) / n)
        pts = []
        for j in range(n):
            pts.append(clock_pt(c, R, 360 * j / n))
            pts.append(clock_pt(c, R * ratio, 360 * (j + 0.5) / n))
        b.append(circ(*c, R, "none", HELP, 0.8, "3 3"))
        b.append(poly(pts, "#F7F0E2", LINE, 1.4))
        b.append(txt(c[0], 130, f"{{{n}/{k}}}", 11, INK, "middle", "700"))
        b.append(txt(c[0], 144, f"{n} · {ratio:.4f}", 9, SUB, "middle"))
    return figure(svg(W, H, "".join(b)), "Star-tool outlines: Corners · Spoke ratio for each star polygon {n/k}.")


def fig_booklet():
    W, H = 640, 120
    b = []
    sheets = [("Sheet 1 front", "8", "1"), ("Sheet 1 back", "2", "7"), ("Sheet 2 front", "6", "3"), ("Sheet 2 back", "4", "5")]
    for i, (nm, l, r) in enumerate(sheets):
        x = 10 + i * 156
        b.append(rect(x, 8, 140, 80, "#fff", LINE, 1.3))
        b.append(line(x + 70, 8, x + 70, 88, HELP, 1, "4 3"))
        b.append(txt(x + 35, 58, l, 26, INK, "middle", "700")); b.append(txt(x + 105, 58, r, 26, INK, "middle", "700"))
        b.append(txt(x + 70, 106, nm, 10, SUB, "middle"))
    return figure(svg(W, H, "".join(b)), "How make_booklet.py lays out an 8-page booklet: two pages per landscape sheet, in folding order.")


def preview_img(name, cap):
    """Embed a rendered picture from extension_previews/ (made from the real extension output)."""
    p = HERE / "extension_previews" / name
    if not p.exists():
        return ""
    data = base64.b64encode(p.read_bytes()).decode()
    return f'<div class="figure"><img style="width:100%" src="data:image/png;base64,{data}"><div class="cap">{cap}</div></div>'


def gallery(ids, cols=6, cell=96):
    pick = {i[0]: i for i in geo.symbol_items()}
    rows = (len(ids) + cols - 1) // cols
    W = cols * (cell + 8) + 8
    H = rows * (cell + 24) + 8
    b = []
    for n, sid in enumerate(ids):
        _id, title, _d, w, h, bits = pick["geo-" + sid]
        x = 8 + (n % cols) * (cell + 8)
        y = 8 + (n // cols) * (cell + 24)
        sc = min((cell - 8) / w, (cell - 8) / h, 1.0)
        b.append(rect(x, y, cell, cell, "#fff", "#DDE3EA", 1, 4))
        b.append(f'<g transform="translate({f(x + cell / 2 - w * sc / 2)},{f(y + cell / 2 - h * sc / 2)}) scale({f(sc)})">{"".join(bits)}</g>')
        short = title if len(title) <= 22 else title.split(" · ")[-1]
        short = short if len(short) <= 24 else short[:23] + "…"
        b.append(txt(x + cell / 2, y + cell + 12, short, 7.6, SUB, "middle"))
    return svg(W, H, "".join(b), "fig gallery")


def fig_unlink_text():
    W, H = 640, 175
    b = []
    b.append(rect(6, 8, 190, 150, "#F4F6F9", "#9AA8B8", 1, 6))
    b.append(txt(16, 28, "1  Drop from Symbols", 11, INK, weight="700"))
    b.append(rect(34, 48, 60, 90, "#fff", LINE, 1.3)); b.append(txt(64, 104, "#", 40, INK, "middle", "600"))
    b.append(txt(110, 80, "linked <use>", 9.5, ACC)); b.append(txt(110, 94, "text is NOT", 9.5, ACC)); b.append(txt(110, 108, "editable here", 9.5, ACC))
    b.append(arrow(200, 84, 222, 84, ACC, 1.6, 6))
    b.append(rect(226, 8, 190, 150, "#F4F6F9", "#9AA8B8", 1, 6))
    b.append(txt(236, 28, "2  Shift+Alt+D", 11, INK, weight="700"))
    b.append(rect(254, 48, 60, 90, "#fff", ACC, 1.3, dash="4 3")); b.append(txt(284, 104, "#", 40, INK, "middle", "600"))
    b.append(txt(330, 80, "plain group:", 9.5, SUB)); b.append(txt(330, 94, "text is now a", 9.5, SUB)); b.append(txt(330, 108, "normal text object", 9.5, SUB))
    b.append(arrow(420, 84, 442, 84, ACC, 1.6, 6))
    b.append(rect(446, 8, 190, 150, "#F4F6F9", "#9AA8B8", 1, 6))
    b.append(txt(456, 28, "3  Text tool (T)", 11, INK, weight="700"))
    b.append(rect(474, 48, 60, 90, "#fff", LINE, 1.3)); b.append(txt(504, 104, "7", 40, INK, "middle", "600"))
    b.append(line(512, 70, 512, 112, ACC, 1.4))
    b.append(txt(550, 80, "click into the", 9.5, SUB)); b.append(txt(550, 94, "text, type the", 9.5, SUB)); b.append(txt(550, 108, "number you want", 9.5, SUB))
    return figure(svg(W, H, "".join(b)), "Text inside a symbol belongs to the symbol. Unlink the dropped copy first, then edit.")


def fig_trace():
    W, H = 640, 175
    b = []
    stages = ["1 Scan 600 dpi", "2 Trace Bitmap", "3 Break Apart", "4 Combine", "5 Symbol"]
    for i, nm_ in enumerate(stages):
        x = 8 + i * 126
        b.append(rect(x, 6, 116, 130, "#fff", "#C5CEDA", 1, 4))
        cx, cy = x + 58, 66
        if i == 0:
            b.append(circ(cx, cy, 30, "none", "#7a7f86", 7)); b.append(circ(cx, cy, 30.5, "none", "#aab0b7", 1, "2 2"))
            for k in range(3):
                b.append(line(x + 8, cy + 18 + k * 12 - 12, x + 108, cy + 18 + k * 12 - 12, "#B7D2EA", 0.8))
            b.append(txt(cx, 124, "grey pixels", 8.5, SUB, "middle"))
        elif i == 1:
            b.append(f'<path d="M {cx-34} {cy} a 34 34 0 1 0 68 0 a 34 34 0 1 0 -68 0 Z M {cx-24} {cy} a 24 24 0 1 1 48 0 a 24 24 0 1 1 -48 0 Z" fill="{INK}" fill-rule="evenodd"/>')
            b.append(txt(cx, 124, "one path, hole kept", 8.5, SUB, "middle"))
        elif i == 2:
            b.append(circ(cx, cy, 34, INK, INK, 1)); b.append(circ(cx, cy, 24, INK, "#fff", 1.5, "3 2"))
            b.append(txt(cx, 124, "counter turns solid", 8.5, "#B03A2E", "middle"))
        elif i == 3:
            b.append(f'<path d="M {cx-34} {cy} a 34 34 0 1 0 68 0 a 34 34 0 1 0 -68 0 Z M {cx-24} {cy} a 24 24 0 1 1 48 0 a 24 24 0 1 1 -48 0 Z" fill="{INK}" fill-rule="evenodd"/>')
            b.append(txt(cx, 124, "hole is back", 8.5, SUB, "middle"))
        else:
            b.append(rect(cx - 36, cy - 44, 72, 88, "none", GOLD, 1.2))
            b.append(f'<path d="M {cx-28} {cy} a 28 28 0 1 0 56 0 a 28 28 0 1 0 -56 0 Z M {cx-19} {cy} a 19 19 0 1 1 38 0 a 19 19 0 1 1 -38 0 Z" fill="{LINE}" fill-rule="evenodd"/>')
            b.append(txt(cx, 124, "in a 3-square cell", 8.5, SUB, "middle"))
        b.append(txt(x + 58, 154, nm_, 10, INK, "middle", "700"))
        if i < 4:
            b.append(arrow(x + 117, 70, x + 125, 70, ACC, 1.4, 5))
    return figure(svg(W, H, "".join(b)), "From a pen letter to a symbol, shown with an “o”. Break Apart makes every counter (the inside of o, e, a, ס, ם…) a solid shape; Combine cuts it out again.")


def tables():
    # equal-area fractions
    rows = []
    for n in (2, 3, 4, 5, 6, 8, 10):
        rows.append("<tr><td>" + str(n) + "</td><td>" + " · ".join(f"{sqrt(k / n):.4f}" for k in range(1, n)) + "</td></tr>")
    return "".join(rows)


def star_rows():
    out = []
    for (n, k) in [(5, 2), (6, 2), (7, 2), (7, 3), (8, 2), (8, 3), (9, 2), (9, 4), (10, 3), (12, 5)]:
        r = cos(pi * k / n) / cos(pi * (k - 1) / n)
        out.append(f"<tr><td>{{{n}/{k}}}</td><td>{n}</td><td>{r:.4f}</td></tr>")
    return "".join(out)


CSS = """
@page { size: 8.5in 11in; margin: 0.7in 0.75in 0.8in 0.75in;
  @bottom-center { content: "Manuscript toolkit · Inkscape tutorial · " counter(page); font: 8pt 'Noto Sans'; color: #6E7F94; } }
html { font-family: 'Noto Sans', sans-serif; font-size: 10pt; color: #243140; line-height: 1.42; }
body { margin: 0; }
h1 { font-size: 22pt; margin: 0 0 4pt; color: #243140; }
h2 { font-size: 15pt; margin: 22pt 0 6pt; padding-bottom: 3pt; border-bottom: 1.5px solid #A88B5C; color: #243140; break-after: avoid; }
h2.newpage { break-before: page; margin-top: 0; }
h3 { font-size: 11pt; margin: 12pt 0 3pt; color: #2F6F9F; break-after: avoid; }
p { margin: 4pt 0 6pt; }
ul, ol { margin: 3pt 0 6pt 16pt; padding: 0; } li { margin: 1.5pt 0; }
code, kbd { font-family: 'Noto Sans Mono', monospace; font-size: 8.8pt; background: #EEF1F5; padding: 0 3pt; border-radius: 2px; }
kbd { border: 1px solid #C5CEDA; background: #F7F9FB; }
.menu { color: #243140; font-weight: 600; white-space: nowrap; }
.figure { margin: 8pt 0 10pt; break-inside: avoid; text-align: center; }
.figure svg { max-width: 100%; height: auto; }
.cap { font-size: 8.3pt; color: #6E7F94; margin: 3pt 6pt 0; text-align: left; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9pt; break-inside: avoid; }
th { background: #E9EDF2; text-align: left; padding: 3pt 6pt; border: 1px solid #C5CEDA; }
td { padding: 2.5pt 6pt; border: 1px solid #DDE3EA; vertical-align: top; }
.note, .warn, .ver { border-left: 4px solid #2F6F9F; background: #F0F5FA; padding: 5pt 9pt; margin: 8pt 0; break-inside: avoid; font-size: 9.4pt; }
.warn { border-color: #B03A2E; background: #FBEFED; }
.ver { border-color: #A88B5C; background: #FAF5EA; }
.note b, .warn b, .ver b { color: #243140; }
.cover { text-align: left; padding-top: 30pt; }
.cover .sub { font-size: 12pt; color: #6E7F94; margin-bottom: 18pt; }
.toc { columns: 2; column-gap: 24pt; font-size: 10pt; margin-top: 10pt; }
.toc div { margin: 2pt 0; }
.steps li { margin: 3pt 0; }
.small { font-size: 8.6pt; color: #6E7F94; }
svg.gallery { width: 100%; height: auto; }
"""


def kb(s):
    return "<kbd>" + esc(s) + "</kbd>"


def menu(s):
    return '<span class="menu">' + esc(s).replace("&gt;", "›") + "</span>"


def body_html():
    K, M = kb, menu
    h = []
    A = h.append
    A(f'''<div class="cover"><h1>Inkscape, step by step</h1>
<div class="sub">A practical guide for building, dividing and reusing shapes with the Manuscript Practice toolkit<br>
Windows · Inkscape 1.2, 1.3 and 1.4 (this guide was checked against the 1.4 menus and shortcut files; where 1.2 or 1.3 differ, a gold box says so)</div>
<div class="toc">
<div><b>1</b> How to read this guide</div><div><b>2</b> The Inkscape window</div><div><b>3</b> Essential shortcuts</div>
<div><b>4</b> The Symbols panel</div><div><b>5</b> Clones, copies and editable text</div><div><b>6</b> Make your own symbol collection</div>
<div><b>7</b> Scan calligraphy, make symbols</div><div><b>8</b> Snapping and the grid</div><div><b>9</b> Align, Distribute and Transform</div>
<div><b>10</b> Dividing shapes yourself</div><div><b>11</b> Layers</div><div><b>12</b> Templates</div>
<div><b>13</b> Printing and booklets</div><div><b>14</b> Text and right-to-left scripts</div><div><b>15</b> Exporting PDF and PNG</div>
<div><b>16</b> Troubleshooting</div><div><b>A</b> Extension examples</div><div><b>B</b> Reference tables and practice</div></div>
</div>''')

    A('<h2>1 How to read this guide</h2>')
    A(f'''<p>Menu paths are written like {M("Object > Symbols")}; keys like {K("Ctrl+Shift+Y")}. The toolkit's unit is <b>U = 11/36 inch</b> (29.333 px at 96 px per inch): one writing square. Every template has a document grid at that size, so pieces snap to squares.</p>
<div class="ver"><b>Versions.</b> Inkscape 1.2 (2022) reorganised the Snap controls, merged Layers and Objects into one dialog and replaced the old PNG-export dialog. 1.3 (2023) rebuilt Document Properties and added Document Resources. 1.4 (2024) changed how symbols are added. Where a path differs you will see a gold box like this one.</div>
<div class="note"><b>Check your version:</b> {M("Help > About Inkscape")}. If a menu entry in this guide is missing, press {K("Ctrl+Shift+P")} (Preferences) and use the search in {M("Interface > Keyboard")} to find the command, or look in the other menus; commands rarely disappear, they move.</div>''')

    A('<h2>2 The Inkscape window</h2>')
    A(fig_window())
    A(f'''<ul><li><b>Toolbox</b> (left): pick a tool. Hover for its name and key.</li>
<li><b>Tool controls bar</b> (top): numbers for the active tool. With the Selector it shows X, Y, W, H; with the Star tool it shows Corners and Spoke ratio; with the Ellipse tool Start and End angles.</li>
<li><b>Dock</b> (right): dialogs such as Symbols, Layers and Objects, Fill and Stroke, Transform, Align and Distribute open here as tabs. Drag a tab to rearrange it.</li>
<li><b>Snap controls</b> (top right, 1.2 and later): the snapping toggle and a drop-down for what to snap to. See section 8.</li>
<li><b>Status bar</b> (bottom): the cursor position, zoom, the current layer and hints about what your selection is.</li></ul>
<p><b>Moving around.</b> Scroll wheel pans up and down, {K("Shift")}+wheel pans sideways, {K("Ctrl")}+wheel zooms; or hold {K("Space")} and drag. Press {K("5")} to fit the page, {K("3")} to fit the selection, {K("4")} to fit the whole drawing, {K("1")} for 100%.</p>''')

    A('<h2>3 Essential shortcuts</h2>')
    A(f'''<table><tr><th style="width:26%">Tools</th><th style="width:24%">Edit</th><th style="width:25%">Object</th><th>Path</th></tr>
<tr><td>{K("S")} Selector<br>{K("N")} Node tool<br>{K("R")} Rectangle<br>{K("E")} Ellipse / Arc<br>{K("*")} Star / Polygon<br>{K("B")} Pen<br>{K("P")} Pencil<br>{K("T")} Text<br>{K("D")} Dropper<br>{K("Z")} Zoom<br>{K("M")} Measure</td>
<td>{K("Ctrl+Z")} undo<br>{K("Ctrl+Shift+Z")} redo<br>{K("Ctrl+D")} duplicate (copy)<br>{K("Alt+D")} clone<br>{K("Shift+D")} select original<br>{K("Shift+Alt+D")} unlink clone<br>{K("Ctrl+Alt+V")} paste in place<br>{K("Ctrl+A")} select all<br>{K("Esc")} deselect</td>
<td>{K("Ctrl+G")} group<br>{K("Ctrl+Shift+G")} ungroup<br>{K("H")} flip horizontal<br>{K("V")} flip vertical<br>{K("[")} {K("]")} rotate by the step angle (15° by default)<br>{K("Ctrl+[")} {K("Ctrl+]")} rotate 90°<br>{K("Home")} {K("End")} to top / bottom<br>{K("Ctrl+Shift+O")} Object Properties</td>
<td>{K("Ctrl+K")} combine<br>{K("Ctrl+Shift+K")} break apart<br>{K("Ctrl+Shift+C")} object to path<br>{K("Ctrl+Alt+C")} stroke to path<br>{K("Ctrl++")} union<br>{K("Ctrl+-")} difference<br>{K("Ctrl+*")} intersection<br>{K("Ctrl+/")} division<br>{K("Ctrl+Alt+/")} cut path<br>{K("Ctrl+L")} simplify<br>{K("Shift+Alt+B")} trace bitmap</td></tr></table>
<table><tr><th style="width:50%">Dialogs</th><th>View</th></tr>
<tr><td>{K("Ctrl+Shift+Y")} Symbols · {K("Ctrl+Shift+A")} Align and Distribute · {K("Ctrl+Shift+M")} Transform · {K("Ctrl+Shift+F")} Fill and Stroke · {K("Ctrl+Shift+L")} Layers and Objects · {K("Ctrl+Shift+T")} Text and Font · {K("Ctrl+Shift+X")} XML Editor · {K("Ctrl+Shift+D")} Document Properties · {K("Ctrl+Shift+E")} Export</td>
<td>{K("#")} show / hide the grid · {K("%")} snapping on / off · {K("Ctrl+R")} rulers · {K("5")} {K("3")} {K("4")} {K("1")} zoom · {K("Ctrl")} while drawing: constrain to 15° steps or a circle/square</td></tr></table>
<div class="note"><b>Tip.</b> Hold {K("Ctrl")} while scaling or drawing to keep proportions; hold {K("Shift")} to scale from the centre. In the Selector's tool controls bar there are four toggles (scale stroke width, scale rounded corners, move gradients, move patterns): turn off <i>scale stroke width</i> so resized pieces keep their line weight.</div>''')

    A('<h2>4 The Symbols panel</h2>')
    A(f'''<p>A <b>symbol</b> is a drawing stored once in a library and used many times. The toolkit ships <b>one</b> small library, <i>Manuscript – Glyphs</i> (34 pieces: planets, zodiac signs, alchemical signs and two ornaments). Everything that can be calculated, such as grids, cells, numerals, lines, polygons, sacred geometry and teaching pieces, is made by an <b>extension</b> instead (section 17), so there is nothing to hunt for. Your own libraries (section 6) appear in the same dropdown.</p>
{fig_symbols_panel()}
<ol class="steps"><li>Open {M("Object > Symbols")} ({K("Ctrl+Shift+Y")}). The dropdown starts on <i>Current document</i>.</li>
<li>Choose <i>Manuscript – Glyphs</i> (or one of your own libraries).</li>
<li>Type in the search box to filter by title (for example <i>Mars</i>, <i>Leo</i>, <i>fire</i>).</li>
<li>Drag a piece onto the canvas. Hold the pointer over it to read its description. A dropped piece is a <b>clone</b> (an SVG <code>&lt;use&gt;</code>) of the library symbol, not a copy of its shapes.</li>
<li>Place the piece exactly with snapping (section 8) or the Transform dialog (section 9).</li></ol>
<div class="note"><b>Installed but not listed?</b> The files must be in <code>%APPDATA%\\inkscape\\symbols\\</code> and Inkscape must be restarted. See section 16.</div>''')

    A('<h2>5 Clones, copies, and why symbol text is not editable</h2>')
    A(fig_clones())
    A(f'''<table><tr><th>Command</th><th>What it makes</th><th>Use it for</th></tr>
<tr><td>{K("Ctrl+D")} {M("Edit > Duplicate")}</td><td>An independent copy</td><td>Pieces that will differ</td></tr>
<tr><td>{K("Alt+D")} {M("Edit > Clone > Create Clone")}</td><td>A linked clone</td><td>Repeated identical pieces</td></tr>
<tr><td>{K("Shift+D")} {M("Edit > Clone > Select Original")}</td><td>Selects the original of a clone</td><td>Finding the source (not available for library symbols, whose original is hidden in the library)</td></tr>
<tr><td>{K("Shift+Alt+D")} {M("Edit > Clone > Unlink Clone")}</td><td>Turns a clone into ordinary editable shapes</td><td>Anything you want to change in one place only</td></tr></table>
<h3>Why a symbol cannot hold editable text</h3>
<p>The text, shapes and colours of a symbol live <b>once</b>, in the library. Every piece you drop is only a pointer to it. Select a dropped “0” and the Text tool will not enter it, because there is nothing to edit in your drawing: the text is in the library. That is the same reason a whole group of clones can be restyled by changing the original.</p>
{fig_unlink_text()}
<p><b>The unlink-then-edit workflow</b> is therefore used for every piece that carries text (the Numerals cells, the stroke markers, the lesson header, angle labels, dimension labels):</p>
<ol class="steps"><li>Drop the piece from the Symbols dialog.</li><li>Press {K("Shift+Alt+D")} (unlink). The piece becomes a normal group.</li>
<li>Choose the Text tool ({K("T")}) and click into the text, or double-click it with the Selector; type the new text.</li>
<li>Optional: set Fill and Stroke for the group in {M("Object > Fill and Stroke")}. Colours set on a group apply to everything inside.</li></ol>
<div class="warn"><b>After unlinking, the piece is no longer linked.</b> Changing the library later will not change it. If a customised piece is worth reusing, select it, group it ({K("Ctrl+G")}) and add it to your own symbol library (section 6).</div>
<p>That is why this toolkit no longer keeps a symbol for every cell, letter or number: the <b>Cell Text</b> extension (section 17) draws the cells and puts <i>real, editable text</i> in them directly, so there is nothing to unlink. Pieces that are pure drawing never need unlinking either. Only the glyph outlines and the two ornaments remain symbols, and they hold no text.</p>''')

    A('<h2>6 Make your own symbol collection</h2>')
    A(fig_make_symbol())
    A(f'''<h3>Step by step (Inkscape 1.4)</h3>
<ol class="steps"><li><b>Draw</b> the piece. Keep it on the page grid so it snaps. Give it a stroke and fill you like, or, if you want to recolour each placed piece, set the fill to <i>unset</i> (the <b>?</b> button in {M("Object > Fill and Stroke")}); clones then take the colour you give the <code>&lt;use&gt;</code>.</li>
<li><b>Group</b> everything that belongs to the piece: {K("Ctrl+G")}.</li>
<li><b>Name it.</b> With the group selected open {M("Object > Object Properties")} ({K("Ctrl+Shift+O")}), type an <b>ID</b> (no spaces, e.g. <code>my-star-8</code>) and a <b>Title</b> (what people read, e.g. “8-point star”), press <b>Set</b>.</li>
<li><b>Add it as a symbol:</b> with the group selected, open {M("Object > Symbols")} and click the <b>+</b> button at the bottom of the dialog. The piece appears in <i>Current document</i>. The <b>−</b> button converts a symbol back to a group.</li>
<li>Repeat for each piece, in the same document. You can also put the symbols on the page as a catalogue so you can see them.</li>
<li><b>Name the library.</b> The document title becomes the library's name in the dropdown. Set it in {M("File > Document Properties > Metadata")} (Inkscape 1.2), or {M("File > Document Resources > Metadata")} (1.3 and 1.4); fill in <i>Title</i>, for example “My Symbols”.</li>
<li><b>Save</b> with {M("File > Save As")} as <i>Inkscape SVG</i> into <code>%APPDATA%\\inkscape\\symbols\\</code> (type that path into the file dialog's folder box; if the <code>symbols</code> folder does not exist, create it).</li>
<li><b>Restart Inkscape.</b> The library now appears in the Symbols dropdown by its title.</li></ol>
<div class="ver"><b>Older versions.</b> Inkscape 1.0 to 1.3 used {M("Object > Objects to Symbol")} ({K("Shift+Alt+M")}) to turn the selection into a symbol. Inkscape 1.4 no longer has that menu entry; use the <b>+</b> button instead. If your Object menu has Objects to Symbol, it does the same job.</div>
<h3>Growing the collection later</h3>
<ul><li>Open your saved file ({M("File > Open")}), add new drawings, group, name them and click <b>+</b>, then {K("Ctrl+S")} and restart Inkscape.</li>
<li>Prefer several small files to one huge one: <code>my_letters.svg</code>, <code>my_borders.svg</code>, <code>my_shapes.svg</code>. Each file is its own library.</li>
<li>To adapt a toolkit piece: drop it, unlink ({K("Shift+Alt+D")}), edit, group, click <b>+</b> in your own document. Never edit the toolkit's files in place; copy them first.</li>
<li>Back up the <code>symbols</code> folder; copying it to another computer moves your whole collection.</li></ul>''')

    A('<h2>7 Scan calligraphy letters and turn them into symbols</h2>')
    A(f'''<p>This turns letters you wrote with a calligraphy pen into reusable, scalable symbols. The steps are the same for Hebrew, Arabic, Greek or Latin letters.</p>
<h3>7.1 Prepare and scan</h3>
<ul><li>Write with black ink on white paper. Pale blue or grey guide lines are fine; they fall below the cutoff later. Leave space between letters so they never touch.</li>
<li>Scan at <b>600 dpi</b>, <b>grayscale</b> (not “photo”), at 100% size, saved as PNG or TIFF. Keep the page flat; wipe the glass. 300 dpi is the minimum for large pen strokes.</li>
<li>In the scanner software raise the contrast if the ink looks grey; do not sharpen.</li></ul>
<h3>7.2 Import and trace</h3>
<ol class="steps"><li>{M("File > Import")} ({K("Ctrl+I")}) the scan. In the dialog choose <i>Embed</i> (stays inside the SVG) and click OK.</li>
<li>Select the image and open {M("Path > Trace Bitmap")} ({K("Shift+Alt+B")}). In the dialog stay on <b>Single scan</b> and choose <b>Brightness cutoff</b> as the method.</li>
<li>Set the <b>threshold</b> (cutoff) about 0.45 to start. Use the preview (the <b>Update</b> button refreshes it): raise the threshold if thin hairlines vanish, lower it if the ink spreads or the grid lines appear.</li>
<li>In the options: <b>Suppress speckles</b> on, size about 5 to 10 (removes dust); <b>Smooth corners</b> about 1.0 (lower keeps pen edges sharper, higher rounds them); <b>Optimize paths</b> on. Leave <i>Invert image</i> off for black ink on white.</li>
<li>Click <b>Apply</b>. The traced paths appear on top of the bitmap; drag the top shape aside or delete the bitmap. The first run rarely looks perfect: {K("Ctrl+Z")} and change the cutoff.</li>
<li>Optional: {M("Path > Simplify")} ({K("Ctrl+L")}) reduces the node count a little; check that thin strokes did not change shape.</li></ol>
{fig_trace()}
<h3>7.3 Separate the letters and keep the counters</h3>
<p>If you traced a whole sheet, all letters are in one path. Split it, then rebuild each letter. The counters (the holes in <b>o</b>, <b>e</b>, <b>a</b>, <b>ס</b>, <b>ם</b>, <b>ב</b>, <b>ه</b>, <b>ق</b>) need special care because Break Apart turns every hole into a filled shape.</p>
<ol class="steps"><li>Select the traced path and choose {M("Path > Break Apart")} ({K("Ctrl+Shift+K")}). Every outline becomes its own object; specks are now individual shapes you can delete, and counters look black and solid.</li>
<li>Delete leftover specks.</li>
<li>For each letter, drag a selection rectangle (rubber band) round <b>the letter and all its counters</b>, then choose {M("Path > Combine")} ({K("Ctrl+K")}). The counter is cut out of the letter again.</li>
<li>If a counter stays solid after Combine, open {M("Object > Fill and Stroke")} and set the fill rule to <b>Even-odd</b> (the second of the two small buttons next to the fill type).</li>
<li>{K("Ctrl+G")} to group the letter if it has several separate parts (such as a letter with a dot).</li></ol>
<div class="note"><b>Faster for a single letter:</b> do not Break Apart at all. Trace one letter per scan (or one crop), and the traced path already has its counters. Use Break Apart only to remove specks, then Combine.</div>
<h3>7.4 Size, align and turn it into a symbol</h3>
<ol class="steps"><li>Scale all letters by the same factor so the pen size stays consistent: select one, set its height with the lock closed, note the scale %, and use {M("Object > Transform > Scale")} with a percentage for the others.</li>
<li>Line the letters up on a common baseline: draw a guide (drag from the ruler, {K("Ctrl+R")}) and snap each letter's bottom to it, or use {M("Object > Align and Distribute")} with <i>Relative to: Page</i> or <i>Last selected</i>.</li>
<li>Remove the fill if you want a recolourable piece: in Fill and Stroke click the <b>?</b> (unset) button on <i>Fill</i>. Otherwise leave it black.</li>
<li>Group ({K("Ctrl+G")}), set ID and Title ({K("Ctrl+Shift+O")}, e.g. <code>alef-1</code> and “Alef, pen, pass 1”), then in the Symbols dialog press <b>+</b> (Inkscape 1.4; older versions: {M("Object > Objects to Symbol")}).</li>
<li>Set the document title, save into <code>%APPDATA%\\inkscape\\symbols\\</code> and restart, exactly as in section 6.</li></ol>
<div class="note"><b>Using the letters.</b> Make a 3-square-tall cell with {M("Extensions > Manuscript > Cells and Teaching > Cell Grid…")} (tick <i>Tall rows</i>) and drop the letter in: the cell's baseline is the bottom of the middle square. Because a symbol is a linked clone, you can scale every use at once later by editing the original in your library file.</div>''')

    A('<h2>8 Snapping and the grid</h2>')
    A(fig_snap())
    A(f'''<p><b>Snapping</b> pulls a dragged object or a drawn point to a nearby target. Toggle it with {K("%")}.</p>
<ul><li><b>Inkscape 1.2 and later:</b> the Snap controls are at the top right of the window: the main button turns snapping on and off, and a small arrow opens the popover. <i>Simple</i> mode offers a few groups (bounding boxes, nodes, alignment, others). Switch the popover to <i>Advanced</i> to tick individual targets: cusp and smooth nodes, midpoints, path intersections, object and rotation centres, page, grid and guides. Labels differ a little between 1.2, 1.3 and 1.4.</li>
<li><b>For geometry work</b> turn on: nodes, midpoints, path intersections, grid, guides. Leave object centres off unless you need them (see the warning below).</li></ul>
<div class="warn"><b>Triangle centre trap.</b> An object's “centre” is the middle of its bounding box (or its rotation centre), <b>not</b> the centroid of a triangle. In an equilateral triangle the bounding-box centre is half way up; the centroid is one third of the height above the base. Find the centroid by snapping to path intersections of the medians, as in section 10.</div>
<h3>The document grid</h3>
<p>Every toolkit template already has a grid of 11/36 in. To make your own: open {M("File > Document Properties")} ({K("Ctrl+Shift+D")}), go to the <b>Grids</b> tab (1.2) or the Grids section (1.3, 1.4), create a <i>Rectangular grid</i>, set the unit to <b>in</b> and spacing X and Y to <b>11/36</b> (Inkscape evaluates sums in number fields; if yours does not, type 0.30556 in or 29.3333 px). Show it with {K("#")}.</p>
<h3>Guides</h3>
<p>Show rulers with {K("Ctrl+R")}; drag from a ruler to create a guide. Double-click a guide to type its exact position and angle. Guides are also snap targets; delete one by dragging it back to the ruler.</p>''')

    A('<h2>9 Align, Distribute and Transform</h2>')
    A(fig_align())
    A(f'''<p>Open {M("Object > Align and Distribute")} ({K("Ctrl+Shift+A")}). Choose <b>Relative to</b> (Page, Selection, First selected, Last selected, Biggest or Smallest object) and then the align buttons; use the Distribute buttons for equal gaps or equal centres. The checkbox <i>Treat selection as group</i> moves a block as one.</p>
{fig_transform()}
<h3>Exact moves</h3>
<p>Open {M("Object > Transform")} ({K("Ctrl+Shift+M")}). On the <b>Move</b> tab tick <i>Relative move</i>, enter Horizontal and Vertical, unit <b>in</b>, press <b>Apply</b>. One writing square is 11/36 in, so type <code>11/36</code>. A negative Vertical value moves up or down depending on your Y-axis setting; try it once and use the sign that gives the direction you want.</p>
<h3>Rotate by exact angles</h3>
<ol class="steps"><li>Select the piece and open the <b>Rotate</b> tab of the Transform dialog.</li><li>Type the angle (for example 36) and choose the direction with the two small buttons beside the field (counter-clockwise or clockwise).</li><li>Press <b>Apply</b>. Each Apply turns the object again by that angle.</li></ol>
<p>The rotation is about the object's <b>rotation centre</b>, normally the middle of its bounding box. To rotate about another point (for example the end of an angle line, or the centre of a circle): click the selected object a second time so its handles turn into rotation handles, drag the small cross to the target point (snapping on), then rotate.</p>
<p>Quick alternatives: {K("[")} and {K("]")} rotate by the preference step ({M("Edit > Preferences > Behavior > Steps")}, <i>Rotation snaps every</i>, 15° by default), {K("Ctrl+[")} and {K("Ctrl+]")} rotate 90°, {K("H")} and {K("V")} flip. <b>This is why there is one Angle Line extension, not a symbol for every direction:</b> type the angle instead of keeping up, down, left and right versions.</p>
<h3>Angle lines</h3>
<p>{M("Extensions > Manuscript > Angle Line…")} draws a line at <b>any</b> angle and length (counter-clockwise from horizontal), optionally dashed, bent into an arc, or with arrowheads at either end, so there is no library of ready-made angled lines. The angles of sacred geometry: 36°, 72°, 108° and 54° belong to the pentagon, 60° and 120° to the hexagon and triangle, 45° and 135° to the square and octagon, 30° and 15° to the dodecagon.</p>
<ul><li>Select an object first and the line is centred on it; with nothing selected it starts in the middle of the page.</li>
<li>To measure an angle from another line, draw the second line with the same extension and the angle between them is the difference of the two numbers.</li>
<li>Details and every other extension: section 17.</li></ul>''')

    A('<h2>10 Dividing shapes yourself</h2>')
    A(f'''<p>Most divisions are one dialog away: {M("Extensions > Manuscript > Divide Shape…")} and the <i>Geometry</i> submenu (Triangle Constructions, Rectangles, Circle Divisions, Sacred Geometry, Pattern Grids, Page Canon) do them exactly, and section 17 lists them. Here is how to make your own by hand, which is also how you learn what the extensions do.</p>
<h3>10.1 Triangle into three equal parts (centroid)</h3>
{fig_triangle_thirds()}
<ol class="steps"><li>Draw or drop a triangle. Turn on snapping to <i>nodes</i> and <i>midpoints</i>.</li>
<li>With the Pen tool ({K("B")}) draw a line from a corner to the midpoint of the opposite side; repeat for all three corners ({K("Esc")} ends each line). They cross at the centroid.</li>
<li>Draw three new lines from the centroid (snap to <i>path intersection</i>) to each corner, then delete the three medians.</li>
<li>The three triangles each have exactly one third of the area. To colour them: duplicate the outline, select it with the three lines (combine the lines first with {K("Ctrl+K")}), and use {M("Path > Division")} ({K("Ctrl+/")}). The cut pieces are separate shapes.</li></ol>
<h3>10.2 Equal heights or equal areas: Interpolate</h3>
{tri_strips_fig()}
<p>{M("Extensions > Generate from Path > Interpolate Between Paths")} (listed as <i>Interpolate</i> in some versions) builds lines between two selected paths. Settings: <b>Interpolation steps</b> = (number of parts − 1); <b>Exponent</b>; <b>Duplicate endpaths</b> off; <b>Interpolation method</b> either option for straight lines.</p>
<ul><li><b>Equal heights</b> (rectangles, strips for ruling): exponent <code>1</code>. Two lines at the top and bottom with steps <code>2</code> give three equal strips; 3 steps give four.</li>
<li><b>Equal areas of a triangle</b> (strips parallel to the base): the cut positions measured from the apex are √(k/n) of the height. Interpolate does exactly this with <b>Exponent 0.5</b>: draw a tiny horizontal line at the apex (a 0.01 px line is fine) as the <i>first</i> path and the base as the <i>second</i>, with steps n − 1 and exponent 0.5. If the lines bunch at the wrong end, undo, select the other path first or tick <i>Use Z-order</i>, and run it again.</li>
<li><b>Equal-area rings in a circle</b>: the same trick with Object to Path ({K("Ctrl+Shift+C")}) circles: a tiny circle at the centre, the outer circle, exponent 0.5.</li></ul>
<div class="note">Interpolate needs two <b>paths</b>. Convert rectangles and circles with {M("Path > Object to Path")} first.</div>
<h3>10.3 Division and Cut Path</h3>
<ul><li>{M("Path > Division")} ({K("Ctrl+/")}): the <i>top</i> object cuts the <i>bottom</i> object into separate pieces. Combine several cutting lines into one path ({K("Ctrl+K")}) first.</li>
<li>{M("Path > Cut Path")} ({K("Ctrl+Alt+/")}): cuts the <i>stroke</i> of the bottom path at its intersections with the top path and removes the fill: use it to split a line into segments.</li>
<li>Both give normal objects you can colour, move or delete individually.</li></ul>
<h3>10.4 Circles into equal sectors</h3>
<ul><li><b>Arc tool.</b> Press {K("E")}, draw a circle, then in the tool controls bar set <b>Start</b> and <b>End</b> angles and click the <i>Slice</i> button; duplicate ({K("Ctrl+D")}) and change the angles for the next sector. Use <i>Make whole</i> to return to a full circle.</li>
<li><b>Diameter rotation</b> (even numbers of sectors N). Draw a vertical diameter with the Pen tool (snap to the circle's top and bottom nodes). Open Transform › Rotate and type 360/N (for 10 sectors, 36). Press {K("Ctrl+D")}, then <b>Apply</b>, and repeat until you have N/2 diameters (for 10 sectors: four times). Each diameter's bounding box is centred on the circle, so it turns about the centre without moving it. Odd numbers of sectors (3, 5, 7…) need single spokes: use the Arc tool or the library pieces.</li>
<li><b>Tiled clones.</b> {M("Edit > Clone > Create Tiled Clones")} makes rows and columns of clones, with optional shift, scale, rotation and colour change per row and column. For radial arrangements test with three clones first; the pivot is the original's centre, so you may need to place the original's rotation centre at the circle's centre before using the Rotation tab. If it swings the wrong way, {K("Ctrl+Z")} and use the diameter method above.</li></ul>
{fig_star_table()}
<h3>10.5 Regular polygons and star polygons</h3>
<ul><li>Star tool ({K("*")}): in the tool controls bar choose <b>Polygon</b> or <b>Star</b>, set <b>Corners</b>, and for stars the <b>Spoke ratio</b>. Rounded and Randomized stay at 0. Press {K("Ctrl")} while dragging to snap the rotation to 15° steps.</li>
<li>The Star tool draws the <b>outline</b> of a star. The ratio for the outline of star polygon {{n/k}} is cos(πk/n) ÷ cos(π(k−1)/n); the table in Appendix B lists the common ones. For the version with all the crossing lines drawn (a pentagram with its pentagon, for instance) use the library's <i>Star polygon</i> pieces.</li>
<li>Use {M("Path > Union")} ({K("Ctrl++")}) to merge two squares at 45° into an octagram outline, {M("Path > Difference")} ({K("Ctrl+-")}) to cut one shape out of another.</li></ul>
<h3>10.6 Rectangles, golden ratio and grids</h3>
<ul><li>Rectangle tool ({K("R")}): type W and H in the tool controls bar. The fields evaluate expressions: if H is 100 px, type <code>100*1.618</code> in W for a golden rectangle, or <code>100*sqrt(2)</code> (if your version rejects functions, use 141.42).</li>
<li>Equal parts of a line or rectangle: Interpolate with exponent 1 (10.2), or Align and Distribute with <i>Distribute</i> centres or gaps.</li>
<li>A grid of identical cells: draw one cell, open {M("Edit > Clone > Create Tiled Clones")}, set the number of rows and columns and press <b>Create</b>; the clones are placed edge to edge using the cell's own size.</li></ul>''')

    A(f'''<h3>10.7 The Glyphs library and the Tree of Life</h3>
<ul><li>The <i>Manuscript – Glyphs</i> library holds the planets, zodiac signs, alchemical elements, sulfur and salt and a circled cross as outlines (no font needed). The four element triangles are separate pieces on purpose: the orientation and the bar are what tell fire, water, air and earth apart, so flipping one does not give you the right symbol for the other.</li>
<li>The Tree of Life is an extension: {M("Extensions > Manuscript > Tree of Life…")} draws the ten sephiroth, Daath and the 22 paths at any size, with labels that are real text (#, numbers, Hebrew or transliterated names; Hebrew letters or numbers on the paths). Edit a label with the Text tool ({K("T")}).</li>
<li>Planet and letter attributions differ by tradition (Sefer Yetzirah, Golden Dawn, Thoth). The 16_kabbalah_correspondences templates say which one each column follows.</li></ul>''')
    A('<h2>11 Layers</h2>')
    A(fig_layers())
    A(f'''<p>Open {M("Layer > Layers and Objects")} ({K("Ctrl+Shift+L")}). In 1.0 and 1.1 the dialog was just “Layers”. The toolkit templates use layers such as <i>Frame &amp; header</i>, <i>Writing cells</i>, <i>Markers</i>, <i>Tracing guides</i>. Lock the frame layer (padlock) so you do not move it by accident; hide guide layers to print a blank version. In the Layer menu use <i>Add Layer…</i>, <i>Rename Layer…</i>, and <i>Move Selection to Layer…</i>.</p>''')

    A('<h2>12 Templates</h2>')
    A(f'''<ul><li><b>Use:</b> {M("File > New from Template")} ({K("Ctrl+Alt+N")}); pick the manuscript templates in the list (search <i>manuscript</i>), or just open a file from the toolkit and use {M("File > Save As")} so you never overwrite the original.</li>
<li><b>Create:</b> build a page, then {M("File > Save as Template…")}, give it a name, keywords and a description. It is stored in <code>%APPDATA%\\inkscape\\templates\\</code>.</li>
<li><b>Set the page size</b> with {M("File > Document Properties")}: US Letter landscape is 11 × 8.5 in. {M("Edit > Resize Page to Selection")} ({K("Shift+Ctrl+R")}) shrinks the page to fit the drawing.</li></ul>''')

    A('<h2>13 Printing and booklets</h2>')
    A(f'''<ul><li>Print at <b>100% / Actual size</b>, never “Fit to page”, so the squares stay 11/36 in.</li>
<li><b>Duplex</b> (two-sided): choose <i>Print on both sides</i> and <i>Flip on long edge</i> for portrait pages, <i>short edge</i> for landscape pages and booklet sheets.</li>
<li><b>Booklet:</b> export your pages as one PDF in reading order (section 15), then run the toolkit's tool:</li></ul>
<p><code>python3 make_booklet.py pages.pdf -o booklet.pdf</code> (add <code>--rtl</code> for Hebrew or Arabic, <code>--sheet tabloid</code> to keep Letter pages at 100%). It pads to a multiple of four pages and writes a plan file.</p>
{fig_booklet()}
<p>Print the booklet PDF double-sided, flip on the short edge, fold the stack in half and staple on the fold. Print one sheet first as a test.</p>''')

    A('<h2>14 Text and right-to-left scripts</h2>')
    A(f'''<ul><li>{K("T")}, click the canvas and type. Font, size, spacing and alignment are in the tool controls bar; the full set is in {M("Text > Text and Font")} ({K("Ctrl+Shift+T")}).</li>
<li><b>Hebrew and Arabic:</b> install Noto Serif Hebrew and Noto Naskh Arabic. Type or paste the text with your keyboard layout; Inkscape applies the Unicode bidirectional rules, so a line of Hebrew runs right to left. Right-align RTL text, or, for exact control, open the XML Editor ({K("Ctrl+Shift+X")}), select the text and add <code>direction:rtl;unicode-bidi:isolate;text-anchor:end</code> to its <code>style</code>.</li>
<li><b>Arabic forms:</b> type the letter with a zero-width joiner (U+200D): press {K("Ctrl+U")}, type <code>200d</code>, {K("Enter")}. A letter followed by U+200D takes its initial form, preceded and followed gives the medial form, preceded gives the final form.</li>
<li><b>Convert text to paths</b> ({M("Path > Object to Path")}, {K("Ctrl+Shift+C")}) so the page looks identical on computers without the fonts. This cannot be edited afterwards, so duplicate the layer or keep the original SVG.</li>
<li><b>Practice cells:</b> {M("Extensions > Manuscript > Cells and Teaching > Cell Text…")} puts each letter of a word in its own cell, and <i>Letter Keyboard…</i> gives you clickable Hebrew, Greek and Arabic keys (section 17).</li></ul>''')

    A('<h2>15 Exporting PDF and PNG</h2>')
    A(f'''<ul><li><b>PDF:</b> {M("File > Save a Copy")} ({K("Shift+Ctrl+Alt+S")}), choose <i>Portable Document Format</i>. In the options choose <i>Convert text to paths</i> (or <i>Embed fonts</i> if you want selectable text) and <i>Use document's page size</i>. Wording varies a little between versions. Multipage PDFs need 1.2 or later with multiple pages, otherwise export each page and join them with <code>pdfunite</code>.</li>
<li><b>PNG:</b> {M("File > Export")} ({K("Shift+Ctrl+E")}). In 1.2 and later this is a docked dialog with <i>Single Image</i> and <i>Batch Export</i>; choose <i>Page</i>, <i>Drawing</i>, <i>Selection</i> or <i>Custom</i>, set <b>DPI</b> (300 for print, 96 for screen), type a filename and press <i>Export</i>. In 1.0 and 1.1 it was the separate <i>Export PNG Image</i> dialog.</li>
<li>Check the page size and the 100% print setting before sending to the printer.</li></ul>''')

    A('<h2>16 Troubleshooting</h2>')
    A('''<table><tr><th style="width:34%">Problem</th><th>Fix</th></tr>
<tr><td>A symbol library does not appear</td><td>The <code>.svg</code> must be directly in <code>%APPDATA%\\inkscape\\symbols\\</code> (not in a sub-folder); restart Inkscape; select the library in the dropdown (it starts on “Current document”); check that the file has a document title.</td></tr>
<tr><td>The dropdown shows a file name, not a title</td><td>The document title is empty. Set it in Metadata (section 6) and save.</td></tr>
<tr><td>I cannot edit the letter in a glyph symbol</td><td>Glyphs are outlines, not text. Set their Fill on the clone, or use Cell Text (section 17) for letters you want to edit.</td></tr>
<tr><td>Object &gt; Objects to Symbol is missing</td><td>You are on 1.4. Select the group and click the + button at the bottom of the Symbols dialog.</td></tr>
<tr><td>Letters or numerals look black and I wanted grey tracing</td><td>The piece's text fill is unset: select the clone and set Fill to #E9EDF2 and Stroke to #9AA8B8 in Fill and Stroke.</td></tr>
<tr><td>Snapping does nothing</td><td>Snapping is off (press %), or the target is off in the Snap popover, or the object being dragged is not selected.</td></tr>
<tr><td>Line weight changes when I scale</td><td>Switch off “scale stroke width” in the Selector's tool controls bar.</td></tr>
<tr><td>Fonts look different / Arabic is wrong</td><td>Install the Noto fonts, or convert text to paths for the final copy.</td></tr>
<tr><td>Traced letter has solid counters</td><td>Select the letter and its counters and press Ctrl+K; set the fill rule to Even-odd.</td></tr>
<tr><td>Squares print too small</td><td>Print at Actual size (100%), not Fit to page.</td></tr>
<tr><td>Interpolate is greyed out</td><td>Select exactly two paths (not groups, rectangles or circles; convert with Ctrl+Shift+C).</td></tr>
<tr><td>I applied an extension and nothing appears</td><td>It is drawn in the middle of the <b>page</b> (or centred on the selected object), in the current layer. Press 5 (fit page) to look at the page. If still nothing, open <code>%TEMP%\\manuscript_extensions.log</code> (Win+R, type <code>%TEMP%</code>) and the Inkscape extension error log (Edit &gt; Preferences &gt; System &gt; <i>Open extension errors log</i>). The first lists every run and any error.</td></tr>
<tr><td>No Extensions &gt; Manuscript menu</td><td>All the files from the toolkit's <code>extensions</code> folder (15 <code>.inx</code> and 19 <code>.py</code>) must sit directly in the User extensions folder (Edit &gt; Preferences &gt; System), not in a sub-folder; delete the older <code>manuscript_*</code> files first and restart Inkscape. If the dialog opens but nothing is drawn, an error window lists the cause: copy all the files again, including the four shared helpers (<code>manuscript_common.py</code>, <code>_pen.py</code>, <code>_pieces.py</code>, <code>_keys.py</code>).</td></tr>
<tr><td>An extension dialog is too tall for my screen; Apply is off-screen</td><td>Update to the toolkit version with tabbed dialogs (copy every file in <code>extensions\\</code>). Meanwhile press <kbd>Tab</kbd> until Apply is highlighted and press <kbd>Space</kbd>.</td></tr>
<tr><td>Live preview and Apply draw nothing</td><td>Most often some files are old: copy <b>all</b> of <code>extensions\\</code> again (or run <code>py update.py --install-only</code> in the unzipped toolkit). If a window shows <i>unrecognized arguments: --tab</i> that is the cause. If it still fails, open <code>%TEMP%\\manuscript_extensions.log</code>: a current install writes a line ending <i>start (tabs-2026-11-28)</i> for every Apply or preview; no line means the old files are still in use. Send that file and <code>%APPDATA%\\inkscape\\extension-errors.log</code>.</td></tr>
<tr><td>I changed the wrong thing</td><td>Ctrl+Z; check Edit &gt; Undo History.</td></tr></table>''')

    A(f'''<h2>17 Manuscript extensions: type the numbers, get the shape</h2>
<p>Instead of hunting for a symbol, an <b>extension</b> asks you for the numbers and draws the result. The toolkit's <code>extensions\\</code> folder holds <b>fifteen</b>, which appear under {M("Extensions > Manuscript")} (three at the top, seven in <i>Geometry</i>, five in <i>Cells and Teaching</i>). They replaced about 280 symbols; the symbol library is now only the glyph outlines.</p>
<h3>17.1 Install (Windows, once)</h3>
<ol class="steps"><li>In Inkscape open {M("Edit > Preferences > System")} and read the <b>User extensions</b> line, then close Inkscape. On most Windows PCs it is <code>C:\\Users\\&lt;you&gt;\\AppData\\Roaming\\inkscape\\extensions</code>. The <i>Open</i> button beside it opens the folder.</li>
<li><b>Delete every old <code>manuscript_*</code> file</b> in that folder (earlier versions of this toolkit installed nine), then copy <b>all the files</b> from the toolkit's <code>extensions\\</code> folder (15 <code>.inx</code>, 19 <code>.py</code>) directly into it, not into a sub-folder.</li>
<li><b>Shortcut:</b> close Inkscape, open Command Prompt in the unzipped toolkit folder and run <code>py update.py --install-only</code> (macOS and Linux: <code>python3 update.py --install-only</code>). It finds the right folder, does the two steps above and checks that all 34 files arrived; <code>--dry-run</code> only shows what it would do. Always replace <b>every</b> file together: a new <code>.inx</code> with an old <code>.py</code> makes Apply and Live preview fail.</li>
<li>Also replace the symbol libraries: delete the old <code>manuscript_*.svg</code> files from <code>%APPDATA%\\inkscape\\symbols\\</code> and copy in <code>manuscript_glyphs.svg</code>.</li>
<li>Start Inkscape. The <b>Manuscript</b> submenu is under the Extensions menu. If it is missing, the files are in the wrong place or one is missing.</li></ol>
<h3>17.2 Use</h3>
<ul><li>Optionally select an object first: the new shape is centred on it. With nothing selected it goes in the middle of the page. It lands in the current layer (or at the top level if that layer is hidden or locked), so look at the page, not the screen centre.</li>
<li><b>The dialogs do not scroll or resize</b>, so their options are grouped in <b>tabs</b> along the top (for example Shape, Metatron, Rings, Spirals, Look). Click a tab to see more options; the values on every tab are used when you press Apply. If a dialog is still taller than your screen, press {K("Tab")} until <b>Apply</b> is highlighted and press {K("Space")}.</li>
<li>Choose the extension, fill in the dialog, tick <b>Live preview</b> to watch the result, then press <b>Apply</b> and <b>Close</b>. Undo ({K("Ctrl+Z")}) removes it. To change a result, undo and apply again with other numbers.</li>
<li>Lengths can be in, mm, px or <b>cells</b> (1 cell = 11/36 in, the template square). Angles are always <b>counter-clockwise from horizontal</b> as you see them: 0 right, 90 up.</li>
<li>Each drawing is one group; its parts (outline, divisions, circles, labels) are separate paths, so you can restyle or delete one family of lines.</li></ul>
<h3>17.3 Manuscript (top level)</h3>
<table><tr><th style="width:24%">Extension</th><th>What it asks, what it draws</th></tr>
<tr><td><b>Angle Line…</b></td><td>Angle, length and unit, Start or Centre anchor, <b>line style</b> (solid, dashed, dash-dot), <b>Bend</b> (0 = straight; 90 = quarter-turn arc; 270 = the curved stroke arrow), stroke, and arrowheads at the <b>end and/or the start</b> (both = dimension line). With no arrowheads the result is one plain path.</td></tr>
<tr><td><b>Divide Shape…</b></td><td>Sides (3 triangle, 4 square, 5, 6 …) and side length. Divide by <i>equal-angle rays</i>, <i>equal-area strips</i>, <i>N × N small triangles</i> (triangle), <i>nested polygons</i> through the side midpoints, <i>all diagonals</i>, centre to corners or symmetry axes. <b>Star step k</b> draws the star polygon {{n/k}}: 5 sides + step 2 is the pentagram, 7 + 3 the heptagram. Optional incircle, circumcircle, centre dot.</td></tr>
<tr><td><b>Tree of Life…</b></td><td>The whole Tree (Kircher / Golden Dawn layout, Pillar of Mercy on the right: 10 sephiroth, Daath, 22 paths), one sephirah or one path disc, at any size. Labels are text: #, numbers, Hebrew or transliterated names; path discs show Hebrew letters, path numbers 11-32 or #.</td></tr></table>
<h3>17.4 Manuscript &gt; Geometry</h3>
<table><tr><th style="width:24%">Extension</th><th>What it draws</th></tr>
<tr><td><b>Triangle Constructions…</b></td><td>Equilateral, scalene, 3-4-5, 30-60-90, 45-45-90 or golden triangle by base length. Divide it in halves (median or equal-area line), a fan of N parts, N equal-<i>area</i> strips (cuts at height × √(k/N)), N × N small triangles or three parts from the centroid. Add medians, altitudes (with right-angle marks), angle bisectors, perpendicular bisectors, incircle, circumcircle, medial triangle, Euler line and A, B, C labels.</td></tr>
<tr><td><b>Rectangles, Golden and Root…</b></td><td>Golden, square, 3:2, 4:3, 16:9, 1:2, root 2/3/5 or any ratio, landscape or portrait. Outline, grid, cross, diagonals, rule of thirds, diamond, nested midpoint rectangles, circles, diagonal + perpendicular, removed squares, <b>golden spiral</b>, Fibonacci squares, compass construction, root series.</td></tr>
<tr><td><b>Circle Divisions…</b></td><td>N equal sectors; N equal-width or equal-<i>area</i> rings; polar grid; axes with ticks; 360° and 180° protractors; clock face.</td></tr>
<tr><td><b>Sacred Geometry…</b></td><td>Seed, Flower and Fruit of Life, Metatron's cube, vesica piscis (+ triangle or rhombus), N circles in a ring, circle lattice, Islamic star rosette, star-and-cross patch, and <b>Metatron rings</b> (the Metatron's-cube circles continued outward: a middle circle, six touching, then on along the six axes, 6 layers by default (set it to 9 or any number), with a linking ring for every layer and optional <i>Spiral lines</i> (from each outermost circle one layer in and one arm round, clockwise, counter-clockwise or both, straight or smooth, to the middle); circles, rings and spokes sit in separate groups so each layer can be recoloured).</td></tr>
<tr><td><b>Pattern Grids…</b></td><td>Triangular lines or dots, square dots, honeycomb, isometric cube grid (hidden edges dashed), polar grid, one- and two-point perspective.</td></tr>
<tr><td><b>Page Canon and Villard…</b></td><td>Van de Graaf / Tschichold canon (spread, diagonals, 9 × 9 grid, text block, margins) and the Villard division into N parts.</td></tr>
<tr><td><b>Marks…</b></td><td>Right-angle mark, equal ticks, parallel chevrons, centre point and line, construction line, bracket, brace, leader with label, dimension line, dot, ring, plus, cross, focus, golden-section line. Placed with its anchor at the point you chose.</td></tr></table>
<h3>17.5 Manuscript &gt; Cells and Teaching</h3>
<table><tr><th style="width:24%">Extension</th><th>What it draws</th></tr>
<tr><td><b>Cell Grid…</b></td><td>Plain cells; <i>writing</i> cells (the template look); <i>tracing</i> cells (dashed); Hebrew vowel cells; wide Arabic vowel cells; the fine quarter-cell drawing grid. Rows, columns, squares per cell, <b>tall rows</b> (3 squares, baseline at 2/3), padding guides.</td></tr>
<tr><td><b>Cell Text…</b></td><td>Type or paste text; every character goes in its own cell as editable text. See 17.6.</td></tr>
<tr><td><b>Teaching Piece…</b></td><td>Stroke-order marker, letter model, checkbox, 3 stars, smileys, 1-5 scale, teacher note box, lesson header, dictation lines, matching column, direction marker, rubric cell or row, stamp circle.</td></tr>
<tr><td><b>Ornaments…</b></td><td>Initial box, illuminated frame, corner flourish (flip H / V), fleuron, divider, margin vine, any size.</td></tr>
<tr><td><b>Letter Keyboard…</b></td><td>An on-screen keyboard window. See 17.6.</td></tr></table>
<h3>17.6 Typing Hebrew, Greek and Arabic into cells</h3>
<p><b>Cell Text</b> takes the text you type or paste. Besides the letters-per-cell layout it can put <b>one word per box</b> (Arabic stays joined) or show an Arabic letter in its <b>four forms</b> (isolated, final, medial, initial in four cells); it offers writing, tracing or plain cells, 1 to 12 squares per cell (use 2-4 for numerals), tall cells, padding guides, faint tracing letters and a romanisation label under each letter. The default font <i>auto</i> chooses Noto Serif Hebrew / Noto Naskh Arabic if they are installed, otherwise David, Times New Roman, Arial or Segoe UI.</p>
<p><b>Type with Latin keys</b> (a setting inside Cell Text and a box in the keyboard): write <code>shalom</code> and get שלום; <code>philosophia</code> gives φιλοσοφια; <code>salAm</code> gives سَلام.</p>
<table><tr><th style="width:14%">Script</th><th>Keys</th></tr>
<tr><td>Hebrew (SBL style)</td><td><code>sh</code> ש, <code>ts</code>/<code>tz</code> צ, <code>ch</code> ח, <code>kh</code> כ, <code>th</code> ת, <code>ph</code> פ, <code>'</code> א, <code>`</code> ע; capitals <code>H T S E A K C</code> give ח ט צ ע א ק כ exactly. Inside a word <code>a e</code> are left out, <code>o u</code> become ו and <code>i</code> becomes י; a vowel that starts a word becomes א. Final forms ך ם ן ף ץ are chosen at the end of a word. It writes the consonant skeleton: add points with the keyboard.</td></tr>
<tr><td>Greek</td><td><code>a b g d e z h</code>(η) <code>th i k l m n x o p r s t u ph ch ps w</code>(ω); a capital letter gives a capital; a final s becomes ς.</td></tr>
<tr><td>Arabic (Buckwalter style; case matters)</td><td><code>A</code> ا, <code>b t v</code>(ث) <code>j H x</code>(خ) <code>d *</code>(ذ) <code>r z s $</code>(ش) <code>S D T Z E</code>(ع) <code>g f q k l m n h w y</code>, <code>'</code> ء, <code>p</code> ة; <code>a i u</code> = fatha, kasra, damma; <code>F N K</code> tanwin; <code>~</code> shadda; <code>o</code> sukun; <code>sh kh th dh gh aa</code> also work.</td></tr></table>
{preview_img("keyboard_window.png", "The Letter Keyboard with its live preview: Hebrew with points, Greek, and an Arabic word box (screenshots of the window).")}
<p><b>Letter Keyboard…</b> opens a window with tabs for Hebrew (letters, final forms, nikud points, punctuation), Greek (lower, upper, accented letters, accent marks, archaic signs), Arabic (letters, hamza forms, Persian and Urdu, harakat, digits), Cyrillic, Latin diacritics and numeral signs. Click keys to fill the text box (marks go after the letter they belong to); use Space, New row, Backspace and Clear, or the <i>Type with Latin keys</i> row; choose the layout, style, cells per row, font, right-to-left and so on; press <b>Insert into drawing</b>. Under the text box is a <b>live preview</b> that draws the practice cells and letters the way <i>Insert</i> will place them (cell size, cells per row, tall cells and guides, right-to-left order, font and letter size, points and harakat on their letters, Arabic joined in <i>One word per box</i>); it follows every key and option, shrinks to fit the pane, scrolls if the text is long, and grows when you enlarge the window. (Inkscape's own live preview checkbox is not available to a window like this, so it draws its own; the fonts are the ones installed on your computer.) Inkscape waits while the window is open, so look for it in the taskbar if it opens behind Inkscape, and press Cancel to leave the drawing unchanged. If the window cannot start on your computer an error message says so and you can use Cell Text instead.</p>
<h3>17.7 Which symbol became which extension</h3>
<table><tr><th style="width:36%">Old symbols</th><th>Now</th></tr>
<tr><td>Writing, tracing, tall and word cells; vowel cells; drawing grids; alphabet cell</td><td>Cell Grid</td></tr>
<tr><td>Numeral cells (all systems and widths), transliteration cells, Arabic 4-form strips and letter cell</td><td>Cell Text (squares per cell; Arabic letter forms layout; romanisation label)</td></tr>
<tr><td>Numeral marks (keraia, geresh, titlo …)</td><td>Letter Keyboard, Numerals tab</td></tr>
<tr><td>Stroke markers, arrows, letter model, checkbox, stars, smileys, scale, note boxes, header, dictation, matching, rubric, stamp, direction marker</td><td>Teaching Piece and Angle Line</td></tr>
<tr><td>Initial boxes, illuminated frames, dividers, vines</td><td>Ornaments (corner flourish and fleuron also stay as symbols)</td></tr>
<tr><td>All lines, arrows and the dimension line, polygons, stars, triangles, squares, rectangles, circles, golden and root rectangles, spirals, canons, Villard, sacred geometry, grids, marks, points</td><td>Angle Line, Divide Shape and the seven Geometry extensions</td></tr>
<tr><td>Tree of Life, sephirah circle, path disc</td><td>Tree of Life</td></tr></table>
<div class="note"><b>Honest limits.</b> One extension run draws one construction (for example a rectangle with a grid <i>or</i> its diagonals): run it twice to combine. The Islamic pattern is a rosette generator, not a full tiling. Live preview and Apply have been tested with the real Inkscape 1.4 command line and by hand on Windows for the earlier four extensions; the newer ones have been tested with Inkscape 1.4 on Linux. The keyboard window opens and works on Windows (reported on 1.4.4); its live preview was added afterwards and tested on Linux, and needs PangoCairo and pycairo from Inkscape's own Python: if they are missing a note replaces the preview and Insert still works.</div>''')

    A('<h2 class="newpage">Appendix A: Extension examples</h2>')
    A('<p class="small">Every picture below is real output of the extension named in it (rendered by Inkscape from the extension, not drawn separately). Open the extension, type the same numbers and you get the same drawing.</p>')
    A(preview_img("extensions_sheet_geometry.png", "Manuscript and Manuscript > Geometry: Angle Line (arrows, bend, dash-dot), Divide Shape (N × N, nested, star, diagonals), Tree of Life, Triangle, Rectangle, Circle, Sacred Geometry, Pattern Grids, Page Canon, Marks."))
    A(preview_img("metatron_rings_preview.png", "Sacred Geometry > Metatron rings: 9 circles per arm (the default is now 6; a ring through the centres of each layer) and a variant (8 arms x 6, rings tangent outside, spokes)."))
    A(preview_img("metatron_spirals_preview.png", "Metatron rings with Spiral lines: the default 6 x 6 with clockwise spirals, and both directions with smooth curves."))
    A(preview_img("extensions_sheet_cells.png", "Manuscript > Cells and Teaching: Cell Grid kinds, Cell Text (Hebrew, Latin-key typing, Greek, Arabic forms and words, numerals), Teaching Piece, Ornaments."))

    A('<h2>Appendix B: Reference tables and practice</h2>')
    A(f'''<h3>Equal-area cut positions</h3>
<p>For a triangle cut by lines parallel to its base into n parts of equal area, the cuts lie at these fractions of the height measured from the apex (or, for a circle, these fractions of the radius):</p>
<table><tr><th style="width:10%">n</th><th>cut positions √(k/n), k = 1 … n−1</th></tr>{tables()}</table>
<h3>Star tool settings for star polygons {{n/k}} (outline)</h3>
<table><tr><th>Star</th><th>Corners</th><th>Spoke ratio</th></tr>{star_rows()}</table>
<h3>Practice (about 30 minutes)</h3>
<ol class="steps"><li>Run Divide Shape (3 sides, <i>N × N small triangles</i>, 3) and recolour its nine small triangles.</li>
<li>Draw the pentagram with Divide Shape: 5 sides, <i>Nothing</i>, star step 2. Then try 7 sides with step 3.</li>
<li>Make ten arrows around a point: Angle Line, anchor Start, arrow on, angles 0, 36, 72 … 324.</li>
<li>Make a Hebrew number: Cell Text with <i>Squares per cell</i> 2, text <code>ה׳תשפ״ו</code>, right to left.</li>
<li>Type shalom with Latin keys in Cell Text, switch on <i>Tracing</i> and <i>Faint tracing letters</i> and print a worksheet.</li>
<li>Open Letter Keyboard, click ב ר א שׁ, press Insert, then edit one letter with the Text tool.</li>
<li>Make your own symbol library with three pieces and find it in the Symbols dropdown after a restart.</li>
<li>Scan a letter, trace it, keep its counter, and put it in a library.</li></ol>''')
    return "\n".join(h)


def build_pdf(out_pdf: Path):
    html = f"<!doctype html><html><head><meta charset='utf-8'><title>Inkscape tutorial</title><style>{CSS}</style></head><body>{body_html()}</body></html>"
    tmp = Path(tempfile.mkdtemp())
    hp = tmp / "tutorial.html"
    hp.write_text(html, encoding="utf-8")
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", hp.as_uri()], check=True, capture_output=True, timeout=180)
    (HERE / "tutorial_debug.html").write_text(html, encoding="utf-8") if "--debug" in sys.argv else None
    return out_pdf


if __name__ == "__main__":
    out = Path([a for a in sys.argv[1:] if not a.startswith("--")][0]) if [a for a in sys.argv[1:] if not a.startswith("--")] else HERE / "inkscape_tutorial.pdf"
    build_pdf(out)
    print(out, out.stat().st_size)
