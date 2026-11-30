#!/usr/bin/env python3
"""A tiny drawing helper ("pen") shared by the Manuscript geometry extensions.

You describe a construction with simple calls (``poly``, ``lines``,
``circle``, ``arc``, ``dot``, ``text`` ...) in any coordinate system you like
(x right, y DOWN, in document user units).  ``Pen.build(anchor)`` then turns it
into one inkex Group, shifted so the middle of the drawing sits on ``anchor``.

Line styles ("kinds") share three user-chosen colours and one line width:

    main    the outline, heavy      thin   construction lines
    help    faint helper lines      dash   dashed helper lines
    dashdot centre lines            gold   accent lines
    ink     dark thin lines         tick / dim  small marks and dimensions

Each kind becomes ONE path (named in the Layers and Objects dialog), so a
whole family of lines can be restyled or deleted in one click.
"""
import math

import inkex

import manuscript_common as mc

PHI = (1 + math.sqrt(5)) / 2

# drawing order: faint things first, outline last
ORDER = ("help", "dash", "dashdot", "tick", "dim", "thin", "gold", "ink", "main")
LABELS = {"main": "Outline", "thin": "Lines", "help": "Helper lines", "dash": "Dashed lines",
          "dashdot": "Centre lines", "gold": "Accent", "ink": "Ink lines", "tick": "Ticks",
          "dim": "Dimensions"}


def clock(c, r, deg):
    """Point at distance r from c, 'clock' angle: 0 = up, clockwise positive."""
    a = math.radians(deg)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a))


