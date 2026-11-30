#!/usr/bin/env python3
"""Extensions > Manuscript > Angle Line...

Draws ONE line (or arc) at an exact angle.

* Angle is in degrees, COUNTER-CLOCKWISE from horizontal as you see it:
  0 = pointing right, 90 = straight up, 180 = left, -90 (or 270) = down.
* Length is typed in inches, millimetres, pixels or manuscript cells
  (1 cell = 11/36 in).
* Anchor point = the line's Start or its Centre.  The anchor is the middle of
  whatever is selected, otherwise the middle of the page.
* Line style: solid, dashed (construction line) or dash-dot (centre line).
* Optional arrowheads at the end and/or the start (dimension line = both).
  Off by default: the result is then a single plain <path>.
* Optional BEND: a number of degrees (-360..360).  0 = straight.  Otherwise
  the line becomes a circular arc of that sweep joining the same two end
  points (positive bends to the left of travel).  90 = a quarter-turn curved
  arrow, 270 = the three-quarter curved stroke arrow.
"""
import math

import inkex
from inkex import Color
from inkex.transforms import Vector2d

import manuscript_common as mc


class AngleLine(mc.ManuscriptEffect):
    def add_arguments(self, pars):
        pars.add_argument("--angle", type=float, default=30.0)
        pars.add_argument("--length", type=float, default=1.0)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--origin", default="start")
        pars.add_argument("--stroke_width", type=float, default=1.0)
        pars.add_argument("--stroke_unit", default="px")
        pars.add_argument("--colour", type=mc.parse_colour, default=Color("#000000"))
        pars.add_argument("--dash", default="solid")
        pars.add_argument("--bend", type=float, default=0.0)
        pars.add_argument("--arrow", type=inkex.Boolean, default=False)
        pars.add_argument("--arrow_start", type=inkex.Boolean, default=False)
        pars.add_argument("--arrow_size", type=float, default=0.4)

    def draw(self):
        o = self.options
        svg = self.svg
        length = mc.to_user(svg, o.length, o.unit)
        width = mc.to_user(svg, o.stroke_width, o.stroke_unit)
        # Vector along the line; y is flipped inside direction() because SVG
        # y points down while the user's angle is counter-clockwise.
        d = mc.direction(o.angle)
        anchor = mc.anchor_point(self)
        if o.origin == "centre":
            p0 = anchor - d * (length / 2.0)
            p1 = anchor + d * (length / 2.0)
        else:
            p0 = anchor
            p1 = anchor + d * length

        bend = max(-360.0, min(360.0, o.bend))
        curved = abs(bend) > 0.5
        style = mc.stroke_style(o.colour, width)
        if o.dash == "dashed":
            style["stroke-dasharray"] = "%.3f,%.3f" % (width * 5, width * 3.5)
        elif o.dash == "dashdot":
            style["stroke-dasharray"] = "%.3f,%.3f,%.3f,%.3f" % (width * 11, width * 3, width * 1.8, width * 3)

        head = min(mc.to_user(svg, o.arrow_size, "cells"), length * 0.9)
        head_end, head_start = bool(o.arrow), bool(o.arrow_start)
        # unit tangent directions at the two ends (user-visible angles)
        d_end = mc.direction(o.angle - bend / 2.0) if curved else d
        d_start = mc.direction(o.angle + bend / 2.0) if curved else d

        a0, a1 = p0, p1
        if not curved:                      # straight: stop the shaft at the heads' bases
            if head_end:
                a1 = p1 - d * head
            if head_start:
                a0 = p0 + d * head

        path = inkex.PathElement()
        if curved:
            half = math.radians(abs(bend) / 2.0)
            radius = length / (2.0 * math.sin(half))
            large = 1 if abs(bend) > 180 else 0
            sweep = 1 if bend > 0 else 0
            path.set("d", "M %.4f,%.4f A %.4f,%.4f 0 %d %d %.4f,%.4f" % (
                a0.x, a0.y, radius, radius, large, sweep, a1.x, a1.y))
        else:
            path.set("d", mc.path_d([a0, a1]))
        path.style = style

        if not (head_end or head_start):
            mc.place(self, path, "Angle line %g deg" % o.angle)
            path.set("id", self.svg.get_unique_id("angle_line"))
            return

        grp = inkex.Group()
        grp.append(path)

        def tip(at, direction):
            """Filled arrowhead with its tip at ``at`` pointing along ``direction``."""
            base = at - direction * head
            nrm = Vector2d(-direction.y, direction.x)
            t = inkex.PathElement()
            t.set("d", mc.path_d([at, base + nrm * (head * 0.38), base - nrm * (head * 0.38)], close=True))
            t.style = mc.fill_style(o.colour)
            t.style["stroke"] = mc.colour_parts(o.colour)[0]
            t.style["stroke-width"] = "%.4f" % (width * 0.5)
            t.style["stroke-linejoin"] = "round"
            t.set("inkscape:label", "Arrowhead")
            return t

        if head_end:
            grp.append(tip(p1, d_end))
        if head_start:
            grp.append(tip(p0, d_start * -1))
        mc.place(self, grp, "Angle arrow %g deg" % o.angle)
        grp.set("id", self.svg.get_unique_id("angle_arrow"))


if __name__ == "__main__":
    AngleLine().run()
