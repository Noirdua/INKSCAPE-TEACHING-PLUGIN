"""Shared drawing helpers for the Manuscript Practice teaching toolkit.

Everything is in px at 96 px/in. The template unit U = 11/36 in.
Colors, fonts and stroke weights follow make_template.py so the toolkit
matches front.svg and back.svg.
"""

from __future__ import annotations

import math

import make_template as mt

DPI = mt.DPI
PT = mt.PT
U = mt.PAGE_W / mt.UNITS_ACROSS  # 29.333 px = 11/36 in
fmt = mt.fmt
esc = mt.xml_escape

FONT_UI = mt.FONT_UI
FONT_SERIF = mt.FONT_LATIN
FONT_HEBREW = mt.FONT_HEBREW
FONT_ARABIC = mt.FONT_ARABIC

C_OUTER = mt.COLOR_BORDER_OUTER  # #5B6C82
C_BORDER = mt.COLOR_BORDER  # #6E7F94
C_HELPER = mt.COLOR_HELPER  # #A9B8C9
C_PAD = mt.COLOR_PADDING  # #B5C2CF
C_DRAW = mt.COLOR_DRAWING  # #D0D7DF
C_DRAW_EDGE = mt.COLOR_DRAWING_EDGE  # #C2CBD4
C_TITLE = mt.COLOR_TITLE  # #243140
C_SUB = mt.COLOR_SUB  # #4A5968
C_LABEL = mt.COLOR_LABEL  # #6A7A8A
C_RULE = mt.COLOR_RULE  # #7B8B9C
C_LETTER = mt.COLOR_LETTERS  # #1F2A36
C_FAINT = mt.COLOR_GRID_FAINT  # #D3DAE2
C_HEAD = mt.COLOR_HEAD_COL  # #EDF1F5
C_HEAD_GROUP = mt.COLOR_HEAD_GROUP  # #DCE3EB
C_TINT = mt.COLOR_TINT_ORDER  # #E8EEF5
C_PARCH = mt.COLOR_TINT_SPECIAL  # #F4ECDD
C_TRACE_FILL = "#E9EDF2"  # tracing glyph fill
C_TRACE_STROKE = "#9AA8B8"  # tracing glyph outline
C_GOLD = "#A88B5C"  # muted ornament accent

SW_OUTER = 0.85 * PT
SW_CELL = 0.55 * PT
SW_MID = 0.35 * PT
SW_PADG = 0.32 * PT
SW_BOX = 0.6 * PT
SW_RULE = 0.4 * PT
SW_GRID = 0.22 * PT
CELL_ATTR = ' class="ms-cell" data-cell="1"'
TALL_ROWS = 3          # squares tall for model/trace cells that must hold Arabic
TALL_BASE_U = 2.0      # baseline at the bottom of the middle square
PAD_DASH = f"{fmt(0.7 * PT)} {fmt(1.15 * PT)}"
TRACE_DASH = f"{fmt(1.6 * PT)} {fmt(1.2 * PT)}"
MID_DASH = f"{fmt(0.9 * PT)} {fmt(0.9 * PT)}"

PAGE_W, PAGE_H = mt.PAGE_W, mt.PAGE_H  # landscape letter
MARGIN = 0.4 * DPI  # print-safe margin for teaching pages


# ---------------------------------------------------------------------------
# Primitive elements (inline styles so pieces render standalone)
# ---------------------------------------------------------------------------


def st(**kw: object) -> str:
    return ";".join(f"{k.replace('_', '-')}:{v}" for k, v in kw.items() if v is not None)


def rect(x, y, w, h, *, fill="none", stroke=None, sw=None, dash=None, rx=None, opacity=None,
          extra="") -> str:
    rxa = f' rx="{fmt(rx)}"' if rx else ""
    return (
        f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"{rxa}{extra} '
        f'style="{st(fill=fill, stroke=stroke or "none", stroke_width=fmt(sw) if sw else None, stroke_dasharray=dash, opacity=opacity)}" />'
    )


def path(d, *, fill="none", stroke=None, sw=None, dash=None, cap="butt", join=None) -> str:
    return (
        f'<path d="{d}" style="{st(fill=fill, stroke=stroke or "none", stroke_width=fmt(sw) if sw else None, stroke_dasharray=dash, stroke_linecap=cap if stroke else None, stroke_linejoin=join)}" />'
    )


