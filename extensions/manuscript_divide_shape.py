#!/usr/bin/env python3
"""Extensions > Manuscript > Divide Shape...

Draws a REGULAR polygon (3 sides = equilateral triangle, 4 = square,
5 = pentagon ...) with a flat bottom side, sized by its side length, and
optionally divides it:

  * Equal-angle rays from the centre   -- N equal wedges (3 rays on a
                                          triangle = three equal parts)
  * Equal-area strips parallel to the bottom side
                                       -- N strips of EQUAL AREA.  On a
                                          triangle the cut lines sit at
                                          height*sqrt(k/N) from the apex, so
                                          they are NOT evenly spaced.
  * Centre to every vertex             -- one wedge per side
  * Medians / symmetry axes            -- the lines through the centre that
                                          mirror the shape (on a triangle:
                                          the three medians, meeting at the
                                          centroid)

and optionally adds the inscribed circle (touches every side) and/or the
circumscribed circle (passes through every vertex).

The result is a group holding separate paths ("Outline", "Divisions",
circles), so each can be restyled or deleted on its own.
"""
import math

import inkex
from inkex import Color
from inkex.transforms import Vector2d

import manuscript_common as mc


# ------------------------------------------------------------- geometry ----
def ray_to_boundary(poly, centre, u):
    """Distance from ``centre`` along unit vector ``u`` to a convex polygon's
    boundary (the polygon surrounds ``centre``)."""
    best = None
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ex, ey = b.x - a.x, b.y - a.y
        den = u.x * ey - u.y * ex
        if abs(den) < 1e-12:
            continue
        # Solve centre + t*u = a + s*e
        t = ((a.x - centre.x) * ey - (a.y - centre.y) * ex) / den
        s = ((a.x - centre.x) * u.y - (a.y - centre.y) * u.x) / den
        if t > 1e-9 and -1e-9 <= s <= 1 + 1e-9:
            best = t if best is None else min(best, t)
    return best


def clip_above(poly, y):
    """Part of a convex polygon with y' <= y (the part ABOVE the horizontal
    line on screen).  Sutherland-Hodgman against one half-plane."""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        a_in, b_in = a.y <= y, b.y <= y
        if a_in:
            out.append(a)
        if a_in != b_in:
            t = (y - a.y) / (b.y - a.y)
            out.append(Vector2d(a.x + t * (b.x - a.x), y))
    return out


def area(poly):
    """Shoelace area of a polygon (absolute value)."""
    s = 0.0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        s += a.x * b.y - b.x * a.y
    return abs(s) / 2.0


def chord_at(poly, y):
    """Left and right x where horizontal line ``y`` crosses the polygon."""
    xs = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a.y - y) * (b.y - y) <= 0 and a.y != b.y:
            xs.append(a.x + (y - a.y) / (b.y - a.y) * (b.x - a.x))
    return min(xs), max(xs)


def equal_area_levels(poly, parts):
    """y values of the horizontal cuts that split the polygon into ``parts``
    strips of equal area, found by bisection on the area above the cut."""
    top = min(p.y for p in poly)
    bottom = max(p.y for p in poly)
    total = area(poly)
    levels = []
    for k in range(1, parts):
        target = total * k / parts
        lo, hi = top, bottom
        for _ in range(80):
            mid = (lo + hi) / 2.0
            if area(clip_above(poly, mid)) < target:
                lo = mid
            else:
                hi = mid
        levels.append((lo + hi) / 2.0)
    return levels


