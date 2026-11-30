#!/usr/bin/env python3
"""Extensions > Manuscript > Geometry > Rectangle, Golden & Root...

A rectangle (or square) in a chosen proportion, with one construction on it:

  Proportion  square 1:1, 3:2, 4:3, 16:9, 2:1, golden 1:1.618, root-2, root-3,
              root-5, or your own ratio.  "Size" is the LONG side.
  Constructions
     grid (columns x rows) | cross (quarters) | diagonals + centre |
     rule of thirds (with the four power points) | inscribed diamond |
     nested rectangles (join the midpoints, N times) | incircle + circumcircle |
     diagonal + perpendicular | squares cut away again and again |
     the golden/Fibonacci spiral | squares + spiral |
     golden rectangle by compass from a square | root rectangles 1 to 5 |
     Fibonacci squares 21 x 13
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect, PHI, dist, lerp

RATIOS = {"1": 1.0, "1.5": 1.5, "1.3333": 4 / 3.0, "1.7778": 16 / 9.0, "2": 2.0, "phi": PHI,
          "root2": math.sqrt(2), "root3": math.sqrt(3), "root5": math.sqrt(5)}


def rect_pts(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def spiral_squares(w, h, steps):
    """Cut squares from a w x h rectangle in the order left, top, right, bottom.
    Returns (squares [(x, y, side)], arcs [(radius, start, end)])."""
    x0, y0, x1, y1 = 0.0, 0.0, w, h
    squares, arcs = [], []
    for i in range(steps):
        d = i % 4
        if d == 0:
            s = y1 - y0
            squares.append((x0, y0, s))
            arcs.append((s, (x0, y1), (x0 + s, y0)))
            x0 += s
        elif d == 1:
            s = x1 - x0
            squares.append((x0, y0, s))
            arcs.append((s, (x0, y0), (x1, y0 + s)))
            y0 += s
        elif d == 2:
            s = y1 - y0
            squares.append((x1 - s, y0, s))
            arcs.append((s, (x1, y0), (x1 - s, y1)))
            x1 -= s
        else:
            s = x1 - x0
            squares.append((x0, y1 - s, s))
            arcs.append((s, (x1, y1), (x0, y1 - s)))
            y1 -= s
        if s < 1e-6:
            break
    return squares, arcs


class Rectangle(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--ratio", default="phi")
        pars.add_argument("--custom_ratio", type=float, default=1.25)
        pars.add_argument("--orientation", default="landscape")
        pars.add_argument("--size", type=float, default=3.0)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--construction", default="spiral")
        pars.add_argument("--cols", type=int, default=3)
        pars.add_argument("--rows", type=int, default=3)
        pars.add_argument("--steps", type=int, default=8)
        pars.add_argument("--labels", type=inkex.Boolean, default=False)
        self.add_style_arguments(pars)

    def draw(self):
        o = self.options
        long_side = mc.to_user(self.svg, o.size, o.unit)
        ratio = o.custom_ratio if o.ratio == "custom" else RATIOS.get(o.ratio, PHI)
        ratio = max(1.0, ratio)
        con = o.construction
        if con == "compass":                       # square -> golden rectangle
            ratio = PHI
        if con == "root_series":
            ratio = math.sqrt(5)
        if con == "fibonacci":
            ratio = 21 / 13.0
        W, H = long_side, long_side / ratio
        pen = self.make_pen(ref=long_side)
        steps = max(1, min(40, o.steps))
        cols, rows = max(1, o.cols), max(1, o.rows)

        def segs_grid(w, h, c, r):
            return ([((i * w / c, 0), (i * w / c, h)) for i in range(1, c)]
                    + [((0, j * h / r), (w, j * h / r)) for j in range(1, r)])

        if con == "grid":
            pen.lines(segs_grid(W, H, cols, rows))
        elif con == "cross":
            pen.lines(segs_grid(W, H, 2, 2))
        elif con == "diagonals":
            pen.lines([((0, 0), (W, H)), ((W, 0), (0, H))])
            pen.dot((W / 2, H / 2))
        elif con == "thirds":
            pen.lines(segs_grid(W, H, 3, 3))
            for i in (1, 2):
                for j in (1, 2):
                    pen.dot((i * W / 3, j * H / 3), kind="gold")
        elif con == "diamond":
            pen.poly([(W / 2, 0), (W, H / 2), (W / 2, H), (0, H / 2)], "thin")
        elif con == "nested":
            pts = rect_pts(0, 0, W, H)
            for i in range(steps):
                pts = [lerp(pts[k], pts[(k + 1) % 4], .5) for k in range(4)]
                pen.poly(pts, "thin" if i % 2 == 0 else "help")
        elif con == "circles":
            c = (W / 2, H / 2)
            pen.circle(c, min(W, H) / 2, "thin")
            pen.circle(c, math.hypot(W, H) / 2, "help")
            pen.lines([((0, 0), (W, H)), ((W, 0), (0, H))], "help")
        elif con == "diag_perp":
            A, B, C = (0, H), (W, 0), (W, H)          # diagonal from bottom-left to top-right
            D = (0, 0)
            pen.line(A, B, "thin")
            dx, dy = B[0] - A[0], B[1] - A[1]
            k = ((D[0] - A[0]) * dx + (D[1] - A[1]) * dy) / (dx * dx + dy * dy)
            F = (A[0] + k * dx, A[1] + k * dy)
            pen.line(D, F, "thin")
            pen.right_angle(F, (D[0] - F[0], D[1] - F[1]), (B[0] - F[0], B[1] - F[1]), W * 0.03)
        elif con in ("squares", "spiral", "squares_spiral"):
            sq, ar = spiral_squares(W, H, steps)
            if con in ("squares", "squares_spiral"):
                for (x, y, s) in sq:
                    pen.poly(rect_pts(x, y, s, s), "thin")
            if con in ("spiral", "squares_spiral"):
                for (r, p0, p1) in ar:
                    pen.arc_pts(p0, p1, r, 0, 1, "gold")
            if o.labels:
                for i, (x, y, s) in enumerate(sq):
                    pen.text((x + s / 2, y + s / 2 + s * 0.05), str(i + 1), size=min(pen.font, s * 0.4))
        elif con == "fibonacci":
            sc = H / 13.0
            sq, ar = spiral_squares(21 * sc, 13 * sc, 7)
            for (x, y, s) in sq:
                pen.poly(rect_pts(x, y, s, s), "thin")
            for (r, p0, p1) in ar:
                pen.arc_pts(p0, p1, r, 0, 1, "gold")
            for (x, y, s), lab in zip(sq, (13, 8, 5, 3, 2, 1, 1)):
                pen.text((x + s / 2, y + s / 2 + s * 0.12), str(lab), size=min(pen.font, s * 0.5))
        elif con == "compass":
            s = H                                      # the square is H x H
            m = (s / 2, s)
            rad = dist(m, (s, 0))
            E = (s / 2 + rad, s)
            pen.poly(rect_pts(0, 0, s, s), "thin")
            pen.line(m, (s, 0), "help")
            pen.arc(m, rad, math.degrees(math.atan2(s / 2, s)), 90, "thin")
            pen.line((s, s), E, "help")
            pen.poly([(s, 0), (E[0], 0), (E[0], s)], "thin", close=False)
            pen.dot(m)
            pen.dot(E, kind="gold")
        elif con == "root_series":
            u = H
            A = (0.0, u)
            for n in (1, 2, 3, 4, 5):
                w = math.sqrt(n) * u
                if n < 5:
                    pen.line(A, (w, 0), "help")
                    r = math.sqrt(n + 1) * u
                    pen.arc(A, r, math.degrees(math.atan2(w, u)), 90, "help")
                pen.poly(rect_pts(0, 0, w, u), "thin")
                if o.labels:
                    pen.text((w, -pen.font * 0.4), ("%.3f" % math.sqrt(n)).rstrip("0").rstrip("."), size=pen.font * 0.8)
            pen.dot(A)
        # outline on top
        pen.poly(rect_pts(0, 0, W, H), "main")
        if con == "compass":
            pen.poly(rect_pts(0, 0, H, H), "main")
        if o.labels and con in ("none", "grid", "cross", "diagonals", "thirds"):
            pen.text((W / 2, H + pen.font * 1.4), "1 : %.3f" % (W / H))
        self.finish(pen, "Rectangle 1:%.3f - %s" % (W / H, con), swap=(o.orientation == "portrait"))


if __name__ == "__main__":
    Rectangle().run()