def line(x1, y1, x2, y2, *, stroke=C_RULE, sw=SW_RULE, dash=None, cap="butt") -> str:
    return path(f"M {fmt(x1)} {fmt(y1)} L {fmt(x2)} {fmt(y2)}", stroke=stroke, sw=sw, dash=dash, cap=cap)


def circle(cx, cy, r, *, fill="none", stroke=None, sw=None, dash=None) -> str:
    return (
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" '
        f'style="{st(fill=fill, stroke=stroke or "none", stroke_width=fmt(sw) if sw else None, stroke_dasharray=dash)}" />'
    )


def text(x, y, s, *, size=10.0, fill=C_SUB, anchor="start", weight="400", font=FONT_UI,
         spacing=None, rtl=False, raw=False) -> str:
    ls = f' letter-spacing="{fmt(spacing)}"' if spacing else ""
    d = ' direction="rtl" unicode-bidi="isolate"' if rtl else ""
    body = s if raw else esc(s)
    return (
        f'<text x="{fmt(x)}" y="{fmt(y)}" text-anchor="{anchor}" font-family="{font}" '
        f'font-size="{fmt(size)}" font-weight="{weight}" fill="{fill}"{ls}{d}>{body}</text>'
    )


def group(x, y, bits, *, gid=None, label=None) -> str:
    ida = f' id="{gid}"' if gid else ""
    lab = f' inkscape:label="{esc(label)}"' if label else ""
    inner = "\n      ".join(bits)
    return f'<g{ida}{lab} transform="translate({fmt(x)},{fmt(y)})">\n      {inner}\n    </g>'


# ---------------------------------------------------------------------------
# Writing and tracing cells
# ---------------------------------------------------------------------------


def cells_block(cols, rows=1, *, u=U, padded=True, kind="writing", merged=False,
                midlines=True):
    """Square cells with optional shared half-cell padding.

    kind: "writing" (solid, like the front page) or "tracing" (dashed, light).
    merged: one long body per row with faint separators (word cells).
    Returns (width, height, bits, bodies).
    """
    pad = 0.5 if padded else 0.0
    w = cols * u
    if padded:
        h = (rows * (1 + pad) + pad) * u
    else:
        h = rows * u
    bodies = []
    y = pad * u
    for _ in range(rows):
        bodies.append((y, y + u))
        y += u + pad * u
    bits: list[str] = []
    if kind == "writing":
        for y0, y1 in bodies:
            bits.append(rect(0, y0, w, y1 - y0, stroke=C_OUTER, sw=SW_OUTER, extra=CELL_ATTR))
        if cols > 1:
            segs = " ".join(
                f"M {fmt(i * u)} {fmt(y0)} V {fmt(y1)}" for y0, y1 in bodies for i in range(1, cols)
            )
            if merged:
                bits.append(path(segs, stroke=C_FAINT, sw=SW_MID, dash=MID_DASH))
            else:
                bits.append(path(segs, stroke=C_BORDER, sw=SW_CELL))
    else:  # tracing
        for y0, y1 in bodies:
            if merged:
                bits.append(rect(0, y0, w, y1 - y0, stroke=C_PAD, sw=SW_CELL, dash=TRACE_DASH, extra=CELL_ATTR))
            else:
                for i in range(cols):
                    bits.append(rect(i * u, y0, u, y1 - y0, stroke=C_PAD, sw=SW_CELL, dash=TRACE_DASH, extra=CELL_ATTR))
    if midlines:
        mid_color = C_HELPER if kind == "writing" else C_FAINT
        mdash = None if kind == "writing" else MID_DASH
        hsegs = " ".join(f"M 0 {fmt((y0 + y1) / 2)} H {fmt(w)}" for y0, y1 in bodies)
        bits.append(path(hsegs, stroke=mid_color, sw=SW_MID, dash=mdash))
        if not merged:
            vsegs = " ".join(
                f"M {fmt((i + 0.5) * u)} {fmt(y0)} V {fmt(y1)}" for y0, y1 in bodies for i in range(cols)
            )
            bits.append(path(vsegs, stroke=mid_color, sw=SW_MID, dash=mdash))
    if padded:
        ys = [bodies[0][0] - pad * u, bodies[-1][1] + pad * u]
        bits.append(
            path(" ".join(f"M 0 {fmt(yy)} H {fmt(w)}" for yy in ys), stroke=C_PAD, sw=SW_PADG, dash=PAD_DASH)
        )
    return w, h, bits, bodies