# ------------------------------------------------------------ extension ----
class DivideShape(mc.ManuscriptEffect):
    def add_arguments(self, pars):
        pars.add_argument("--sides", type=int, default=3)
        pars.add_argument("--size", type=float, default=2.0)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--mode", default="rays")
        pars.add_argument("--parts", type=int, default=3)
        pars.add_argument("--ray_start", type=float, default=90.0)
        pars.add_argument("--star_step", type=int, default=1)
        pars.add_argument("--incircle", type=inkex.Boolean, default=False)
        pars.add_argument("--circumcircle", type=inkex.Boolean, default=False)
        pars.add_argument("--centre_dot", type=inkex.Boolean, default=False)
        pars.add_argument("--outline_width", type=float, default=1.5)
        pars.add_argument("--line_width", type=float, default=1.0)
        pars.add_argument("--outline_colour", type=mc.parse_colour, default=Color("#243140"))
        pars.add_argument("--line_colour", type=mc.parse_colour, default=Color("#5B6C82"))

    def draw(self):
        o = self.options
        n = max(3, min(60, o.sides))
        parts = max(2, o.parts)
        side = mc.to_user(self.svg, o.size, o.unit)
        ow = mc.to_user(self.svg, o.outline_width, "px")
        lw = mc.to_user(self.svg, o.line_width, "px")

        # Circumradius from the side length:  side = 2 R sin(pi/n)
        R = side / (2.0 * math.sin(math.pi / n))
        r_in = R * math.cos(math.pi / n)                    # inradius
        centre = mc.anchor_point(self)
        poly = mc.polygon_vertices(n, R, centre)

        grp = inkex.Group()

        # 1. Division lines (drawn first so the outline sits on top) --------
        segs = []                      # list of (point, point)
        label = ""
        if o.mode == "rays":
            for k in range(parts):
                u = mc.direction(o.ray_start + 360.0 * k / parts)
                dist = ray_to_boundary(poly, centre, u)
                segs.append((centre, centre + u * dist))
            label = "%d equal-angle wedges" % parts
        elif o.mode == "strips":
            for y in equal_area_levels(poly, parts):
                x0, x1 = chord_at(poly, y)
                segs.append((Vector2d(x0, y), Vector2d(x1, y)))
            label = "%d equal-area strips" % parts
        elif o.mode == "vertices":
            for v in poly:
                segs.append((centre, v))
            label = "centre to vertices"
        elif o.mode == "axes":
            first = -90.0 + 180.0 / n
            for k in range(n):
                ang = first + 180.0 * k / n
                u = mc.direction(ang)
                d1 = ray_to_boundary(poly, centre, u)
                d2 = ray_to_boundary(poly, centre, u * -1)
                segs.append((centre - u * d2, centre + u * d1))
            label = "medians / symmetry axes"
        elif o.mode == "diagonals":
            for i in range(n):
                for j in range(i + 2, n):
                    if not (i == 0 and j == n - 1):
                        segs.append((poly[i], poly[j]))
            label = "all diagonals"
        elif o.mode == "small":
            if n != 3:
                raise inkex.AbortExtension("'Small triangles' needs 3 sides (a triangle).")
            for i in range(3):
                V, X, Y = poly[i], poly[(i + 1) % 3], poly[(i + 2) % 3]
                for k in range(1, parts):
                    f = k / float(parts)
                    segs.append((V + (X - V) * f, V + (Y - V) * f))
            label = "%d small triangles" % (parts * parts)
        elif o.mode == "nested":
            pts = list(poly)
            for _ in range(parts - 1):
                pts = [(pts[k] + pts[(k + 1) % n]) * 0.5 for k in range(n)]
                for k in range(n):
                    segs.append((pts[k], pts[(k + 1) % n]))
            label = "nested (midpoint polygons)"
        if segs:
            d = " ".join("M %.4f,%.4f L %.4f,%.4f" % (a.x, a.y, b.x, b.y)
                         for a, b in segs)
            div = inkex.PathElement()
            div.set("d", d)
            div.style = mc.stroke_style(o.line_colour, lw)
            div.set("inkscape:label", "Divisions")
            grp.append(div)

        # 2. Circles ---------------------------------------------------------
        def circle(radius, name):
            c = inkex.Circle()
            c.set("cx", "%.4f" % centre.x)
            c.set("cy", "%.4f" % centre.y)
            c.set("r", "%.4f" % radius)
            c.style = mc.stroke_style(o.line_colour, lw,
                                      dash="%.3f,%.3f" % (lw * 4, lw * 3))
            c.set("inkscape:label", name)
            grp.append(c)

        if o.incircle:
            circle(r_in, "Inscribed circle")
        if o.circumcircle:
            circle(R, "Circumscribed circle")

        # 3. Outline ---------------------------------------------------------
        outline = inkex.PathElement()
        if o.star_step >= 2 and n >= 5:
            from manuscript_sacred import star_loops
            outline.set("d", " ".join(mc.path_d(loop, close=True) for loop in
                                      star_loops(n, o.star_step, (centre.x, centre.y), R)))
            label = (label + " " if label else "") + "star {%d/%d}" % (n, o.star_step)
        else:
            outline.set("d", mc.path_d(poly, close=True))
        outline.style = mc.stroke_style(o.outline_colour, ow)
        outline.set("inkscape:label", "Outline")
        grp.append(outline)

        if o.centre_dot:
            dot = inkex.Circle()
            dot.set("cx", "%.4f" % centre.x)
            dot.set("cy", "%.4f" % centre.y)
            dot.set("r", "%.4f" % (max(lw, ow) * 1.6))
            dot.style = mc.fill_style(o.outline_colour)
            dot.set("inkscape:label", "Centre")
            grp.append(dot)

        names = {3: "triangle", 4: "square", 5: "pentagon", 6: "hexagon",
                 7: "heptagon", 8: "octagon", 9: "nonagon", 10: "decagon",
                 12: "dodecagon"}
        title = "Regular %s" % names.get(n, "%d-gon" % n)
        if label:
            title += " - " + label
        mc.place(self, grp, title)
        grp.set("id", self.svg.get_unique_id("divided_shape"))


if __name__ == "__main__":
    DivideShape().run()