def lerp(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def centroid(*pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def ngon(c, R, n, rot=0.0):
    """Regular n-gon vertices, first vertex straight up (clock angle rot)."""
    return [clock(c, R, rot + 360.0 * i / n) for i in range(n)]


class Pen:
    def __init__(self, lw=1.0, ref=100.0, main="#243140", line="#5B6C82", accent="#A88B5C"):
        """lw = base line width (user units); ref = a typical size of the drawing
        (used to scale dots, ticks and text); colours are '#rrggbb'."""
        self.lw, self.ref = lw, ref
        self.colours = {"main": main, "thin": line, "help": line, "dash": line, "dashdot": line,
                        "gold": accent, "ink": main, "tick": line, "dim": line}
        self.cmds = {k: [] for k in ORDER}
        self.dots, self.heads, self.texts, self.discs = [], [], [], []
        self.lo, self.hi = [1e18, 1e18], [-1e18, -1e18]

    # ------------------------------------------------------------ sizes ----
    @property
    def dot_r(self):
        return max(self.lw * 1.4, self.ref * 0.012)

    @property
    def font(self):
        return max(self.ref * 0.05, self.lw * 5)

    def _style(self, kind):
        lw = self.lw * {"main": 1.8, "gold": 1.3, "thin": 1.0, "ink": 1.0, "help": 0.8, "dash": 0.8,
                        "dashdot": 0.8, "tick": 0.7, "dim": 0.8}[kind]
        extra = {"help": {"stroke-opacity": "0.55"},
                 "dash": {"stroke-dasharray": "%.3f,%.3f" % (self.lw * 5, self.lw * 3.5)},
                 "dashdot": {"stroke-dasharray": "%.3f,%.3f,%.3f,%.3f" % (self.lw * 11, self.lw * 3,
                                                                           self.lw * 1.8, self.lw * 3)}}.get(kind, {})
        st = {"fill": "none", "stroke": self.colours[kind], "stroke-width": "%.4f" % lw,
              "stroke-linecap": "round", "stroke-linejoin": "round"}
        st.update(extra)
        return inkex.Style(st)

    def _b(self, x, y, r=0.0):
        self.lo[0] = min(self.lo[0], x - r)
        self.lo[1] = min(self.lo[1], y - r)
        self.hi[0] = max(self.hi[0], x + r)
        self.hi[1] = max(self.hi[1], y + r)

    # ------------------------------------------------------- primitives ----
    def lines(self, segs, kind="thin"):
        for p, q in segs:
            self.cmds[kind] += [("M", p[0], p[1]), ("L", q[0], q[1])]
            self._b(*p)
            self._b(*q)

    def line(self, p, q, kind="thin"):
        self.lines([(p, q)], kind)

    def poly(self, pts, kind="main", close=True):
        pts = list(pts)
        for i, p in enumerate(pts):
            self.cmds[kind].append(("M" if i == 0 else "L", p[0], p[1]))
            self._b(*p)
        if close:
            self.cmds[kind].append(("Z",))

    def circle(self, c, r, kind="thin"):
        self.cmds[kind] += [("M", c[0] + r, c[1]), ("A", r, 1, 0, c[0] - r, c[1]),
                            ("A", r, 1, 0, c[0] + r, c[1]), ("Z",)]
        self._b(c[0], c[1], r)

    def arc(self, c, r, a0, a1, kind="thin"):
        """Arc about c from clock angle a0 to a1 (clockwise when a1 > a0)."""
        p0, p1 = clock(c, r, a0), clock(c, r, a1)
        self.cmds[kind] += [("M", p0[0], p0[1]),
                            ("A", r, 1 if abs(a1 - a0) > 180 else 0, 1 if a1 > a0 else 0, p1[0], p1[1])]
        for i in range(0, 25):
            q = clock(c, r, a0 + (a1 - a0) * i / 24.0)
            self._b(*q)

    def arc_pts(self, p0, p1, r, large, sweep, kind="thin"):
        """SVG-style arc between two points (bounds: just the end points)."""
        self.cmds[kind] += [("M", p0[0], p0[1]), ("A", r, large, sweep, p1[0], p1[1])]
        self._b(*p0)
        self._b(*p1)
        m = lerp(p0, p1, 0.5)
        self._b(m[0], m[1], r * 0.0)

    def dot(self, p, r=None, kind="ink"):
        r = r or self.dot_r
        self.dots.append((p, r, kind))
        self._b(p[0], p[1], r)

    def arrowhead(self, tip, angle_clock, size=None, kind="ink"):
        """Filled arrowhead with its tip at ``tip`` pointing along a clock angle."""
        size = size or self.ref * 0.06
        d = math.radians(angle_clock)
        ux, uy = math.sin(d), -math.cos(d)
        bx, by = tip[0] - ux * size, tip[1] - uy * size
        nx, ny = -uy, ux
        pts = [tip, (bx + nx * size * 0.38, by + ny * size * 0.38), (bx - nx * size * 0.38, by - ny * size * 0.38)]
        self.heads.append((pts, kind))
        for p in pts:
            self._b(*p)

    def disc(self, p, r, fill="#ffffff", kind="ink"):
        """Filled circle with an outline of the given kind (e.g. a white label disc)."""
        self.discs.append((p, r, fill, kind))
        self._b(p[0], p[1], r)

    def text(self, p, s, size=None, anchor="middle", kind="ink", font=None, weight="400"):
        size = size or self.font
        w = 0.56 * size * len(s)
        x0 = p[0] - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
        self._b(x0, p[1] - size)
        self._b(x0 + w, p[1] + 0.25 * size)
        self.texts.append((p, s, size, anchor, kind, font, weight))

    def right_angle(self, v, d1, d2, size=None, kind="thin"):
        """Right-angle square at vertex v between directions d1 and d2."""
        size = size or self.ref * 0.05

        def unit(d):
            L = math.hypot(*d)
            return (d[0] / L, d[1] / L)
        u1, u2 = unit(d1), unit(d2)
        a = (v[0] + u1[0] * size, v[1] + u1[1] * size)
        b = (v[0] + u2[0] * size, v[1] + u2[1] * size)
        c = (a[0] + u2[0] * size, a[1] + u2[1] * size)
        self.poly([a, c, b], kind, close=False)

    # ------------------------------------------------------------ build ----
    def is_empty(self):
        return self.lo[0] > self.hi[0]

    def build(self, anchor, align="centre", swap=False):
        """Return an inkex.Group with everything, centred on ``anchor``.
        ``swap`` mirrors the drawing across its diagonal (x <-> y): used to turn a
        landscape construction into a portrait one (text stays upright)."""
        lo, hi = (self.lo, self.hi) if not swap else ([self.lo[1], self.lo[0]], [self.hi[1], self.hi[0]])
        cx, cy = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
        if align == "topleft":
            cx, cy = lo[0], lo[1]
        elif align == "origin":                    # local (0, 0) lands on the anchor
            cx, cy = 0.0, 0.0
        dx, dy = anchor[0] - cx, anchor[1] - cy

        def f(x, y):
            if swap:
                x, y = y, x
            return "%.4f,%.4f" % (x + dx, y + dy)

        def sw(x, y):
            return (y, x) if swap else (x, y)
        grp = inkex.Group()
        for kind in ORDER:
            cm = self.cmds[kind]
            if not cm:
                continue
            parts = []
            for c in cm:
                if c[0] in "ML":
                    parts.append("%s %s" % (c[0], f(c[1], c[2])))
                elif c[0] == "A":
                    parts.append("A %.4f,%.4f 0 %d %d %s" % (c[1], c[1], c[2], (1 - c[3]) if swap else c[3], f(c[4], c[5])))
                else:
                    parts.append("Z")
            el = inkex.PathElement()
            el.set("d", " ".join(parts))
            el.style = self._style(kind)
            el.set("inkscape:label", LABELS[kind])
            grp.append(el)
        for pts, kind in self.heads:
            el = inkex.PathElement()
            el.set("d", "M " + " L ".join(f(*p) for p in pts) + " Z")
            el.style = inkex.Style({"fill": self.colours[kind], "stroke": self.colours[kind],
                                    "stroke-width": "%.4f" % (self.lw * 0.5), "stroke-linejoin": "round"})
            el.set("inkscape:label", "Arrowhead")
            grp.append(el)
        for p, r, kind in self.dots:
            c = inkex.Circle()
            q = sw(*p)
            c.set("cx", "%.4f" % (q[0] + dx))
            c.set("cy", "%.4f" % (q[1] + dy))
            c.set("r", "%.4f" % r)
            c.style = inkex.Style({"fill": self.colours[kind], "stroke": "none"})
            c.set("inkscape:label", "Point")
            grp.append(c)
        for p, r, fill, kind in self.discs:
            q = sw(*p)
            c = inkex.Circle()
            c.set("cx", "%.4f" % (q[0] + dx))
            c.set("cy", "%.4f" % (q[1] + dy))
            c.set("r", "%.4f" % r)
            c.style = inkex.Style({"fill": fill, "stroke": self.colours[kind], "stroke-width": "%.4f" % self.lw})
            c.set("inkscape:label", "Disc")
            grp.append(c)
        for p, s, size, anchor, kind, font, weight in self.texts:
            t = inkex.TextElement()
            q = sw(*p)
            t.set("x", "%.4f" % (q[0] + dx))
            t.set("y", "%.4f" % (q[1] + dy))
            t.style = inkex.Style({"font-family": font or "'Noto Sans', sans-serif", "font-size": "%.3fpx" % size,
                                   "font-weight": weight, "text-anchor": anchor, "fill": self.colours["tick" if kind == "tick" else kind],
                                   "stroke": "none"})
            t.text = s
            grp.append(t)
        return grp


class GeoEffect(mc.ManuscriptEffect):
    """Base for geometry extensions: shared style arguments + ``finish``."""

    @staticmethod
    def add_style_arguments(pars):
        pars.add_argument("--line_width", type=float, default=1.0)
        pars.add_argument("--main_colour", type=mc.parse_colour, default=inkex.Color("#243140"))
        pars.add_argument("--line_colour", type=mc.parse_colour, default=inkex.Color("#5B6C82"))
        pars.add_argument("--accent_colour", type=mc.parse_colour, default=inkex.Color("#A88B5C"))

    def make_pen(self, ref):
        o = self.options
        return Pen(lw=mc.to_user(self.svg, o.line_width, "px"), ref=ref,
                   main=mc.colour_parts(o.main_colour)[0], line=mc.colour_parts(o.line_colour)[0],
                   accent=mc.colour_parts(o.accent_colour)[0])

    def finish(self, pen, label, align="centre", swap=False):
        if pen.is_empty():
            raise inkex.AbortExtension("Nothing to draw with these settings.")
        grp = pen.build(mc.anchor_point(self), align, swap)
        mc.place(self, grp, label)
        grp.set("id", self.svg.get_unique_id("manuscript_geo"))