def tall_cells(cols, rows=TALL_ROWS, *, u=U, kind="writing", midlines=True, merged=True):
    """One container, `rows` squares tall (default 3) and `cols` wide.

    No outer padding. Horizontal grid lines divide the rows. The recommended
    baseline is the bottom of the middle row when rows==3 (2u from the top),
    which leaves one square for Arabic / Latin descenders and two for
    ascenders (alif, lam, kaf, lamed). Returns (w, h, bits, baseline).
    """
    w, h = cols * u, rows * u
    bits: list[str] = []
    if kind == "writing":
        bits.append(rect(0, 0, w, h, stroke=C_OUTER, sw=SW_OUTER, extra=CELL_ATTR))
        if rows > 1:
            bits.append(path(" ".join(f"M 0 {fmt(i * u)} H {fmt(w)}" for i in range(1, rows)),
                             stroke=C_BORDER, sw=SW_CELL))
        if cols > 1:
            segs = " ".join(f"M {fmt(i * u)} 0 V {fmt(h)}" for i in range(1, cols))
            if merged:
                bits.append(path(segs, stroke=C_FAINT, sw=SW_MID, dash=MID_DASH))
            else:
                bits.append(path(segs, stroke=C_BORDER, sw=SW_CELL))
    else:
        if merged or cols * rows == 1:
            bits.append(rect(0, 0, w, h, stroke=C_PAD, sw=SW_CELL, dash=TRACE_DASH, extra=CELL_ATTR))
            if rows > 1:
                bits.append(path(" ".join(f"M 0 {fmt(i * u)} H {fmt(w)}" for i in range(1, rows)),
                                 stroke=C_FAINT, sw=SW_MID, dash=MID_DASH))
            if cols > 1:
                bits.append(path(" ".join(f"M {fmt(i * u)} 0 V {fmt(h)}" for i in range(1, cols)),
                                 stroke=C_FAINT, sw=SW_MID, dash=MID_DASH))
        else:
            for r in range(rows):
                for i in range(cols):
                    bits.append(rect(i * u, r * u, u, u, stroke=C_PAD, sw=SW_CELL, dash=TRACE_DASH, extra=CELL_ATTR))
    if midlines:
        mid_color = C_HELPER if kind == "writing" else C_FAINT
        mdash = None if kind == "writing" else MID_DASH
        bits.append(path(" ".join(f"M 0 {fmt((i + 0.5) * u)} H {fmt(w)}" for i in range(rows)),
                         stroke=mid_color, sw=SW_MID, dash=mdash))
        if not merged:
            bits.append(path(" ".join(f"M {fmt((i + 0.5) * u)} 0 V {fmt(h)}" for i in range(cols)),
                             stroke=mid_color, sw=SW_MID, dash=mdash))
        elif cols == 1:
            bits.append(path(f"M {fmt(w / 2)} 0 V {fmt(h)}", stroke=mid_color, sw=SW_MID, dash=mdash))
    baseline = (rows - 1) * u if rows >= 2 else 0.9 * u
    return w, h, bits, baseline


def fine_grid(w, h, *, tile=U / 4, edge=True, ox=0.0, oy=0.0):
    segs = []
    n = int(math.floor((w - ox) / tile + 1e-6))
    for i in range(0, n + 1):
        x = ox + i * tile
        if 0 <= x <= w + 1e-6:
            segs.append(f"M {fmt(x)} 0 V {fmt(h)}")
    m = int(math.floor((h - oy) / tile + 1e-6))
    for j in range(0, m + 1):
        y = oy + j * tile
        if 0 <= y <= h + 1e-6:
            segs.append(f"M 0 {fmt(y)} H {fmt(w)}")
    bits = [path(" ".join(segs), stroke=C_DRAW, sw=SW_GRID)]
    if edge:
        bits.append(rect(0, 0, w, h, stroke=C_DRAW_EDGE, sw=0.25 * PT))
    return bits


# ---------------------------------------------------------------------------
# Teaching shapes (all drawn at origin)
# ---------------------------------------------------------------------------


def marker(n, *, r=0.32 * U, filled=False):
    """Numbered stroke-order circle. Size 2r x 2r."""
    fill = C_TITLE if filled else "#FFFFFF"
    tcol = "#FFFFFF" if filled else C_TITLE
    return [
        circle(r, r, r, fill=fill, stroke=C_TITLE, sw=0.6 * PT),
        text(r, r + r * 0.42, str(n), size=r * 1.15, fill=tcol, anchor="middle", weight="700"),
    ]


