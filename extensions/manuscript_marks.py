#!/usr/bin/env python3
"""Extensions > Manuscript > Geometry > Marks...

Small drawing marks, each placed at the middle of the selection / page and
turned to the angle you type (counter-clockwise from horizontal):

  right-angle mark | equal-length ticks (1-4) | parallel chevrons (1-4) |
  centre point | centre line (dash-dot) | construction line (dashed) |
  bracket | curly brace | leader line with a label |
  dimension line (arrows both ends, optional label) |
  points: dot, ring, plus, cross, focus (accent ring + dot)
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect


class Marks(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="right_angle")
        pars.add_argument("--size", type=float, default=0.3)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--count", type=int, default=1)
        pars.add_argument("--angle", type=float, default=0.0)
        pars.add_argument("--label", default="")
        self.add_style_arguments(pars)

    def draw(self):
        o = self.options
        L = mc.to_user(self.svg, o.size, o.unit)
        pen = self.make_pen(ref=L * 3)
        a = math.radians(o.angle)
        ux, uy = math.cos(a), -math.sin(a)         # along the mark (screen coords, y down)
        wx, wy = math.sin(a), math.cos(a)          # perpendicular, "down" when angle = 0

        def g(u, w):
            """local (u along, w across/down) -> screen point"""
            return (u * ux + w * wx, u * uy + w * wy)

        k = o.kind
        n = max(1, min(6, o.count))
        if k == "right_angle":
            pen.poly([g(L, 0), g(L, -L), g(0, -L)], "main", close=False)
        elif k == "equal":
            pen.line(g(-L, 0), g(L, 0), "thin")
            for i in range(n):
                u = (i - (n - 1) / 2.0) * L * 0.18
                pen.line(g(u, -L * 0.14), g(u, L * 0.14), "main")
        elif k == "parallel":
            pen.line(g(-L, 0), g(L, 0), "thin")
            for i in range(n):
                u = (i - (n - 1) / 2.0) * L * 0.2
                pen.poly([g(u - L * 0.08, -L * 0.14), g(u + L * 0.08, 0), g(u - L * 0.08, L * 0.14)], "main", close=False)
        elif k == "centre_point":
            pen.circle((0, 0), L * 0.25, "main")
            pen.lines([(g(-L * 0.5, 0), g(L * 0.5, 0)), (g(0, -L * 0.5), g(0, L * 0.5))], "thin")
            pen.dot((0, 0))
        elif k == "centre_line":
            pen.line(g(-L, 0), g(L, 0), "dashdot")
        elif k == "construction_line":
            pen.line(g(-L, 0), g(L, 0), "dash")
        elif k == "bracket":
            w = L * 0.25
            pen.poly([g(-w, -L / 2), g(0, -L / 2), g(0, L / 2), g(-w, L / 2)], "main", close=False)
        elif k == "brace":
            q = L * 0.1
            b = 0.0
            pts = [(b, -L / 2), (b - q, -L / 2 + q), (b - q, -q), (b - 2 * q, 0), (b - q, q), (b - q, L / 2 - q), (b, L / 2)]
            G = [g(*p) for p in pts]
            pen.arc_pts(G[0], G[1], q, 0, 0, "main")
            pen.line(G[1], G[2], "main")
            pen.arc_pts(G[2], G[3], q, 0, 1, "main")
            pen.arc_pts(G[3], G[4], q, 0, 1, "main")
            pen.line(G[4], G[5], "main")
            pen.arc_pts(G[5], G[6], q, 0, 0, "main")
        elif k == "leader":
            end = g(L, -L * 0.6)
            pen.line((0, 0), end, "main")
            pen.dot((0, 0))
            pen.text((end[0] + (L * 0.1 if ux >= 0 else -L * 0.1), end[1] - L * 0.05), o.label or "label",
                     size=L * 0.35, anchor="start" if ux >= 0 else "end")
        elif k == "dim":
            p0, p1 = g(-L, 0), g(L, 0)
            pen.line(p0, p1, "ink")
            pen.line(g(-L, -L * 0.12), g(-L, L * 0.12), "ink")
            pen.line(g(L, -L * 0.12), g(L, L * 0.12), "ink")
            clk = math.degrees(math.atan2(ux, -uy))
            pen.arrowhead(p1, clk, size=L * 0.2)
            pen.arrowhead(p0, clk + 180, size=L * 0.2)
            if o.label:
                pen.text(g(0, -L * 0.15), o.label, size=L * 0.3)
        elif k == "dot":
            pen.dot((0, 0), r=L * 0.15)
        elif k == "ring":
            pen.circle((0, 0), L * 0.3, "main")
        elif k == "plus":
            pen.lines([(g(-L * 0.4, 0), g(L * 0.4, 0)), (g(0, -L * 0.4), g(0, L * 0.4))], "main")
        elif k == "cross":
            pen.lines([(g(-L * 0.3, -L * 0.3), g(L * 0.3, L * 0.3)), (g(-L * 0.3, L * 0.3), g(L * 0.3, -L * 0.3))], "main")
        elif k == "focus":
            pen.circle((0, 0), L * 0.3, "gold")
            pen.dot((0, 0), r=L * 0.1, kind="gold")
        elif k == "golden":
            # a line of length 2*size cut at the golden section; "count" repeats the cut on the longer part
            phi = (1 + math.sqrt(5)) / 2.0
            a, b = -L, L
            pen.line(g(a, 0), g(b, 0), "main")
            for u0 in (a, b):
                pen.line(g(u0, -L * 0.08), g(u0, L * 0.08), "main")
            for _ in range(n):
                c = a + (b - a) / phi
                pen.line(g(c, -L * 0.12), g(c, L * 0.12), "gold")
                pen.dot(g(c, 0), r=L * 0.035, kind="gold")
                b = c
        self.finish(pen, "Mark - %s" % k, align="origin")


if __name__ == "__main__":
    Marks().run()
