#!/usr/bin/env python3
"""Extensions > Manuscript > Geometry > Sacred Geometry...

Circle-based constructions, sized by the radius r of one circle:

  Seed of Life (7 circles)        Flower of Life (any number of rings)
  Fruit of Life (13 circles)      Metatron's Cube (13 centres, all 78 lines)
  Vesica piscis                   ... with the equilateral triangle / rhombus
  N circles on a ring (3 = trinity, 4, 5 ...)
  Offset square lattice of circles
  Islamic N-fold construction (circle, N-gon, spokes, star polygons)
  Star-pattern patch (hexagrams or {8/2} stars on a lattice)
  Metatron rings: the Metatron's Cube circle layout (middle circle, 6 touching circles, then on
  outward along the same 6 axes) with N arms x L layers, one linking ring per layer, in sub-groups
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect, clock, lerp, ngon

SQ3 = math.sqrt(3)


def hex_centres(r, rings):
    """Centres of a hexagonal lattice of touching circles of radius r."""
    pts = [(0.0, 0.0)]
    for k in range(1, rings + 1):
        corners = [clock((0, 0), k * r, 60 * i) for i in range(6)]
        for i in range(6):
            a, b = corners[i], corners[(i + 1) % 6]
            for j in range(k):
                pts.append(lerp(a, b, j / float(k)))
    return pts


def star_loops(n, k, c, R):
    """The closed loops of the star polygon {n/k} (every k-th vertex joined)."""
    P = ngon(c, R, n)
    loops = []
    for st in range(math.gcd(n, k)):
        i, loop = st, []
        while True:
            loop.append(P[i])
            i = (i + k) % n
            if i == st:
                break
        loops.append(loop)
    return loops


FOLD_STARS = {4: (), 5: (2,), 6: (2,), 8: (2, 3), 10: (3,), 12: (3, 5)}


class Sacred(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="seed")
        pars.add_argument("--radius", type=float, default=0.5)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--n", type=int, default=6)
        pars.add_argument("--rings", type=int, default=2)
        pars.add_argument("--enclose", type=inkex.Boolean, default=True)
        pars.add_argument("--centres", type=inkex.Boolean, default=False)
        # radial rings
        pars.add_argument("--arms", type=int, default=6)
        pars.add_argument("--layers", type=int, default=6)
        pars.add_argument("--circle_d", type=float, default=0.3)
        pars.add_argument("--spacing", type=float, default=0.0)
        pars.add_argument("--centre_circle", type=inkex.Boolean, default=True)
        pars.add_argument("--centre_d", type=float, default=0.0)
        pars.add_argument("--link_rings", type=inkex.Boolean, default=True)
        pars.add_argument("--ring_mode", default="centres")
        pars.add_argument("--spokes", type=inkex.Boolean, default=False)
        pars.add_argument("--first_angle", type=float, default=90.0)
        pars.add_argument("--ring_width", type=float, default=1.0)
        pars.add_argument("--spirals", type=inkex.Boolean, default=False)
        pars.add_argument("--spiral_dir", default="cw")
        pars.add_argument("--spiral_step", type=int, default=1)
        pars.add_argument("--spiral_centre", type=inkex.Boolean, default=True)
        pars.add_argument("--spiral_style", default="straight")
        pars.add_argument("--spiral_width", type=float, default=1.4)
        pars.add_argument("--spiral_colour", type=mc.parse_colour, default=inkex.Color("#2E7D8C"))
        self.add_style_arguments(pars)

    def spiral_group(self, circles, arms, layers, ox, oy):
        """'Spirals' group: one path per arm, from the outermost circle of that arm inwards.  Each step goes
        one layer in and ``spiral_step`` arms round (clockwise = to the right, counter-clockwise = to the
        left), through the centres of those circles, ending at the middle if asked.  ``spiral_dir`` 'both'
        draws the mirrored set as well.  Straight segments, or a smooth curve through the same points
        (Catmull-Rom converted to cubic beziers)."""
        o = self.options
        step = max(1, o.spiral_step)
        style = mc.stroke_style(o.spiral_colour, mc.to_user(self.svg, o.spiral_width, "px"))
        sg = inkex.Group()
        sg.set("inkscape:label", "Spirals")
        sets = {"cw": [("cw", -1, "Clockwise")], "ccw": [("ccw", 1, "Counter-clockwise")],
                "both": [("cw", -1, "Clockwise"), ("ccw", 1, "Counter-clockwise")]}.get(o.spiral_dir, [("cw", -1, "Clockwise")])
        for _key, sign, title in sets:
            dg = inkex.Group()
            dg.set("inkscape:label", title)
            for a in range(arms):
                pts = []
                for j in range(layers):                                # layer L, L-1, ... 1
                    x, y = circles[layers - 1 - j][(a + sign * step * j) % arms]
                    pts.append((x + ox, y + oy))
                if o.spiral_centre:
                    pts.append((ox, oy))
                if len(pts) < 2:
                    continue
                path = inkex.PathElement()
                path.set("d", self.spiral_path(pts, o.spiral_style == "smooth"))
                path.style = style
                path.set("inkscape:label", "Spiral %d" % (a + 1))
                dg.append(path)
            sg.append(dg)
        return sg

    @staticmethod
    def spiral_path(pts, smooth):
        if not smooth or len(pts) < 3:
            return "M " + " L ".join("%.4f,%.4f" % p for p in pts)
        d = ["M %.4f,%.4f" % pts[0]]
        for i in range(len(pts) - 1):
            p0 = pts[i - 1] if i > 0 else pts[i]
            p1, p2 = pts[i], pts[i + 1]
            p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
            d.append("C %.4f,%.4f %.4f,%.4f %.4f,%.4f" % (c1 + c2 + p2))
        return " ".join(d)

    def draw_radial(self):
        """Centre circle + arms x layers of circles + one linking ring per layer (+ optional spokes).
        Output: group > Spokes, Rings (Ring 1..L), Spirals, Circles (Layer 1..L), Middle circle; all in document units."""
        o, svg = self.options, self.svg
        d = mc.to_user(svg, o.circle_d, o.unit)
        r = d / 2.0
        step = mc.to_user(svg, o.spacing, o.unit) or d
        cd = mc.to_user(svg, o.centre_d, o.unit) or d
        arms, layers = max(1, min(24, o.arms)), max(1, min(30, o.layers))
        lw = mc.to_user(svg, o.line_width, "px")
        rw = mc.to_user(svg, o.ring_width, "px")
        angles = [math.radians(o.first_angle + 360.0 * i / arms) for i in range(arms)]
        dirs = [(math.cos(a), -math.sin(a)) for a in angles]          # counter-clockwise on screen, y down
        shift = {"centres": 0.0, "inside": -r, "outside": r}.get(o.ring_mode, 0.0)

        # geometry (local coordinates, middle circle at 0,0)
        circles = [[(dx * step * k, dy * step * k) for dx, dy in dirs] for k in range(1, layers + 1)]
        xs, ys = [], []                                                # bounding box of everything drawn
        for layer in circles:
            for x, y in layer:
                xs += [x - r, x + r]
                ys += [y - r, y + r]
        if o.centre_circle:
            xs += [-cd / 2.0, cd / 2.0]
            ys += [-cd / 2.0, cd / 2.0]
        if o.link_rings:
            big = layers * step + shift
            xs += [-big, big]
            ys += [-big, big]
        mid = ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
        anchor = mc.anchor_point(self)
        ox, oy = anchor[0] - mid[0], anchor[1] - mid[1]                # local (0,0) -> document

        def circ(cx, cy, rad, style, label):
            c = inkex.Circle()
            c.set("cx", "%.4f" % (cx + ox))
            c.set("cy", "%.4f" % (cy + oy))
            c.set("r", "%.4f" % rad)
            c.style = style
            c.set("inkscape:label", label)
            return c

        main = mc.stroke_style(o.main_colour, lw)
        accent = mc.stroke_style(o.accent_colour, rw)
        thin = mc.stroke_style(o.line_colour, lw * 0.8)
        grp = inkex.Group()
        if o.spokes:
            sp = inkex.Group()
            sp.set("inkscape:label", "Spokes")
            end = layers * step
            segs = " ".join("M %.4f,%.4f L %.4f,%.4f" % (ox, oy, dx * end + ox, dy * end + oy) for dx, dy in dirs)
            path = inkex.PathElement()
            path.set("d", segs)
            path.style = thin
            path.set("inkscape:label", "Spoke lines")
            sp.append(path)
            grp.append(sp)
        if o.link_rings:
            rg = inkex.Group()
            rg.set("inkscape:label", "Rings")
            for k in range(1, layers + 1):
                rad = k * step + shift
                if rad > 1e-9:
                    rg.append(circ(0, 0, rad, accent, "Ring %d" % k))
            if len(rg):
                grp.append(rg)
        if o.spirals:
            sg = self.spiral_group(circles, arms, layers, ox, oy)
            if len(sg):
                grp.append(sg)
        cg = inkex.Group()
        cg.set("inkscape:label", "Circles")
        for k, layer in enumerate(circles, 1):
            lg = inkex.Group()
            lg.set("inkscape:label", "Layer %d" % k)
            for i, (x, y) in enumerate(layer, 1):
                lg.append(circ(x, y, r, main, "Circle %d.%d" % (k, i)))
            cg.append(lg)
        grp.append(cg)
        if o.centre_circle:
            mg = inkex.Group()
            mg.set("inkscape:label", "Middle circle")
            mg.append(circ(0, 0, cd / 2.0, main, "Middle circle"))
            grp.append(mg)
        mc.place(self, grp, "Metatron rings (%d arms x %d)" % (arms, layers))
        grp.set("id", self.svg.get_unique_id("manuscript_geo"))

    def draw(self):
        o = self.options
        if o.kind == "metatron_rings":
            self.draw_radial()
            return
        r = mc.to_user(self.svg, o.radius, o.unit)
        k = o.kind
        c = (0.0, 0.0)
        pen = self.make_pen(ref=r * 6)

        if k == "seed":
            for p in hex_centres(r, 1):
                pen.circle(p, r, "thin")
            pen.circle(c, r, "gold")
            if o.centres:
                for p in hex_centres(r, 1):
                    pen.dot(p)
        elif k == "flower":
            rings = max(1, min(8, o.rings))
            for p in hex_centres(r, rings):
                pen.circle(p, r, "thin")
            if o.enclose:
                pen.circle(c, (rings + 1) * r, "main")
        elif k in ("fruit", "metatron"):
            pts = [c] + [clock(c, 2 * r, 60 * i) for i in range(6)] + [clock(c, 4 * r, 60 * i) for i in range(6)]
            for p in pts:
                pen.circle(p, r, "help" if k == "metatron" else "thin")
            if k == "metatron":
                pen.lines([(pts[i], pts[j]) for i in range(len(pts)) for j in range(i + 1, len(pts))], "thin")
                for p in pts:
                    pen.dot(p)
        elif k in ("vesica", "vesica_triangle", "vesica_rhombus"):
            c1, c2 = (0.0, 0.0), (r, 0.0)
            top, bot = (r / 2, -r * SQ3 / 2), (r / 2, r * SQ3 / 2)
            pen.circle(c1, r, "thin" if k != "vesica_rhombus" else "help")
            pen.circle(c2, r, "thin" if k != "vesica_rhombus" else "help")
            if k == "vesica":
                pen.arc_pts(top, bot, r, 0, 0, "gold")
                pen.arc_pts(bot, top, r, 0, 0, "gold")
                pen.line(c1, c2, "dash")
                pen.line(top, bot, "dash")
                pen.dot(c1)
                pen.dot(c2)
            elif k == "vesica_triangle":
                pen.circle(top, r, "thin")
                pen.poly([c1, c2, top], "gold")
                for p in (c1, c2, top):
                    pen.dot(p)
            else:
                pen.arc_pts(top, bot, r, 0, 0, "thin")
                pen.arc_pts(bot, top, r, 0, 0, "thin")
                pen.poly([top, c1, bot, c2], "gold")
        elif k == "circles_n":
            n = max(2, min(24, o.n))
            # centres on a regular n-gon whose side equals r*1.0 (circles overlap neatly)
            ring = r * (0.6 if n == 3 else 0.55 if n == 4 else 0.75 if n == 5 else 1.0 / (2 * math.sin(math.pi / n)))
            for i in range(n):
                pen.circle(clock(c, ring, 360.0 * i / n + (45 if n == 4 else 0)), r, "thin")
        elif k == "lattice":
            cols, rows = max(1, o.n), max(1, o.rings)
            for i in range(cols):
                for j in range(rows):
                    cc = (2 * r * i, 2 * r * j)
                    pen.circle(cc, r, "thin")
                    if i < cols - 1 and j < rows - 1:
                        pen.circle((cc[0] + r, cc[1] + r), r, "help")
        elif k == "islamic":
            n = o.n if o.n in FOLD_STARS else 6
            R = r * 3
            pen.circle(c, R, "main")
            P = ngon(c, R, n)
            pen.poly(P, "thin")
            pen.lines([(c, p) for p in P], "help")
            for step in FOLD_STARS[n]:
                for loop in star_loops(n, step, c, R):
                    pen.poly(loop, "help" if step > 2 or n == 5 else "thin")
                pen.circle(c, R * math.cos(math.pi * step / n) / math.cos(math.pi * (step - 1) / n), "dash")
            if n == 4:
                pen.line((-R, 0), (R, 0), "help")
            pen.dot(c)
        elif k == "star_patch":
            n = 8 if o.n == 8 else 6
            g = max(1, min(9, o.rings))
            if n == 8:
                s0 = r * 2
                for i in range(g):
                    for j in range(g):
                        cc = (s0 * (i + .5), s0 * (j + .5))
                        pen.poly([(cc[0] - s0 / 2, cc[1] - s0 / 2), (cc[0] + s0 / 2, cc[1] - s0 / 2),
                                  (cc[0] + s0 / 2, cc[1] + s0 / 2), (cc[0] - s0 / 2, cc[1] + s0 / 2)], "help")
                        for loop in star_loops(8, 2, cc, s0 / 2):
                            pen.poly(loop, "thin")
            else:
                for p in hex_centres(2 * r, max(1, g - 1) if g < 4 else 3):
                    for loop in star_loops(6, 2, p, r):
                        pen.poly(loop, "thin")
                    pen.circle(p, r, "help")
        self.finish(pen, "Sacred geometry - %s" % k)


if __name__ == "__main__":
    Sacred().run()