def arrowhead(x, y, angle, size=6.0, color=C_TITLE):
    a = angle
    p1 = (x, y)
    p2 = (x - size * math.cos(a) + size * 0.55 * math.sin(a), y - size * math.sin(a) - size * 0.55 * math.cos(a))
    p3 = (x - size * math.cos(a) - size * 0.55 * math.sin(a), y - size * math.sin(a) + size * 0.55 * math.cos(a))
    d = f"M {fmt(p1[0])} {fmt(p1[1])} L {fmt(p2[0])} {fmt(p2[1])} L {fmt(p3[0])} {fmt(p3[1])} Z"
    return path(d, fill=color)


def arrow_straight(length=2 * U, *, angle_deg=0.0, color=C_TITLE, sw=0.9 * PT, dashed=False):
    """Straight arrow inside a length x length box, centered."""
    a = math.radians(angle_deg)
    c = length / 2
    half = length / 2 - 4
    x0, y0 = c - half * math.cos(a), c - half * math.sin(a)
    x1, y1 = c + half * math.cos(a), c + half * math.sin(a)
    tip_back = 5.0
    xl, yl = x1 - tip_back * math.cos(a), y1 - tip_back * math.sin(a)
    return [
        line(x0, y0, xl, yl, stroke=color, sw=sw, dash=MID_DASH if dashed else None, cap="round"),
        arrowhead(x1, y1, a, size=7.0, color=color),
    ]


def arrow_curved(size=1.6 * U, *, clockwise=True, sweep_deg=270.0, start_deg=-90.0, color=C_TITLE,
                 sw=0.9 * PT):
    """Curved arc arrow in a size x size box."""
    c = size / 2
    r = size / 2 - 5
    a0 = math.radians(start_deg)
    s = math.radians(sweep_deg) * (1 if clockwise else -1)
    a1 = a0 + s
    # Stop the line a little before the tip so the head sits cleanly.
    back = 5.0 / r
    a1l = a1 - back * (1 if clockwise else -1)
    x0, y0 = c + r * math.cos(a0), c + r * math.sin(a0)
    x1, y1 = c + r * math.cos(a1l), c + r * math.sin(a1l)
    xt, yt = c + r * math.cos(a1), c + r * math.sin(a1)
    large = 1 if abs(sweep_deg) > 180 else 0
    sweep = 1 if clockwise else 0
    d = f"M {fmt(x0)} {fmt(y0)} A {fmt(r)} {fmt(r)} 0 {large} {sweep} {fmt(x1)} {fmt(y1)}"
    tangent = a1 + (math.pi / 2 if clockwise else -math.pi / 2)
    return [path(d, stroke=color, sw=sw, cap="round"), arrowhead(xt, yt, tangent, size=7.0, color=color)]


def star(cx, cy, r_out, *, fill="none", stroke=C_TITLE, sw=0.6 * PT):
    pts = []
    r_in = r_out * 0.45
    for k in range(10):
        r = r_out if k % 2 == 0 else r_in
        a = -math.pi / 2 + k * math.pi / 5
        pts.append(f"{fmt(cx + r * math.cos(a))} {fmt(cy + r * math.sin(a))}")
    return path("M " + " L ".join(pts) + " Z", fill=fill, stroke=stroke, sw=sw, join="round")


def stars3(*, size=U):
    r = size * 0.42
    return [star(size * (i + 0.5), size / 2, r) for i in range(3)]


def smiley(cx, cy, r, mood):
    bits = [circle(cx, cy, r, fill="#FFFFFF", stroke=C_TITLE, sw=0.6 * PT)]
    ex = r * 0.35
    ey = r * 0.3
    bits.append(circle(cx - ex, cy - ey, r * 0.09, fill=C_TITLE))
    bits.append(circle(cx + ex, cy - ey, r * 0.09, fill=C_TITLE))
    mx = r * 0.45
    my = r * 0.28
    if mood == "happy":
        d = f"M {fmt(cx - mx)} {fmt(cy + my * 0.6)} Q {fmt(cx)} {fmt(cy + my * 2.2)} {fmt(cx + mx)} {fmt(cy + my * 0.6)}"
    elif mood == "sad":
        d = f"M {fmt(cx - mx)} {fmt(cy + my * 1.9)} Q {fmt(cx)} {fmt(cy + my * 0.4)} {fmt(cx + mx)} {fmt(cy + my * 1.9)}"
    else:
        d = f"M {fmt(cx - mx)} {fmt(cy + my * 1.2)} H {fmt(cx + mx)}"
    bits.append(path(d, stroke=C_TITLE, sw=0.6 * PT, cap="round"))
    return bits


