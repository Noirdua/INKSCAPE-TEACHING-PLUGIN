#!/usr/bin/env python3
"""Extensions > Manuscript > Geometry > Circle Divisions...

A circle (sized by its DIAMETER) divided or marked in one of these ways:

  sectors N equal wedges           rings N concentric rings, equal width
  rings, equal AREA (radius*sqrt(k/N))
  polar grid (sectors + rings)     centre lines (dash-dot axes)
  protractor 360 or 180 degrees (tick step you choose, numbers optional)
  clock face (60 ticks, 12 hour marks, optional numbers)

Angles you type are counter-clockwise from horizontal (3 o'clock = 0).
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect, clock, lerp


class Circle(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="sectors")
        pars.add_argument("--size", type=float, default=2.0)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--parts", type=int, default=6)
        pars.add_argument("--rings", type=int, default=3)
        pars.add_argument("--start_angle", type=float, default=90.0)
        pars.add_argument("--tick_step", type=int, default=5)
        pars.add_argument("--labels", type=inkex.Boolean, default=False)
        self.add_style_arguments(pars)

    def draw(self):
        o = self.options
        R = mc.to_user(self.svg, o.size, o.unit) / 2.0
        pen = self.make_pen(ref=2 * R)
        c = (0.0, 0.0)
        n = max(1, o.parts)
        rings = max(1, o.rings)
        # user angle (ccw from horizontal) -> clock angle (0 = up, clockwise)
        start = 90.0 - o.start_angle
        k = o.kind

        if k in ("sectors", "polar"):
            for i in range(n):
                pen.line(c, clock(c, R, start + 360.0 * i / n), "thin")
            pen.dot(c)
        if k in ("rings", "polar"):
            for j in range(1, rings):
                pen.circle(c, R * j / rings, "thin" if k == "rings" else "help")
        if k == "rings_area":
            for j in range(1, rings):
                pen.circle(c, R * math.sqrt(j / float(rings)), "thin")
        if k == "axes":
            pen.lines([((-R * 1.1, 0), (R * 1.1, 0)), ((0, -R * 1.1), (0, R * 1.1))], "dashdot")
        if k == "protractor360":
            step = max(1, o.tick_step)
            pen.circle(c, R * 0.82, "thin")
            for a in range(0, 360, step):
                ln = 0.10 if a % 10 == 0 else (0.065 if a % 5 == 0 else 0.04)
                clk = 90.0 - a
                pen.line(clock(c, R, clk), clock(c, R * (1 - ln), clk), "tick")
            if o.labels:
                for a in range(0, 360, 30):
                    pen.text(clock(c, R * 0.72, 90.0 - a), str(a), size=pen.font * 0.9, kind="ink")
            pen.line((-R * 0.06, 0), (R * 0.06, 0), "thin")
            pen.line((0, -R * 0.06), (0, R * 0.06), "thin")
        if k == "protractor180":
            step = max(1, o.tick_step)
            pen.arc(c, R * 0.82, -90, 90, "thin")
            for a in range(0, 181, step):
                ln = 0.10 if a % 10 == 0 else (0.065 if a % 5 == 0 else 0.04)
                clk = 90.0 - a
                pen.line(clock(c, R, clk), clock(c, R * (1 - ln), clk), "tick")
            if o.labels:
                for a in range(0, 181, 30):
                    pen.text(clock(c, R * 0.72, 90.0 - a), str(a), size=pen.font * 0.9, kind="ink")
            pen.line((-R * 1.0, 0), (R * 1.0, 0), "thin")
            pen.dot(c)
        if k == "clock":
            for m in range(60):
                hour = m % 5 == 0
                pen.line(clock(c, R, m * 6), clock(c, R * (0.86 if hour else 0.93), m * 6), "ink" if hour else "tick")
            if o.labels:
                for h in range(1, 13):
                    pen.text(clock(c, R * 0.72, h * 30), str(h), size=pen.font * 1.1, kind="ink")
            pen.dot(c)
        # the circle itself (a half circle for the 180 protractor)
        if k == "protractor180":
            pen.arc(c, R, -90, 90, "main")
        else:
            pen.circle(c, R, "main")
        self.finish(pen, "Circle - %s" % k)


if __name__ == "__main__":
    Circle().run()
