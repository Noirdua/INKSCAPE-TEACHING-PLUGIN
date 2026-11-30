#!/usr/bin/env python3
"""Extensions > Manuscript > Geometry > Pattern Grids...

Guide grids other than the plain square grid (use Cell Grid for that):

  triangular lines | triangular dots | square dots | honeycomb (hexagons) |
  isometric cube (hidden edges optional) | polar grid | one-point perspective |
  two-point perspective

The cell size defaults to one manuscript cell (11/36 in).
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect, clock

SQ3 = math.sqrt(3)


def clip_seg(p, q, w, h):
    """Clip segment pq to the rectangle (0,0)-(w,h) (Liang-Barsky); None if outside."""
    x0, y0 = p
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x0), (dx, w - x0), (-dy, y0), (dy, h - y0)):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
        else:
            t = qq / pp
            if pp < 0:
                if t > t1:
                    return None
                t0 = max(t0, t)
            else:
                if t < t0:
                    return None
                t1 = min(t1, t)
    return ((x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy))


def line_family(w, h, theta_deg, spacing):
    """Parallel lines at angle theta (measured from the x axis, y down), spaced
    ``spacing`` apart, clipped to the w x h rectangle."""
    th = math.radians(theta_deg)
    t = (math.cos(th), math.sin(th))
    n = (-math.sin(th), math.cos(th))
    proj = [n[0] * x + n[1] * y for x, y in ((0, 0), (w, 0), (w, h), (0, h))]
    k0, k1 = int(math.floor(min(proj) / spacing)), int(math.ceil(max(proj) / spacing))
    L = math.hypot(w, h) * 2
    out = []
    for k in range(k0, k1 + 1):
        p0 = (n[0] * k * spacing, n[1] * k * spacing)
        seg = clip_seg((p0[0] - t[0] * L, p0[1] - t[1] * L), (p0[0] + t[0] * L, p0[1] + t[1] * L), w, h)
        if seg and math.dist(*seg) > 1e-6:
            out.append(seg)
    return out


class PatternGrid(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="tri_lines")
        pars.add_argument("--cols", type=int, default=8)
        pars.add_argument("--rows", type=int, default=6)
        pars.add_argument("--cell", type=float, default=1.0)
        pars.add_argument("--unit", default="cells")
        pars.add_argument("--parts", type=int, default=12)
        pars.add_argument("--hidden", type=inkex.Boolean, default=True)
        pars.add_argument("--border", type=inkex.Boolean, default=True)
        self.add_style_arguments(pars)

    def draw(self):
        o = self.options
        s = mc.to_user(self.svg, o.cell, o.unit)
        cols, rows = max(1, min(80, o.cols)), max(1, min(80, o.rows))
        k = o.kind
        W, H = cols * s, rows * s
        pen = self.make_pen(ref=max(W, H))
        n = max(2, o.parts)

        if k == "tri_lines":
            d = s * SQ3 / 2
            H = rows * d
            W = cols * s
            for th in (0, 60, 120):
                pen.lines(line_family(W, H, th, d), "thin")
            if o.border:
                pen.poly([(0, 0), (W, 0), (W, H), (0, H)], "main")
        elif k in ("tri_dots", "square_dots"):
            d = s * SQ3 / 2 if k == "tri_dots" else s
            for j in range(rows + 1):
                off = (s / 2) if (k == "tri_dots" and j % 2) else 0
                for i in range(cols + (0 if off else 1)):
                    pen.dot((off + i * s, j * d), r=max(pen.lw * 1.2, s * 0.045), kind="thin")
        elif k == "honeycomb":
            a = s / 2                                   # hexagon side; cell = hexagon width
            for i in range(cols):
                for j in range(rows):
                    cx = 1.5 * a * i
                    cy = SQ3 * a * j + (SQ3 * a / 2 if i % 2 else 0)
                    pen.poly([(cx + a * math.cos(math.radians(60 * q)), cy + a * math.sin(math.radians(60 * q)))
                              for q in range(6)], "thin")
        elif k == "iso_cube":
            a = s * max(1, min(rows, cols))
            c = (0.0, 0.0)
            V = [clock(c, a, 60 * q) for q in range(6)]
            pen.poly(V, "main")
            pen.lines([(c, V[1]), (c, V[3]), (c, V[5])], "main")
            if o.hidden:
                pen.lines([(c, V[0]), (c, V[2]), (c, V[4])], "dash")
        elif k == "polar":
            R = max(1, rows) * s
            for i in range(n):
                pen.line((0, 0), clock((0, 0), R, 360.0 * i / n), "thin")
            for j in range(1, rows + 1):
                pen.circle((0, 0), j * s, "thin" if j < rows else "main")
            pen.dot((0, 0))
        elif k in ("persp1", "persp2"):
            hy = H * 0.45
            pen.poly([(0, 0), (W, 0), (W, H), (0, H)], "main")
            pen.line((-W * 0.05, hy), (W * 1.05, hy), "gold")
            vps = [(W / 2, hy)] if k == "persp1" else [(-W * 0.35, hy), (W * 1.35, hy)]
            for vp in vps:
                for i in range(n + 1):
                    for edge in ((i * W / n, 0), (i * W / n, H)):
                        seg = clip_seg(vp, edge, W, H)
                        if seg:
                            pen.line(seg[0], seg[1], "thin")
                for j in range(1, 6):
                    seg = clip_seg(vp, (W if vp[0] < W / 2 else 0, j * H / 6), W, H)
                    if seg:
                        pen.line(seg[0], seg[1], "help")
                pen.dot(vp, kind="gold")
        self.finish(pen, "Pattern grid - %s" % k)


if __name__ == "__main__":
    PatternGrid().run()