def smileys3(*, size=U):
    r = size * 0.4
    out = []
    for i, mood in enumerate(("happy", "neutral", "sad")):
        out += smiley(size * (i + 0.5), size / 2, r, mood)
    return out


def scale_1_to_5(*, size=U):
    r = size * 0.36
    out = []
    for i in range(5):
        cx = size * (i + 0.5)
        out.append(circle(cx, size / 2, r, fill="#FFFFFF", stroke=C_TITLE, sw=0.6 * PT))
        out.append(text(cx, size / 2 + r * 0.42, str(i + 1), size=r * 1.1, fill=C_TITLE, anchor="middle", weight="700"))
    return out


def checkbox(*, size=0.5 * U):
    return [rect(0, 0, size, size, fill="#FFFFFF", stroke=C_TITLE, sw=0.6 * PT, rx=1.5)]


def sector(cx, cy, r, frac):
    if frac <= 0:
        return ""
    if frac >= 1:
        return circle(cx, cy, r, fill=C_SUB)
    a0 = -math.pi / 2
    a1 = a0 + 2 * math.pi * frac
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    large = 1 if frac > 0.5 else 0
    d = f"M {fmt(cx)} {fmt(cy)} L {fmt(x0)} {fmt(y0)} A {fmt(r)} {fmt(r)} 0 {large} 1 {fmt(x1)} {fmt(y1)} Z"
    return path(d, fill=C_SUB)


def mastery_dot(cx, cy, r, frac=0.0):
    bits = [circle(cx, cy, r, fill="#FFFFFF", stroke=C_SUB, sw=0.5 * PT)]
    s = sector(cx, cy, r, frac)
    if s:
        bits.append(s)
    return bits


def ruled_lines(x, y, w, h, *, step=24.0, first=None, color=C_FAINT):
    ys = []
    yy = y + (first if first is not None else step)
    while yy <= y + h - 4:
        ys.append(yy)
        yy += step
    if not ys:
        return []
    return [path(" ".join(f"M {fmt(x)} {fmt(q)} H {fmt(x + w)}" for q in ys), stroke=color, sw=SW_RULE)]


def section_box(x, y, w, h, title, *, rules=True, step=24.0, note=None, band=18.0, fill="#FFFFFF"):
    bits = [
        rect(x, y, w, h, fill=fill, stroke=C_BORDER, sw=SW_BOX),
        rect(x, y, w, band, fill=C_HEAD, stroke=None),
        line(x, y + band, x + w, y + band, stroke=C_BORDER, sw=0.4 * PT),
        text(x + 7, y + band * 0.69, title.upper(), size=7.5 * PT, fill=C_TITLE, weight="700", spacing=0.8),
    ]
    if note:
        bits.append(text(x + w - 7, y + band * 0.69, note, size=7 * PT, fill=C_LABEL, anchor="end"))
    if rules:
        bits += ruled_lines(x + 8, y + band, w - 16, h - band, step=step)
    return bits


def header_bar(x, y, w, fields, *, h=1.5 * U):
    """fields: list of (label, weight)."""
    total = sum(wt for _, wt in fields)
    bits = [rect(x, y, w, h, fill="#FFFFFF", stroke=C_BORDER, sw=SW_BOX)]
    cx = x
    for i, (label, wt) in enumerate(fields):
        fw = w * wt / total
        if i:
            bits.append(line(cx, y, cx, y + h, stroke=C_BORDER, sw=0.4 * PT))
        bits.append(text(cx + 6, y + 11, label.upper(), size=6.3 * PT, fill=C_LABEL, weight="700", spacing=0.6))
        bits.append(line(cx + 6, y + h - 9, cx + fw - 6, y + h - 9, stroke=C_RULE, sw=0.4 * PT, dash=PAD_DASH))
        cx += fw
    return bits


def page_title(x, y, title, sub=None):
    bits = [text(x, y, title, size=13 * PT, fill=C_TITLE, weight="700")]
    if sub:
        bits.append(text(x, y + 14, sub, size=7.5 * PT, fill=C_LABEL))
    return bits


def footer_mark(w=PAGE_W, h=PAGE_H, label="Manuscript Practice toolkit"):
    return [text(w - MARGIN, h - MARGIN * 0.45, f"{label}  ·  unit 11/36 in", size=6 * PT, fill=C_LABEL, anchor="end")]


def direction_marker(rtl=True, *, w=3 * U, h=U):
    y = h / 2
    bits = []
    if rtl:
        bits.append(line(w - 6, y, 14, y, stroke=C_TITLE, sw=0.9 * PT, cap="round"))
        bits.append(arrowhead(7, y, math.pi, size=7.0))
        bits.append(text(w - 6, y - 5, "RTL", size=6.5 * PT, fill=C_TITLE, anchor="end", weight="700"))
    else:
        bits.append(line(6, y, w - 14, y, stroke=C_TITLE, sw=0.9 * PT, cap="round"))
        bits.append(arrowhead(w - 7, y, 0.0, size=7.0))
        bits.append(text(6, y - 5, "LTR", size=6.5 * PT, fill=C_TITLE, weight="700"))
    return bits


def stamp_circle(*, d=2.5 * U):
    r = d / 2
    return [
        circle(r, r, r - 1, fill="#FFFFFF", stroke=C_BORDER, sw=0.8 * PT),
        circle(r, r, r - 6, stroke=C_PAD, sw=0.5 * PT, dash=TRACE_DASH),
    ]


def dictation_line(width=14 * U, *, number=None, h=1.5 * U):
    """Handwriting line: dotted top, dashed mid, solid baseline, optional number."""
    x0 = 0.0
    bits = []
    if number is not None:
        bits += [f'<g transform="translate(0,{fmt(h * 0.5 - 0.32 * U)})">' + "".join(marker(number, r=0.32 * U)) + "</g>"]
        x0 = 0.9 * U
    top = h * 0.12
    base = h * 0.82
    mid = (top + base) / 2
    bits.append(line(x0, top, width, top, stroke=C_PAD, sw=SW_PADG, dash=PAD_DASH))
    bits.append(line(x0, mid, width, mid, stroke=C_HELPER, sw=SW_MID, dash=MID_DASH))
    bits.append(line(x0, base, width, base, stroke=C_OUTER, sw=0.7 * PT))
    return bits


def matching_column(rows=5, *, w=10 * U, row_h=1.5 * U):
    bits = []
    box = 1.1 * U
    for i in range(rows):
        y = i * row_h + (row_h - box) / 2
        cy = y + box / 2
        bits.append(rect(0, y, box, box, fill="#FFFFFF", stroke=C_BORDER, sw=SW_BOX))
        bits.append(circle(box + 8, cy, 2.6, fill=C_TITLE))
        bits.append(circle(w - 3.4 * U - 8, cy, 2.6, fill=C_TITLE))
        bits.append(line(w - 3.4 * U, cy + box * 0.35, w, cy + box * 0.35, stroke=C_RULE, sw=0.5 * PT))
    return bits


def rubric_cell(*, w=3 * U, h=1.5 * U, levels=0):
    bits = [rect(0, 0, w, h, fill="#FFFFFF", stroke=C_BORDER, sw=SW_BOX)]
    bits += ruled_lines(5, 0, w - 10, h, step=h / 3)
    return bits


def note_box(*, w=8 * U, h=4 * U, title="Teacher note"):
    return section_box(0, 0, w, h, title, step=0.75 * U, band=16.0, fill="#FFFDF8")


def word_cell(n, *, kind="writing", tall=False):
    if tall:
        w, h, bits, _ = tall_cells(n, kind=kind, merged=True)
        return w, h, bits
    w, h, bits, _ = cells_block(n, 1, padded=True, kind=kind, merged=True)
    return w, h, bits


# ---------------------------------------------------------------------------
# Ornaments
# ---------------------------------------------------------------------------


def corner_flourish(size=2 * U, *, color=C_BORDER, accent=C_GOLD):
    s = size / 2.0  # path drawn in a 2x2 box then scaled by s

    def p(x, y):
        return f"{fmt(x * s)} {fmt(y * s)}"

    sw = 0.7 * PT
    d_frame = f"M {p(0.12, 1.92)} L {p(0.12, 0.12)} L {p(1.92, 0.12)}"
    d_inner = f"M {p(0.32, 1.55)} L {p(0.32, 0.32)} L {p(1.55, 0.32)}"
    d_curl = (
        f"M {p(0.32, 0.32)} C {p(0.75, 0.32)} {p(0.95, 0.55)} {p(0.95, 0.9)} "
        f"C {p(0.95, 1.18)} {p(0.68, 1.28)} {p(0.52, 1.1)} "
        f"C {p(0.4, 0.96)} {p(0.5, 0.78)} {p(0.68, 0.84)}"
    )
    d_leaf1 = f"M {p(1.15, 0.32)} Q {p(1.3, 0.62)} {p(1.6, 0.56)} Q {p(1.42, 0.38)} {p(1.15, 0.32)} Z"
    d_leaf2 = f"M {p(0.32, 1.15)} Q {p(0.62, 1.3)} {p(0.56, 1.6)} Q {p(0.38, 1.42)} {p(0.32, 1.15)} Z"
    return [
        path(d_frame, stroke=color, sw=sw, cap="round", join="round"),
        path(d_inner, stroke=color, sw=0.45 * PT, cap="round", join="round"),
        path(d_curl, stroke=accent, sw=sw, cap="round"),
        path(d_leaf1, fill=C_PARCH, stroke=accent, sw=0.45 * PT),
        path(d_leaf2, fill=C_PARCH, stroke=accent, sw=0.45 * PT),
        circle(1.92 * s, 0.12 * s, 1.6, fill=color),
        circle(0.12 * s, 1.92 * s, 1.6, fill=color),
    ]


def flipped(bits, w, h, fx, fy):
    sx = -1 if fx else 1
    sy = -1 if fy else 1
    tx = w if fx else 0
    ty = h if fy else 0
    return [f'<g transform="translate({fmt(tx)},{fmt(ty)}) scale({sx},{sy})">' + "".join(bits) + "</g>"]


def initial_box(size=3 * U):
    inset = 0.15 * U
    return [
        rect(0, 0, size, size, fill=C_PARCH, stroke=C_OUTER, sw=SW_OUTER),
        rect(inset, inset, size - 2 * inset, size - 2 * inset, stroke=C_GOLD, sw=0.5 * PT),
        path(f"M {fmt(size / 2)} {fmt(inset)} V {fmt(size - inset)} M {fmt(inset)} {fmt(size / 2)} H {fmt(size - inset)}",
             stroke=C_FAINT, sw=SW_MID, dash=MID_DASH),
    ]


def illuminated_frame(size=4 * U):
    inset = 0.18 * U
    c = 1.1 * U
    bits = [
        rect(0, 0, size, size, fill=C_PARCH, stroke=C_OUTER, sw=SW_OUTER),
        rect(inset, inset, size - 2 * inset, size - 2 * inset, stroke=C_GOLD, sw=0.6 * PT),
    ]
    fl = corner_flourish(c)
    for fx, fy, ox, oy in ((0, 0, inset, inset), (1, 0, size - inset - c, inset),
                           (0, 1, inset, size - inset - c), (1, 1, size - inset - c, size - inset - c)):
        bits.append(f'<g transform="translate({fmt(ox)},{fmt(oy)})">' + "".join(flipped(fl, c, c, fx, fy)) + "</g>")
    m = 0.95 * U
    bits.append(rect(m, m, size - 2 * m, size - 2 * m, fill="#FFFFFF", stroke=C_PAD, sw=SW_CELL, dash=TRACE_DASH))
    return bits


def fleuron(size=U, *, color=C_GOLD):
    c = size / 2
    r = size * 0.38
    bits = []
    for k in range(4):
        a = k * math.pi / 2
        tipx, tipy = c + r * math.cos(a), c + r * math.sin(a)
        lx, ly = c + r * 0.5 * math.cos(a + 0.7), c + r * 0.5 * math.sin(a + 0.7)
        rx_, ry_ = c + r * 0.5 * math.cos(a - 0.7), c + r * 0.5 * math.sin(a - 0.7)
        d = f"M {fmt(c)} {fmt(c)} Q {fmt(lx)} {fmt(ly)} {fmt(tipx)} {fmt(tipy)} Q {fmt(rx_)} {fmt(ry_)} {fmt(c)} {fmt(c)} Z"
        bits.append(path(d, fill=C_PARCH, stroke=color, sw=0.45 * PT))
    bits.append(circle(c, c, size * 0.07, fill=color))
    return bits


def divider(width=14 * U, *, h=0.6 * U, color=C_BORDER):
    c = width / 2
    y = h / 2
    dm = 0.22 * U
    return [
        line(0, y, c - dm - 6, y, stroke=color, sw=0.5 * PT),
        line(c + dm + 6, y, width, y, stroke=color, sw=0.5 * PT),
        path(f"M {fmt(c)} {fmt(y - dm)} L {fmt(c + dm)} {fmt(y)} L {fmt(c)} {fmt(y + dm)} L {fmt(c - dm)} {fmt(y)} Z",
             fill=C_PARCH, stroke=C_GOLD, sw=0.5 * PT),
        circle(c - dm - 3, y, 1.4, fill=C_GOLD),
        circle(c + dm + 3, y, 1.4, fill=C_GOLD),
        circle(1.5, y, 1.5, fill=color),
        circle(width - 1.5, y, 1.5, fill=color),
    ]


def margin_vine(w=1.5 * U, h=8 * U, *, color=C_BORDER, accent=C_GOLD):
    c = w / 2
    amp = w * 0.22
    step = U
    n = int(h // step)
    d = f"M {fmt(c)} 0"
    for i in range(n):
        y0 = i * step
        sgn = 1 if i % 2 == 0 else -1
        d += f" C {fmt(c + sgn * amp)} {fmt(y0 + step * 0.33)} {fmt(c + sgn * amp)} {fmt(y0 + step * 0.66)} {fmt(c)} {fmt(y0 + step)}"
    bits = [path(d, stroke=color, sw=0.6 * PT, cap="round")]
    for i in range(n):
        y = i * step + step * 0.5
        sgn = 1 if i % 2 == 0 else -1
        bx = c + sgn * amp * 0.75
        tip = bx + sgn * w * 0.32
        ld = (f"M {fmt(bx)} {fmt(y)} Q {fmt((bx + tip) / 2)} {fmt(y - 4.5)} {fmt(tip)} {fmt(y - 1)} "
              f"Q {fmt((bx + tip) / 2)} {fmt(y + 3.5)} {fmt(bx)} {fmt(y)} Z")
        bits.append(path(ld, fill=C_PARCH, stroke=accent, sw=0.4 * PT))
    return bits


# ---------------------------------------------------------------------------
# Document wrapper
# ---------------------------------------------------------------------------


def svg_doc(*, w, h, title, desc, layers, template=None, grid_spacing=U, body_extra=""):
    """layers: list of (id, label, bits). template: (name, shortdesc, keywords)."""
    tinfo = ""
    if template:
        name, short, kw = template
        tinfo = (
            "  <inkscape:templateinfo>\n"
            f"    <inkscape:name>{esc(name)}</inkscape:name>\n"
            f"    <inkscape:shortdesc>{esc(short)}</inkscape:shortdesc>\n"
            f"    <inkscape:keywords>{esc(kw)}</inkscape:keywords>\n"
            "  </inkscape:templateinfo>\n"
        )
    layer_xml = []
    for layer in layers:
        lid, label, bits = layer[:3]
        hidden = ' style="display:none"' if len(layer) > 3 and layer[3] else ""
        inner = "\n    ".join(bits)
        layer_xml.append(
            f'  <g id="{lid}" inkscape:groupmode="layer" inkscape:label="{esc(label)}"{hidden}>\n    {inner}\n  </g>'
        )
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg
   width="{fmt(w / DPI)}in"
   height="{fmt(h / DPI)}in"
   viewBox="0 0 {fmt(w)} {fmt(h)}"
   version="1.1"
   xmlns="http://www.w3.org/2000/svg"
   xmlns:xlink="http://www.w3.org/1999/xlink"
   xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
   xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
{tinfo}  <sodipodi:namedview id="namedview" pagecolor="#ffffff" bordercolor="#666666"
     inkscape:document-units="in" units="in" showgrid="false"
     inkscape:snap-global="true" inkscape:snap-grids="true">
    <inkscape:grid id="grid-unit" type="xygrid" units="px" originx="0" originy="0"
       spacingx="{fmt(grid_spacing)}" spacingy="{fmt(grid_spacing / 2)}"
       visible="false" enabled="true" />
  </sodipodi:namedview>
{body_extra}{chr(10).join(layer_xml)}
</svg>
"""
