"""Geometry symbols for the Manuscript Practice toolkit ("Manuscript – Geometry").

Exact construction geometry drawn with thin lines in the toolkit colours:
triangles divided in equal parts, triangle centres, squares and rectangles, circle sectors,
regular polygons and star polygons, golden-ratio and root rectangles, book-design canons,
sacred-geometry starters, grids and annotation arrows.

Angles are "clock" angles: 0 = straight up, clockwise positive.
Every item is (id, title, desc, w, h, bits); bits are positioned with the top-left at (0, 0).
Strokes are set inside each symbol; to recolour a placed piece, unlink it (Shift+Alt+D) and change the stroke in Fill and Stroke.
"""
from __future__ import annotations

import math
from math import cos, pi, sin, sqrt

import toolkit_lib as t
from toolkit_lib import U, fmt, esc

PT = t.PT
S = 5 * U                      # nominal square / circle size (about 1.53 in)
PHI = (1 + sqrt(5)) / 2
PAD = 7.0

STYLES = {   # kind -> (stroke, width px, dash)
    "main": (t.C_OUTER, 1.05 * PT, None),
    "thin": (t.C_BORDER, 0.6 * PT, None),
    "help": (t.C_HELPER, 0.55 * PT, None),
    "dash": (t.C_HELPER, 0.55 * PT, "4 3"),
    "gold": (t.C_GOLD, 1.0 * PT, None),
    "ink": (t.C_TITLE, 0.7 * PT, None),
    "tick": (t.C_BORDER, 0.4 * PT, None),
    "dim": (t.C_SUB, 0.55 * PT, None),
    "dashdot": (t.C_SUB, 0.55 * PT, "9 2.5 1.5 2.5"),
}


def clock(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * sin(a), c[1] - r * cos(a))


def lerp(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


class Cv:
    def __init__(self):
        self.bits = []
        self.lo = [1e9, 1e9]
        self.hi = [-1e9, -1e9]

    def _b(self, x, y, r=0.0):
        self.lo[0] = min(self.lo[0], x - r)
        self.lo[1] = min(self.lo[1], y - r)
        self.hi[0] = max(self.hi[0], x + r)
        self.hi[1] = max(self.hi[1], y + r)

    @staticmethod
    def _style(kind, fill="none", sw=None):
        col, w, dash = STYLES[kind]
        if sw:
            w = sw
        s = f"fill:{fill};stroke:{col};stroke-width:{fmt(w)};stroke-linecap:round;stroke-linejoin:round"
        if dash:
            s += f";stroke-dasharray:{dash}"
        return s

    def path(self, d, kind="thin", fill="none", sw=None):
        self.bits.append(f'<path d="{d}" style="{self._style(kind, fill, sw)}" />')

    def lines(self, segs, kind="thin", sw=None):
        d = []
        for p, q in segs:
            d.append(f"M {fmt(p[0])} {fmt(p[1])} L {fmt(q[0])} {fmt(q[1])}")
            self._b(*p)
            self._b(*q)
        if d:
            self.path(" ".join(d), kind, sw=sw)

    def line(self, p, q, kind="thin", sw=None):
        self.lines([(p, q)], kind, sw)

    def poly(self, pts, kind="main", close=True, fill="none", sw=None):
        d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + (" Z" if close else "")
        for x, y in pts:
            self._b(x, y)
        self.path(d, kind, fill, sw)

    def circle(self, c, r, kind="thin", fill="none", sw=None):
        self._b(c[0], c[1], r)
        self.bits.append(f'<circle cx="{fmt(c[0])}" cy="{fmt(c[1])}" r="{fmt(r)}" style="{self._style(kind, fill, sw)}" />')

    def arc(self, c, r, a0, a1, kind="thin", sw=None):
        """Arc from clock angle a0 to a1 (clockwise if a1 > a0)."""
        p0, p1 = clock(c, r, a0), clock(c, r, a1)
        large = 1 if abs(a1 - a0) > 180 else 0
        sweep = 1 if a1 > a0 else 0
        n = max(4, int(abs(a1 - a0) / 15))
        for i in range(n + 1):
            q = clock(c, r, a0 + (a1 - a0) * i / n)
            self._b(*q)
        self.path(f"M {fmt(p0[0])} {fmt(p0[1])} A {fmt(r)} {fmt(r)} 0 {large} {sweep} {fmt(p1[0])} {fmt(p1[1])}", kind, sw=sw)

    def dot(self, p, r=2.0, color=None):
        self._b(p[0], p[1], r)
        self.bits.append(f'<circle cx="{fmt(p[0])}" cy="{fmt(p[1])}" r="{fmt(r)}" style="fill:{color or t.C_TITLE};stroke:none" />')

    def text(self, p, s, size=7.5, anchor="middle", fill=None, weight="400"):
        w = 0.56 * size * len(s)
        x0 = p[0] - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
        self._b(x0, p[1] - size, 0)
        self._b(x0 + w, p[1] + 0.25 * size, 0)
        self.bits.append(t.text(p[0], p[1], s, size=size, fill=fill or t.C_SUB, anchor=anchor, weight=weight))

    def arrowhead(self, tip, angle_deg, size=6.5, color=None):
        """Arrowhead whose tip is at `tip`, pointing along the clock angle."""
        a = math.radians(angle_deg - 90)   # toolkit_lib uses math angles (0 = right)
        self._b(*tip, size)
        self.bits.append(t.arrowhead(tip[0], tip[1], a, size=size, color=color or t.C_TITLE))

    def right_angle(self, v, d1, d2, size=7.0, kind="thin"):
        """Right-angle mark at vertex v between unit-ish directions d1 and d2."""
        def unit(d):
            L = math.hypot(*d)
            return (d[0] / L, d[1] / L)
        u1, u2 = unit(d1), unit(d2)
        a = (v[0] + u1[0] * size, v[1] + u1[1] * size)
        b = (v[0] + u2[0] * size, v[1] + u2[1] * size)
        c = (a[0] + u2[0] * size, a[1] + u2[1] * size)
        self.poly([a, c, b], kind, close=False)

    def item(self, sid, title, desc):
        w = self.hi[0] - self.lo[0] + 2 * PAD
        h = self.hi[1] - self.lo[1] + 2 * PAD
        dx, dy = PAD - self.lo[0], PAD - self.lo[1]
        bits = [f'<g transform="translate({fmt(dx)},{fmt(dy)})">' + "".join(self.bits) + "</g>"]
        return (f"geo-{sid}", title, desc, w, h, bits)


# ---------------------------------------------------------------------------
# Triangles
# ---------------------------------------------------------------------------
def equi(a=S):
    h = a * sqrt(3) / 2
    return (a / 2, 0.0), (0.0, h), (a, h)    # apex A, left B, right C


def centroid(*P):
    return (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))


def tri_items():
    items = []
    A, B, C = equi()
    G = centroid(A, B, C)
    mBC = lerp(B, C, .5)
    D = "Equilateral triangle, side 5 squares (about 1.53 in). "

    def base(cv=None):
        cv = cv or Cv()
        cv.poly([A, B, C], "main")
        return cv

    cv = base(); items.append(cv.item("tri-plain", "Triangle · equilateral", D + "Outline only."))
    cv = base(); cv.line(A, mBC); items.append(cv.item("tri-halves-median", "Triangle · 2 equal parts (median)", D + "Two congruent halves from the apex to the midpoint of the base."))
    k = sqrt(.5)
    cv = base(); cv.line(lerp(A, B, k), lerp(A, C, k)); items.append(cv.item("tri-halves-parallel", "Triangle · 2 equal areas (parallel)", D + "A line parallel to the base at distance h/√2 from the apex: top triangle and trapezoid have equal area."))
    cv = base(); cv.lines([(G, A), (G, B), (G, C)]); cv.dot(G, 1.8)
    items.append(cv.item("tri-thirds-centroid", "Triangle · 3 equal parts (centroid)", D + "Three lines from the centroid to the vertices: three congruent triangles, each 1/3 of the area."))
    cv = base(); cv.lines([(A, lerp(B, C, 1 / 3)), (A, lerp(B, C, 2 / 3))])
    items.append(cv.item("tri-thirds-fan", "Triangle · 3 equal parts (fan)", D + "Lines from the apex to the points at 1/3 and 2/3 of the base: three triangles of equal area."))
    segs = []
    for f in (sqrt(1 / 3), sqrt(2 / 3)):
        segs.append((lerp(A, B, f), lerp(A, C, f)))
    cv = base(); cv.lines(segs)
    items.append(cv.item("tri-thirds-strips", "Triangle · 3 equal strips", D + "Two lines parallel to the base at distances h·√(1/3) and h·√(2/3) from the apex: top triangle and two trapezoid strips, each 1/3 of the area."))
    cv = base(); cv.lines([(lerp(B, C, .5), lerp(A, B, .5)), (lerp(B, C, .5), lerp(A, C, .5)), (lerp(A, B, .5), lerp(A, C, .5))])
    items.append(cv.item("tri-quarters-medial", "Triangle · 4 equal parts (medial)", D + "Join the midpoints of the sides: four congruent triangles (same as a 2 × 2 subdivision)."))
    cv = base(); cv.lines([(A, lerp(B, C, i / 4)) for i in (1, 2, 3)])
    items.append(cv.item("tri-quarters-fan", "Triangle · 4 equal parts (fan)", D + "Lines from the apex to the points at 1/4, 1/2 and 3/4 of the base: four triangles of equal area."))
    cv = base(); cv.lines([(lerp(A, B, sqrt(i / 4)), lerp(A, C, sqrt(i / 4))) for i in (1, 2, 3)])
    items.append(cv.item("tri-quarters-strips", "Triangle · 4 equal strips", D + "Three lines parallel to the base at h·√(1/4), h·√(2/4), h·√(3/4): four parts of equal area."))
    cv = base(); cv.lines([(G, A), (G, B), (G, C), (G, mBC), (G, lerp(A, B, .5)), (G, lerp(A, C, .5))])
    cv.dot(G, 1.8)
    items.append(cv.item("tri-sixths", "Triangle · 6 equal parts", D + "Three medians through the centroid: six triangles of equal area (true for every triangle)."))

    def subdiv(n):
        cv = base()
        P = [A, B, C]
        segs = []
        for i in range(3):
            V, X, Y = P[i], P[(i + 1) % 3], P[(i + 2) % 3]
            for k in range(1, n):
                segs.append((lerp(V, X, k / n), lerp(V, Y, k / n)))
        cv.lines(segs)
        return cv
    for n in (4, 9, 16, 25):
        cv = subdiv(int(sqrt(n)))
        items.append(cv.item(f"tri-sub-{n}", f"Triangle · {n} small triangles", D + f"Each side divided into {int(sqrt(n))} equal parts, with lines parallel to the sides: {n} congruent small triangles."))
    # centres of the equilateral triangle
    r_in = dist(G, mBC)
    R_out = dist(G, A)
    cv = base(); cv.circle(G, r_in, "thin"); cv.circle(G, R_out, "help"); cv.dot(G, 1.8)
    items.append(cv.item("tri-incircle-circumcircle", "Triangle · incircle + circumcircle", D + "Incircle (touches the sides) and circumcircle (through the vertices) share the centroid; R = 2r."))
    cv = base(); cv.circle(G, r_in, "thin"); cv.dot(G, 1.8)
    items.append(cv.item("tri-incircle", "Triangle · incircle", D + "Incircle of radius h/3."))
    cv = base(); cv.circle(G, R_out, "help"); cv.dot(G, 1.8)
    items.append(cv.item("tri-circumcircle", "Triangle · circumcircle", D + "Circumscribed circle of radius 2h/3."))
    # scalene triangle with its centres
    a = S * 1.05
    A2, B2, C2 = (0.42 * a, 0.0), (0.0, 0.80 * a), (a, 0.66 * a)
    la, lb, lc = dist(B2, C2), dist(C2, A2), dist(A2, B2)
    G2 = centroid(A2, B2, C2)
    I2 = ((la * A2[0] + lb * B2[0] + lc * C2[0]) / (la + lb + lc), (la * A2[1] + lb * B2[1] + lc * C2[1]) / (la + lb + lc))
    r2 = abs((B2[0] - A2[0]) * (A2[1] - I2[1]) - (A2[0] - I2[0]) * (B2[1] - A2[1])) / lc

    def circumcenter(p, q, r):
        ax, ay = p; bx, by = q; cx, cy = r
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
        uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
        return (ux, uy)
    O2 = circumcenter(A2, B2, C2)
    H2 = (A2[0] + B2[0] + C2[0] - 2 * O2[0], A2[1] + B2[1] + C2[1] - 2 * O2[1])
    T = "Scalene acute triangle. "

    def foot(p, q, r):   # foot of the perpendicular from p onto line qr
        dx, dy = r[0] - q[0], r[1] - q[1]
        k = ((p[0] - q[0]) * dx + (p[1] - q[1]) * dy) / (dx * dx + dy * dy)
        return (q[0] + k * dx, q[1] + k * dy)

    def sbase():
        cv = Cv(); cv.poly([A2, B2, C2], "main"); return cv
    cv = sbase(); items.append(cv.item("tri-scalene", "Triangle · scalene", T + "Outline only."))
    cv = sbase(); cv.lines([(A2, lerp(B2, C2, .5)), (B2, lerp(C2, A2, .5)), (C2, lerp(A2, B2, .5))]); cv.dot(G2, 2)
    items.append(cv.item("tri-medians", "Triangle · medians + centroid", T + "Medians meet at the centroid, which splits each in the ratio 2:1; they cut the triangle into six equal-area parts."))
    cv = sbase(); cv.lines([(A2, foot(A2, B2, C2)), (B2, foot(B2, C2, A2)), (C2, foot(C2, A2, B2))]); cv.dot(H2, 2)
    for V, X, Y in ((A2, B2, C2), (B2, C2, A2), (C2, A2, B2)):
        F = foot(V, X, Y)
        cv.right_angle(F, (V[0] - F[0], V[1] - F[1]), (Y[0] - F[0], Y[1] - F[1]) if dist(F, Y) > dist(F, X) else (X[0] - F[0], X[1] - F[1]), 6)
    items.append(cv.item("tri-altitudes", "Triangle · altitudes + orthocentre", T + "Altitudes drop perpendicularly to the opposite sides and meet at the orthocentre."))
    def bis(V, X, Y):
        lx, ly = dist(V, X), dist(V, Y)
        return lerp(X, Y, lx / (lx + ly))
    cv = sbase(); cv.lines([(A2, bis(A2, B2, C2)), (B2, bis(B2, C2, A2)), (C2, bis(C2, A2, B2))]); cv.dot(I2, 2)
    items.append(cv.item("tri-bisectors", "Triangle · angle bisectors", T + "Angle bisectors meet at the incentre."))
    cv = sbase(); cv.lines([(A2, bis(A2, B2, C2)), (B2, bis(B2, C2, A2)), (C2, bis(C2, A2, B2))], "help"); cv.circle(I2, r2, "thin"); cv.dot(I2, 2)
    items.append(cv.item("tri-incircle-scalene", "Triangle · bisectors + incircle", T + "Angle bisectors and the inscribed circle, centred on the incentre."))
    cv = sbase()
    mids = [lerp(B2, C2, .5), lerp(C2, A2, .5), lerp(A2, B2, .5)]
    for (P1, P2, M) in ((B2, C2, mids[0]), (C2, A2, mids[1]), (A2, B2, mids[2])):
        dx, dy = O2[0] - M[0], O2[1] - M[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        cv.line((M[0] - ux * 12, M[1] - uy * 12), O2, "thin")
        sx, sy = P2[0] - P1[0], P2[1] - P1[1]
        cv.right_angle(M, (ux, uy), (sx, sy), 5)
    cv.circle(O2, dist(O2, A2), "help"); cv.dot(O2, 2)
    items.append(cv.item("tri-circumcircle-scalene", "Triangle · perp. bisectors + circle", T + "Perpendicular bisectors of the sides meet at the circumcentre; the circle passes through all three vertices."))
    cv = sbase(); cv.circle(O2, dist(O2, A2), "help")
    cv.line(O2, H2, "thin"); cv.dot(G2, 2.2, t.C_GOLD); cv.dot(O2, 2); cv.dot(H2, 2)
    cv.text((O2[0] - 8, O2[1] - 5), "O", 7, "end"); cv.text((G2[0] + 6, G2[1] + 9), "G", 7, "start"); cv.text((H2[0] + 6, H2[1] - 4), "H", 7, "start")
    items.append(cv.item("tri-euler-line", "Triangle · Euler line (O, G, H)", T + "Circumcentre O, centroid G and orthocentre H lie on one line with OG : GH = 1 : 2."))
    cv = sbase(); cv.poly(mids, "thin"); 
    items.append(cv.item("tri-medial", "Triangle · medial triangle", T + "Joining the three midpoints gives a similar triangle with half the side lengths and 1/4 of the area."))
    # right and special triangles
    k = S / 5.0
    R1, R2, R3 = (0.0, 0.0), (0.0, 4 * k * 0.9), (3 * k * 0.9, 4 * k * 0.9)    # 3-4-5, right angle at R2 (bottom left)
    cv = Cv(); cv.poly([R1, R2, R3], "main"); cv.right_angle(R2, (0, -1), (1, 0), 8)
    cv.line(R2, foot(R2, R1, R3), "thin"); F = foot(R2, R1, R3); cv.right_angle(F, (R2[0] - F[0], R2[1] - F[1]), (R3[0] - F[0], R3[1] - F[1]), 6)
    items.append(cv.item("tri-right-345", "Triangle · right 3-4-5 + altitude", "Right triangle with sides 3:4:5 and the altitude to the hypotenuse, which splits it into two similar triangles."))
    h = S * sqrt(3) / 2
    cv = Cv(); cv.poly([(0, 0), (0, h), (S / 2, h)], "main"); cv.right_angle((0, h), (0, -1), (1, 0), 8)
    cv.text((-6, h / 2), "1.73", 7.5, "end"); cv.text((S / 4, h + 11), "1", 7.5); cv.text((S / 4 + 8, h / 2 - 4), "2", 7.5, "start")
    items.append(cv.item("tri-30-60-90", "Triangle · 30-60-90", "Half of an equilateral triangle: sides in the ratio 1 : √3 : 2."))
    cv = Cv(); L = S * 0.8
    cv.poly([(0, 0), (0, L), (L, L)], "main"); cv.right_angle((0, L), (0, -1), (1, 0), 8)
    cv.text((-6, L / 2), "1", 7.5, "end"); cv.text((L / 2, L + 11), "1", 7.5); cv.text((L / 2 + 8, L / 2 - 4), "1.41", 7.5, "start")
    items.append(cv.item("tri-45-45-90", "Triangle · 45-45-90", "Half of a square: sides in the ratio 1 : 1 : √2."))
    # golden (36-72-72) triangle
    base_len = 1.0
    leg = PHI * base_len
    sc = S / leg * 0.98
    GA = (base_len * sc / 2, 0.0)
    hh = sqrt(leg ** 2 - (base_len / 2) ** 2) * sc
    GB, GC = (0.0, hh), (base_len * sc, hh)
    cv = Cv(); cv.poly([GA, GB, GC], "main")
    # point X on AC with AX = (leg - base) so that CX = base; then BX = base
    X = lerp(GC, GA, base_len / leg)
    cv.line(GB, X, "thin"); cv.dot(X, 1.8)
    items.append(cv.item("tri-golden", "Triangle · golden (36-72-72)", "Isosceles triangle with apex angle 36°; legs : base = φ : 1. The bisector of a base angle cuts off a smaller golden triangle."))
    return items


# ---------------------------------------------------------------------------
# Squares and rectangles
# ---------------------------------------------------------------------------
def rect_pts(w, h):
    return [(0, 0), (w, 0), (w, h), (0, h)]


def rect_items():
    items = []
    s = S
    sq = Cv(); sq.poly(rect_pts(s, s), "main")
    items.append(sq.item("sq-plain", "Square", "Square, side 5 squares (about 1.53 in)."))

    def sqb():
        cv = Cv(); cv.poly(rect_pts(s, s), "main"); return cv
    cv = sqb(); cv.line((s / 2, 0), (s / 2, s)); items.append(cv.item("sq-halves-v", "Square · halves (vertical)", "Square divided into two equal rectangles."))
    cv = sqb(); cv.line((0, 0), (s, s)); items.append(cv.item("sq-halves-diag", "Square · halves (diagonal)", "Square divided into two congruent right triangles."))
    cv = sqb(); cv.lines([((s / 3, 0), (s / 3, s)), ((2 * s / 3, 0), (2 * s / 3, s))]); items.append(cv.item("sq-thirds-v", "Square · thirds (vertical)", "Three equal vertical strips."))
    cv = sqb(); cv.lines([((0, s / 3), (s, s / 3)), ((0, 2 * s / 3), (s, 2 * s / 3))]); items.append(cv.item("sq-thirds-h", "Square · thirds (horizontal)", "Three equal horizontal strips."))
    cv = sqb(); cv.lines([((s / 2, 0), (s / 2, s)), ((0, s / 2), (s, s / 2))]); items.append(cv.item("sq-quarters", "Square · quarters (cross)", "Four equal squares."))
    cv = sqb(); cv.lines([((0, 0), (s, s)), ((s, 0), (0, s))]); items.append(cv.item("sq-quarters-x", "Square · quarters (diagonals)", "Both diagonals: four congruent triangles meeting at the centre."))
    cv = sqb(); cv.lines([((s / 2, 0), (s / 2, s)), ((0, s / 2), (s, s / 2)), ((0, 0), (s, s)), ((s, 0), (0, s))]); items.append(cv.item("sq-eighths", "Square · eighths", "Cross plus diagonals: eight congruent triangles."))
    cv = sqb(); cv.poly([(s / 2, 0), (s, s / 2), (s / 2, s), (0, s / 2)], "thin"); items.append(cv.item("sq-diamond", "Square · inscribed diamond", "Joining the midpoints of the sides gives a square of half the area."))
    cv = sqb(); cv.circle((s / 2, s / 2), s / 2, "thin"); cv.circle((s / 2, s / 2), s * sqrt(2) / 2, "help"); cv.lines([((0, 0), (s, s)), ((s, 0), (0, s))], "help")
    items.append(cv.item("sq-circles", "Square · incircle + circumcircle", "Inscribed circle (r = s/2) and circumscribed circle (r = s/√2); the area ratio is 1 : 2."))
    cv = sqb(); cv.lines([((i * s / 3, 0), (i * s / 3, s)) for i in (1, 2)] + [((0, i * s / 3), (s, i * s / 3)) for i in (1, 2)])
    for i in (1, 2):
        for j in (1, 2):
            cv.dot((i * s / 3, j * s / 3), 2.2, t.C_GOLD)
    items.append(cv.item("sq-rule-of-thirds", "Square · rule of thirds", "3 × 3 grid with the four power points marked."))
    cv = sqb(); cv.lines([((i * s / 4, 0), (i * s / 4, s)) for i in (1, 2, 3)] + [((0, i * s / 4), (s, i * s / 4)) for i in (1, 2, 3)])
    items.append(cv.item("sq-grid-4", "Square · 4 × 4 grid", "Sixteen equal squares."))
    cv = sqb(); cv.lines([((i * s / 5, 0), (i * s / 5, s)) for i in range(1, 5)] + [((0, i * s / 5), (s, i * s / 5)) for i in range(1, 5)])
    items.append(cv.item("sq-grid-5", "Square · 5 × 5 grid", "Twenty-five equal squares."))
    cv = sqb(); cv.lines([((i * s / 8, 0), (i * s / 8, s)) for i in range(1, 8)] + [((0, i * s / 8), (s, i * s / 8)) for i in range(1, 8)], "help"); cv.poly(rect_pts(s, s), "main")
    items.append(cv.item("sq-grid-8", "Square · 8 × 8 grid", "Chessboard-style grid of 64 cells."))
    # square in square (Pythagoras)
    k = 0.3
    cv = sqb(); cv.poly([(k * s, 0), (s, k * s), (s - k * s, s), (0, s - k * s)], "thin")
    items.append(cv.item("sq-square-in-square", "Square · tilted square inside", "A tilted square whose corners divide each side 3:7 (Pythagorean dissection)."))
    cv = sqb(); cv.lines([((0, s / 2), (s / 2, 0)), ((s / 2, 0), (s, s / 2)), ((s, s / 2), (s / 2, s)), ((s / 2, s), (0, s / 2))], "help"); cv.poly([(s / 4, s / 4), (3 * s / 4, s / 4), (3 * s / 4, 3 * s / 4), (s / 4, 3 * s / 4)], "thin")
    items.append(cv.item("sq-nested", "Square · nested squares", "Squares inscribed alternately: each has half the area of the previous one."))
    # rectangles
    def rb(w, h):
        cv = Cv(); cv.poly(rect_pts(w, h), "main"); return cv
    W, H = S * 1.5, S * 1.0
    cv = rb(W, H); items.append(cv.item("rect-3-2", "Rectangle · 3 : 2", "Rectangle in the ratio 3:2 (30 × 20 squares scale)."))
    cv = rb(W, H); cv.line((W / 2, 0), (W / 2, H)); items.append(cv.item("rect-halves", "Rectangle · halves", "Rectangle divided into two equal parts."))
    cv = rb(W, H); cv.lines([((W / 3, 0), (W / 3, H)), ((2 * W / 3, 0), (2 * W / 3, H))]); items.append(cv.item("rect-thirds-v", "Rectangle · thirds (vertical)", "Three equal vertical strips."))
    cv = rb(W, H); cv.lines([((0, H / 3), (W, H / 3)), ((0, 2 * H / 3), (W, 2 * H / 3))]); items.append(cv.item("rect-thirds-h", "Rectangle · thirds (horizontal)", "Three equal horizontal strips."))
    cv = rb(W, H); cv.lines([((W / 2, 0), (W / 2, H)), ((0, H / 2), (W, H / 2))]); items.append(cv.item("rect-quarters", "Rectangle · quarters", "Four equal rectangles."))
    cv = rb(W, H); cv.lines([((0, 0), (W, H)), ((W, 0), (0, H))]); cv.dot((W / 2, H / 2), 2); items.append(cv.item("rect-diagonals", "Rectangle · diagonals + centre", "Both diagonals; they meet at the centre."))
    cv = rb(W, H)
    cv.lines([((i * W / 3, 0), (i * W / 3, H)) for i in (1, 2)] + [((0, i * H / 3), (W, i * H / 3)) for i in (1, 2)])
    for i in (1, 2):
        for j in (1, 2):
            cv.dot((i * W / 3, j * H / 3), 2.2, t.C_GOLD)
    items.append(cv.item("rect-rule-of-thirds", "Rectangle · rule of thirds", "3 × 3 grid with the four power points marked."))
    cv = rb(W, H); cv.lines([((0, 0), (W, H))])
    # reciprocal / perpendicular from a corner to a diagonal
    dx, dy = W, H
    k = (0 * dx + H * dy) / (dx * dx + dy * dy)    # foot of perpendicular from (0,H) onto diagonal (0,0)-(W,H)
    F = (k * dx, k * dy)
    cv.line((0, H), F, "thin"); cv.right_angle(F, (0 - F[0], H - F[1]), (-dx, -dy), 6); cv.dot(F, 2)
    items.append(cv.item("rect-diagonal-perp", "Rectangle · diagonal + perpendicular", "A diagonal and the perpendicular from the opposite corner: the foot splits the diagonal into a ratio equal to the square of the side ratio."))
    cv = rb(W, H); cv.lines([((0, H), (W, 0))], "thin"); cv.lines([((0, 0), (W / 2, H)), ((W / 2, H), (W, 0))], "help")
    items.append(cv.item("rect-diagonal-midpoint", "Rectangle · diagonal + mid lines", "One diagonal and lines from the top corners to the midpoint of the bottom: they cross the diagonal at 1/3 and 2/3 (Villard's idea)."))
    cv = rb(S * 0.85, S * 0.85 * 4 / 3)
    items.append(cv.item("rect-3-4-portrait", "Rectangle · 3 : 4 portrait", "Portrait rectangle in the ratio 3:4."))
    cv = rb(S * 1.6, S * 1.6 * 9 / 16); items.append(cv.item("rect-16-9", "Rectangle · 16 : 9", "Landscape rectangle in the ratio 16:9."))
    cv = rb(S * 1.2, S * 1.2 / 2); cv.line((S * 0.6, 0), (S * 0.6, S * 0.6)); items.append(cv.item("rect-2-1", "Rectangle · 2 : 1 (two squares)", "Two squares side by side."))
    return items


# ---------------------------------------------------------------------------
# Circles
# ---------------------------------------------------------------------------
def circle_items():
    items = []
    R = S / 2
    c = (R, R)
    names = {2: "halves", 3: "thirds", 4: "quarters", 5: "fifths", 6: "sixths", 8: "eighths", 10: "tenths", 12: "twelfths"}
    for n in (2, 3, 4, 5, 6, 8, 10, 12):
        cv = Cv(); cv.circle(c, R, "main")
        cv.lines([(c, clock(c, R, 360 * k / n)) for k in range(n)], "thin")
        for k in range(n):
            cv.dot(clock(c, R, 360 * k / n), 1.7)
        cv.dot(c, 1.7)
        items.append(cv.item(f"circle-sectors-{n}", f"Circle · {n} sectors ({360 / n:g}° each)".replace(".0", ""),
                             f"Circle divided into {n} equal sectors ({names[n]}), the first spoke straight up."))
    cv = Cv(); cv.circle(c, R, "main"); cv.lines([((0, R), (S, R)), ((R, 0), (R, S))], "dashdot"); cv.dot(c, 1.8)
    items.append(cv.item("circle-axes", "Circle · centre lines", "Circle with horizontal and vertical centre lines (dash-dot)."))
    cv = Cv(); cv.circle(c, R, "main"); cv.circle(c, R * 2 / 3, "thin"); cv.circle(c, R / 3, "thin"); cv.dot(c, 1.7)
    items.append(cv.item("circle-rings-3", "Circle · 3 concentric rings", "Three rings of equal width (radii r, 2r/3, r/3)."))
    cv = Cv(); cv.circle(c, R, "main")
    for k in range(1, 5):
        cv.circle(c, R * k / 5, "thin")
    cv.dot(c, 1.7)
    items.append(cv.item("circle-rings-5", "Circle · 5 concentric rings", "Five rings of equal width."))
    cv = Cv(); cv.circle(c, R, "main")
    for k in range(1, 4):
        cv.circle(c, R * sqrt(k / 4), "thin")
    cv.dot(c, 1.7)
    items.append(cv.item("circle-rings-equal-area", "Circle · 4 equal-area rings", "Radii r·√(1/4), r·√(2/4), r·√(3/4): the disc and the three rings all have equal area."))
    cv = Cv(); cv.circle(c, R, "main")
    for k in range(1, 3):
        cv.circle(c, R * sqrt(k / 3), "thin")
    cv.lines([(c, clock(c, R, 120 * k)) for k in range(3)], "help"); cv.dot(c, 1.7)
    items.append(cv.item("circle-equal-area-3", "Circle · 3 equal-area rings", "Radii r·√(1/3) and r·√(2/3): three parts of equal area."))
    # protractor ring
    Rp = S * 0.62
    cv = Cv(); cv.circle(c := (Rp, Rp), Rp, "main"); cv.circle(c, Rp * 0.70, "thin")
    t1, t5, t10, t30 = [], [], [], []
    for d in range(360):
        if d % 90 == 0:
            L, bucket = 0.30, t30
        elif d % 10 == 0:
            L, bucket = 0.20, t10
        elif d % 5 == 0:
            L, bucket = 0.13, t5
        else:
            L, bucket = 0.07, t1
        bucket.append((clock(c, Rp, d), clock(c, Rp * (1 - L), d)))
    cv.lines(t1, "tick"); cv.lines(t5, "tick"); cv.lines(t10, "thin"); cv.lines(t30, "main")
    for d in range(0, 360, 30):
        cv.text(clock(c, Rp * 0.63, d), f"{d}", 5.5)
    items.append(cv.item("protractor-ring-360", "Protractor ring · 360° ticks", "Full circle of degree ticks: every 1°, longer at 5° and 10°, longest at 90°, with labels every 30°. Scale or clone to taste."))
    # half protractor
    Rh = S * 0.8
    cv = Cv(); c = (Rh, Rh)
    cv.arc(c, Rh, -90, 90, "main"); cv.line((0, Rh), (2 * Rh, Rh), "main"); cv.arc(c, Rh * 0.72, -90, 90, "thin")
    t1, t5, t10, t90 = [], [], [], []
    for d in range(-90, 91):
        a = d + 90
        if a % 90 == 0:
            L, bucket = 0.28, t90
        elif a % 10 == 0:
            L, bucket = 0.18, t10
        elif a % 5 == 0:
            L, bucket = 0.12, t5
        else:
            L, bucket = 0.07, t1
        bucket.append((clock(c, Rh, d), clock(c, Rh * (1 - L), d)))
    cv.lines(t1, "tick"); cv.lines(t5, "tick"); cv.lines(t10, "thin"); cv.lines(t90, "main")
    for a in range(0, 181, 30):
        cv.text(clock(c, Rh * 0.65, a - 90), f"{a}", 5.5)
    cv.dot(c, 1.8)
    items.append(cv.item("protractor-half-180", "Protractor · 180° half circle", "Half-circle protractor with degree ticks (0° at the left, 180° at the right)."))
    cv = Cv(); c = (R, R); cv.circle(c, R, "main")
    ticks = [(clock(c, R, d), clock(c, R * (0.93 if d % 30 else 0.85), d)) for d in range(0, 360, 6)]
    cv.lines(ticks, "thin")
    for k in range(12):
        cv.text(clock(c, R * 0.74, 30 * k), str(12 if k == 0 else k), 6.5)
    items.append(cv.item("clock-face", "Circle · clock face (60 ticks)", "A circle with 60 minute ticks, 12 hour ticks and numerals: handy for angles in 6° and 30° steps."))
    return items


# ---------------------------------------------------------------------------
# Regular polygons and stars
# ---------------------------------------------------------------------------
def ngon(c, R, n, rot=0.0):
    return [clock(c, R, rot + 360 * k / n) for k in range(n)]


POLY_NAMES = {3: "triangle", 4: "square", 5: "pentagon", 6: "hexagon", 7: "heptagon", 8: "octagon",
              9: "nonagon", 10: "decagon", 11: "hendecagon", 12: "dodecagon"}


def polygon_items():
    items = []
    R = S / 2
    c = (R, R)
    for n in range(3, 13):
        cv = Cv(); cv.circle(c, R, "dash")
        P = ngon(c, R, n)
        cv.poly(P, "main"); cv.lines([(c, p) for p in P], "thin"); cv.dot(c, 1.7)
        items.append(cv.item(f"poly-{n}", f"Polygon · {n} sides ({POLY_NAMES[n]})",
                             f"Regular {POLY_NAMES[n]} with centre spokes; the central angle is {360 / n:.2f}° and the interior angle {180 - 360 / n:.2f}°. Vertex pointing up."))
    for n in (5, 6, 7, 8, 10, 12):
        cv = Cv(); P = ngon(c, R, n)
        segs = [(P[i], P[j]) for i in range(n) for j in range(i + 2, n) if not (i == 0 and j == n - 1)]
        cv.lines(segs, "thin"); cv.poly(P, "main")
        items.append(cv.item(f"poly-{n}-diagonals", f"Polygon · {n} sides + all diagonals", f"Regular {POLY_NAMES[n]} with every diagonal drawn."))
    # polygon with flat bottom (rotated) examples for hexagon and octagon
    for n in (6, 8):
        cv = Cv(); cv.circle(c, R, "dash"); P = ngon(c, R, n, 180 / n)
        cv.poly(P, "main"); cv.lines([(c, p) for p in P], "thin"); cv.dot(c, 1.7)
        items.append(cv.item(f"poly-{n}-flat", f"Polygon · {n} sides, flat top", f"Regular {POLY_NAMES[n]} with a horizontal top edge."))
    return items


STAR_NAMES = {(5, 2): "pentagram", (6, 2): "hexagram (Star of David)", (7, 2): "heptagram, acute", (7, 3): "heptagram, obtuse",
              (8, 2): "octagram (two squares, Rub el Hizb)", (8, 3): "octagram (Khatam)", (9, 2): "enneagram {9/2}",
              (9, 4): "enneagram {9/4}", (10, 3): "decagram {10/3}", (12, 5): "dodecagram {12/5}"}


def star_loops(n, k, c, R):
    P = ngon(c, R, n)
    g = math.gcd(n, k)
    loops = []
    for st in range(g):
        i = st
        loop = []
        while True:
            loop.append(P[i])
            i = (i + k) % n
            if i == st:
                break
        loops.append(loop)
    return loops


def star_items():
    items = []
    R = S / 2
    c = (R, R)
    for (n, k), nm_ in STAR_NAMES.items():
        cv = Cv(); cv.circle(c, R, "dash"); cv.poly(ngon(c, R, n), "help")
        for loop in star_loops(n, k, c, R):
            cv.poly(loop, "main")
        cv.dot(c, 1.7)
        ratio = cos(pi * k / n) / cos(pi * (k - 1) / n)
        items.append(cv.item(f"star-{n}-{k}", f"Star polygon {{{n}/{k}}}",
                             f"{nm_}: every {k}th vertex of a regular {n}-gon joined. Star-tool equivalent: Corners {n}, Spoke ratio {ratio:.4f}."))
    return items


# ---------------------------------------------------------------------------
# Golden ratio and root rectangles
# ---------------------------------------------------------------------------
def spiral_squares(w, h, steps):
    """Cut squares from a w x h rectangle in the order left, top, right, bottom. Returns (squares, arcs)."""
    x0, y0, x1, y1 = 0.0, 0.0, w, h
    squares, arcs = [], []
    for i in range(steps):
        d = i % 4
        if d == 0:
            s = y1 - y0
            squares.append((x0, y0, s)); arcs.append(((x0 + s, y1), s, (x0, y1), (x0 + s, y0))); x0 += s
        elif d == 1:
            s = x1 - x0
            squares.append((x0, y0, s)); arcs.append(((x0, y0 + s), s, (x0, y0), (x1, y0 + s))); y0 += s
        elif d == 2:
            s = y1 - y0
            squares.append((x1 - s, y0, s)); arcs.append(((x1 - s, y0), s, (x1, y0), (x1 - s, y1))); x1 -= s
        else:
            s = x1 - x0
            squares.append((x0, y1 - s, s)); arcs.append(((x1, y1 - s), s, (x1, y1), (x0, y1 - s))); y1 -= s
    return squares, arcs


def golden_items():
    items = []
    Hh = S * 0.62
    W = Hh * PHI
    def gbase(steps, spiral, squares=True, labels=None):
        cv = Cv(); cv.poly(rect_pts(W, Hh), "main")
        sq, ar = spiral_squares(W, Hh, steps)
        if squares:
            for (x, y, s_) in sq:
                cv.poly([(x, y), (x + s_, y), (x + s_, y + s_), (x, y + s_)], "thin")
        if spiral:
            for (c, r, p0, p1) in ar:
                cv.path(f"M {fmt(p0[0])} {fmt(p0[1])} A {fmt(r)} {fmt(r)} 0 0 1 {fmt(p1[0])} {fmt(p1[1])}", "gold")
        if labels:
            for (x, y, s_), lab in zip(sq, labels):
                cv.text((x + s_ / 2, y + s_ / 2 + 3), str(lab), min(10, s_ * 0.4))
        return cv
    items.append(gbase(8, False).item("gold-rect", "Golden rectangle · squares", "Golden rectangle (1 : 1.618) with the square removed again and again (eight squares)."))
    items.append(gbase(8, True).item("gold-rect-spiral", "Golden rectangle · spiral", "Golden rectangle with its square dissection and the quarter-circle spiral (clockwise)."))
    cv = Cv(); cv.poly(rect_pts(W, Hh), "help"); 
    for (c, r, p0, p1) in spiral_squares(W, Hh, 10)[1]:
        cv.path(f"M {fmt(p0[0])} {fmt(p0[1])} A {fmt(r)} {fmt(r)} 0 0 1 {fmt(p1[0])} {fmt(p1[1])}", "gold")
    items.append(cv.item("gold-spiral-only", "Golden spiral · arcs only", "Just the quarter-circle spiral (ten arcs) inside the faint golden rectangle."))
    # Fibonacci squares 21 x 13
    sc = Hh / 13
    cv = Cv(); cv.poly(rect_pts(21 * sc, 13 * sc), "main")
    sq, ar = spiral_squares(21 * sc, 13 * sc, 7)
    for (x, y, s_) in sq:
        cv.poly([(x, y), (x + s_, y), (x + s_, y + s_), (x, y + s_)], "thin")
    for (c, r, p0, p1) in ar:
        cv.path(f"M {fmt(p0[0])} {fmt(p0[1])} A {fmt(r)} {fmt(r)} 0 0 1 {fmt(p1[0])} {fmt(p1[1])}", "gold")
    for (x, y, s_), lab in zip(sq, (13, 8, 5, 3, 2, 1, 1)):
        cv.text((x + s_ / 2, y + s_ / 2 + 2.5), str(lab), 7 if s_ > 12 else 5.5)
    items.append(cv.item("fibonacci-spiral", "Fibonacci squares · spiral", "Squares of side 13, 8, 5, 3, 2, 1, 1 inside a 21 × 13 rectangle with the spiral: ratios of neighbouring Fibonacci numbers approach φ."))
    # golden section divider
    L = S * 1.5
    a = L / PHI
    y = 0.0
    cv = Cv(); cv.line((0, y), (L, y), "main")
    for x in (0, a, L):
        cv.line((x, y - 7), (x, y + 7), "main")
    cv.dot((a, y), 2.4, t.C_GOLD)
    cv.line((0, y + 16), (a, y + 16), "dim"); cv.line((a, y + 16), (L, y + 16), "dim")
    for x in (0, a, L):
        cv.line((x, y + 11), (x, y + 21), "dim")
    cv.text((a / 2, y + 30), "a", 8); cv.text(((a + L) / 2, y + 30), "b", 8)
    cv.text((L / 2, y - 12), "a + b : a = a : b = φ", 7.5)
    items.append(cv.item("gold-divider", "Golden section · divider line", f"A line divided at the golden section: the longer part is 0.618 of the whole (a = {1/PHI:.3f}, b = {1-1/PHI:.3f})."))
    # tick scale: golden divisions of a line, repeated
    cv = Cv(); cv.line((0, 0), (L, 0), "main")
    pts = [0.0, L]
    segs = [(0.0, L)]
    for _ in range(5):
        lo, hi = segs[-1]
        m = lo + (hi - lo) / PHI
        segs.append((lo, m))
        pts.append(m)
    for i, x in enumerate(sorted(set(pts))):
        cv.line((x, -6), (x, 6), "thin")
    items.append(cv.item("gold-divider-repeat", "Golden section · repeated divisions", "A line divided at the golden section, then the longer part divided again, five times."))
    # Euclid construction of the golden rectangle from a square
    sq_s = S * 0.62
    cv = Cv(); cv.poly(rect_pts(sq_s, sq_s), "main")
    m = (sq_s / 2, sq_s)
    rad = dist(m, (sq_s, 0))
    E = (sq_s / 2 + rad, sq_s)
    cv.line(m, (sq_s, 0), "help")
    # arc from the top-right corner down to the extended base: centre m, radius rad
    ang0 = math.degrees(math.atan2(sq_s / 2, sq_s))      # clock angle of the top-right corner from m
    cv.arc(m, rad, ang0, 90, "thin")
    cv.line((sq_s, sq_s), E, "help"); cv.poly([(sq_s, 0), (E[0], 0), (E[0], sq_s)], "thin", close=False)
    cv.dot(m, 2); cv.dot(E, 2, t.C_GOLD)
    items.append(cv.item("gold-construction", "Golden rectangle · compass construction", "Start with a square; with the midpoint of its base as centre and the distance to the opposite corner as radius, swing an arc to the extended base: the width becomes φ times the height."))
    return items


def root_items():
    items = []
    u = S * 0.58
    def root(n, extra):
        # n = 2, 3, 5 : rectangle u x (sqrt(n) u)
        cv = Cv()
        w = sqrt(n) * u
        cv.poly(rect_pts(w, u), "main")
        A = (0.0, u)                      # bottom-left corner; arc swings from the diagonal end to the base
        prev = {2: 1.0, 3: sqrt(2), 5: 2.0}[n]
        cv.line((prev * u, 0), (prev * u, u), "thin")
        if n == 5:
            cv.line((u, 0), (u, u), "help")
        cv.line(A, (prev * u, 0), "thin")
        r = dist(A, (prev * u, 0))
        cv.arc(A, r, math.degrees(math.atan2(prev * u, u)), 90, "thin")
        cv.dot(A, 2)
        cv.text((w / 2, u + 12), f"1 : {sqrt(n):.3f}", 7.5)
        return cv
    items.append(root(2, "").item("root-2", "Root rectangle · 1 : 1.414 (root 2)", "A square plus its diagonal swung down to the base gives the 1 : √2 rectangle (the A-series paper shape; halving it keeps the shape)."))
    items.append(root(3, "").item("root-3", "Root rectangle · 1 : 1.732 (root 3)", "Swing the diagonal of the √2 rectangle (length √3) down to the base."))
    items.append(root(5, "").item("root-5", "Root rectangle · 1 : 2.236 (root 5)", "Two squares side by side have diagonal √5; swinging it to the base gives the √5 rectangle (= two squares + two golden rectangles' worth)."))
    cv = Cv()
    cv.poly(rect_pts(sqrt(5) * u, u), "help")
    A = (0.0, u)
    for n in (1, 2, 3, 4, 5):
        w = sqrt(n) * u
        cv.poly(rect_pts(w, u), "thin" if n < 5 else "main")
        if n < 5:
            r = sqrt(n + 1) * u
            cv.line(A, (w, 0), "help")
            cv.arc(A, r, math.degrees(math.atan2(w, u)), 90, "help")
    cv.dot(A, 2)
    for n in (1, 2, 3, 4, 5):
        cv.text((sqrt(n) * u, -4), f"{sqrt(n):.3f}".rstrip("0").rstrip("."), 6.5, "middle")
    items.append(cv.item("root-series", "Root rectangles · root 1 to root 5", "Nested root rectangles with the diagonal arcs that build each one from the previous."))
    cv = Cv(); w = sqrt(2) * u * 1.0
    cv.poly(rect_pts(w, u), "main"); cv.line((w / 2, 0), (w / 2, u), "thin")
    cv.text((w / 4, u / 2 + 3), "1 : 1.414", 6.5); cv.text((3 * w / 4, u / 2 + 3), "1 : 1.414", 6.5)
    items.append(cv.item("root-2-halved", "Root-2 rectangle · halved", "Folding a 1 : √2 sheet in half gives two similar sheets: A3 → A4 → A5."))
    cv = Cv(); w = PHI * u
    cv.poly(rect_pts(w, u), "main"); cv.line((u, 0), (u, u), "thin"); cv.poly(rect_pts(u, u), "thin")
    cv.text((u + (w - u) / 2, u / 2 + 3), "1 : φ", 6.5)
    items.append(cv.item("gold-vs-root", "Golden rectangle · square + rest", "The remainder after cutting a square from a golden rectangle is another golden rectangle."))
    return items


# ---------------------------------------------------------------------------
# Book and page canons
# ---------------------------------------------------------------------------
def spread_geometry(H):
    W = H * 2 / 3
    return W


def canon_items():
    items = []
    H = S * 1.35
    W = H * 2 / 3

    def pages(cv, spread=True):
        cv.poly(rect_pts(W, H), "main")
        if spread:
            cv.poly([(W, 0), (2 * W, 0), (2 * W, H), (W, H)], "main")

    def block_left():
        return [(2 * W / 9, H / 9), (8 * W / 9, H / 9), (8 * W / 9, 7 * H / 9), (2 * W / 9, 7 * H / 9)]

    def block_right():
        return [(W + W / 9, H / 9), (2 * W - 2 * W / 9, H / 9), (2 * W - 2 * W / 9, 7 * H / 9), (W + W / 9, 7 * H / 9)]

    cv = Cv(); pages(cv)
    cv.lines([((0, H), (W, 0)), ((0, 0), (W, H)), ((W, H), (2 * W, 0)), ((W, 0), (2 * W, H)),
              ((0, 0), (2 * W, H)), ((0, H), (2 * W, 0))], "help")
    cv.poly(block_left(), "thin"); cv.poly(block_right(), "thin")
    for p in block_left() + block_right():
        cv.dot(p, 1.8)
    items.append(cv.item("canon-van-de-graaf-spread", "Van de Graaf canon · spread", "Double page 2:3 with the page and spread diagonals; the text blocks sit at inner margin W/9, top H/9, outer 2W/9, bottom 2H/9 and keep the page proportions."))
    cv = Cv(); pages(cv, False)
    cv.lines([((0, H), (W, 0)), ((0, 0), (W, H))], "help")
    cv.lines([((i * W / 9, 0), (i * W / 9, H)) for i in range(1, 9)] + [((0, i * H / 9), (W, i * H / 9)) for i in range(1, 9)], "help")
    cv.poly(block_left(), "thin")
    for p in block_left():
        cv.dot(p, 1.8)
    items.append(cv.item("canon-van-de-graaf-page-9x9", "Van de Graaf canon · 9 × 9 page", "Single 2:3 page divided into a 9 × 9 grid; the text block spans 2/9 to 8/9 across and 1/9 to 7/9 down."))
    cv = Cv(); pages(cv, False)
    cv.poly(block_left(), "thin")
    cv.line((0, H / 9), (W, H / 9), "help"); cv.line((0, 7 * H / 9), (W, 7 * H / 9), "help")
    cv.line((2 * W / 9, 0), (2 * W / 9, H), "help"); cv.line((8 * W / 9, 0), (8 * W / 9, H), "help")
    items.append(cv.item("canon-margins-1-9", "Page · margins 1/9 : 2/9", "2:3 page with margins inner 1/9, top 1/9, outer 2/9, bottom 2/9 (proportions 2 : 3 : 4 : 6 for inner : top : outer : bottom)."))
    # Tschichold: spread with dimension marks 2:3:4:6
    cv = Cv(); pages(cv)
    cv.poly(block_left(), "thin"); cv.poly(block_right(), "thin")
    cv.lines([((0, H), (W, 0)), ((W, H), (2 * W, 0))], "help")
    yb = H + 10
    for x0, x1, lab in ((0, 2 * W / 9, "4"), (2 * W / 9, 8 * W / 9, ""), (8 * W / 9, W, "2")):
        cv.line((x0, yb), (x1, yb), "dim"); cv.line((x0, yb - 3), (x0, yb + 3), "dim"); cv.line((x1, yb - 3), (x1, yb + 3), "dim")
        if lab:
            cv.text(((x0 + x1) / 2, yb + 11), lab, 7)
    xl = -10
    for y0, y1, lab in ((0, H / 9, "3"), (H / 9, 7 * H / 9, ""), (7 * H / 9, H, "6")):
        cv.line((xl, y0), (xl, y1), "dim"); cv.line((xl - 3, y0), (xl + 3, y0), "dim"); cv.line((xl - 3, y1), (xl + 3, y1), "dim")
        if lab:
            cv.text((xl - 7, (y0 + y1) / 2 + 2.5), lab, 7, "end")
    cv.text((W, H + 33), "margins : outer 4 · inner 2 · top 3 · bottom 6", 6.5)
    items.append(cv.item("canon-tschichold-spread", "Tschichold canon · spread", "Tschichold's page construction for a 2:3 page: margins inner : top : outer : bottom = 2 : 3 : 4 : 6, and the text block height equals the page width."))
    # Tschichold page: height of block equals page width (arc)
    cv = Cv(); pages(cv, False); cv.poly(block_left(), "thin")
    p0 = (2 * W / 9, 7 * H / 9)
    cv.line((0, H / 9 + (7 * H / 9 - H / 9) * 0), (W, H / 9), "help")
    cv.arc((0, H), W, 0, 90, "dash")
    cv.line((0, H), (0, H - W), "dim"); cv.line((0, H), (W, H), "dim")
    cv.text((W / 2, H + 10), "W", 7); cv.text((-9, H - W / 2), "W", 7, "end")
    items.append(cv.item("canon-block-height-eq-width", "Page · block height = page width", "In the 2:3 canon the text block is as tall as the page is wide: (2/3)·H = W. The arc from the bottom-left corner, radius W, shows the equality."))
    # golden page: 1 : phi page with 1/9 margins
    Hg = H; Wg = Hg / PHI
    cv = Cv(); cv.poly(rect_pts(Wg, Hg), "main")
    bl = [(2 * Wg / 9, Hg / 9), (8 * Wg / 9, Hg / 9), (8 * Wg / 9, 7 * Hg / 9), (2 * Wg / 9, 7 * Hg / 9)]
    cv.poly(bl, "thin"); cv.lines([((0, Hg), (Wg, 0)), ((0, 0), (Wg, Hg))], "help")
    items.append(cv.item("canon-golden-page", "Page · golden 1 : φ with 1/9 margins", "A page in the proportion 1 : 1.618 with the same 1/9 and 2/9 margin rule; the block keeps the page proportion."))
    # Villard diagrams
    def villard(n, hw=S * 1.0, hh=S * 0.9):
        cv = Cv(); cv.poly(rect_pts(hw, hh), "main")
        cv.line((0, hh), (hw, 0), "help")                       # one diagonal
        for k in range(math.ceil(n / 2), n):
            y1 = hh * (n - k) / k
            if y1 <= hh + 1e-9:
                cv.line((0, 0), (hw, y1), "help")
                cv.line((hw, 0), (0, y1), "help")
        for j in range(1, n):
            x = hw * j / n
            cv.line((x, 0), (x, hh), "thin")
        return cv
    for n in (3, 5, 7, 9):
        items.append(villard(n).item(f"villard-{n}", f"Villard diagram · {n} equal parts",
                                     f"Villard de Honnecourt's method: diagonals and lines from the top corners to points on the sides locate division points; vertical lines at 1/{n} … {n - 1}/{n} of the width. No measuring needed."))
    return items


# ---------------------------------------------------------------------------
# Sacred geometry and Islamic starters
# ---------------------------------------------------------------------------
def hex_centres(r, rings):
    """Centres of a hexagonal lattice, spacing r (nearest-neighbour), rings = number of rings."""
    pts = [(0.0, 0.0)]
    for k in range(1, rings + 1):
        corners = [clock((0, 0), k * r, 60 * i) for i in range(6)]
        for i in range(6):
            a, b = corners[i], corners[(i + 1) % 6]
            for j in range(k):
                pts.append(lerp(a, b, j / k))
    return pts


def sacred_items():
    items = []
    r = S * 0.34
    def centre_cv(R):
        return Cv(), (R, R)
    cv = Cv(); c = (0.0, 0.0)
    for p in hex_centres(r, 1):
        cv.circle(p, r, "thin")
    cv.dot(c, 1.8); cv.circle(c, r, "gold")
    items.append(cv.item("sacred-seed-of-life", "Seed of Life", "Seven circles of equal radius: one in the centre and six whose centres lie on it, spaced 60° apart."))
    cv = Cv()
    for p in hex_centres(r, 2):
        cv.circle(p, r, "thin")
    cv.circle(c, 3 * r, "main")
    items.append(cv.item("sacred-flower-of-life", "Flower of Life", "Nineteen circles on a triangular lattice inside an enclosing circle of radius 3r."))
    r2 = S * 0.24
    cv = Cv()
    pts = [c] + [clock(c, 2 * r2, 60 * i) for i in range(6)] + [clock(c, 4 * r2, 60 * i) for i in range(6)]
    for p in pts:
        cv.circle(p, r2, "thin")
    items.append(cv.item("sacred-fruit-of-life", "Fruit of Life", "Thirteen equal circles, six at 2r and six at 4r from the centre along the same six directions."))
    cv = Cv()
    for p in pts:
        cv.circle(p, r2, "help")
    segs = [(pts[i], pts[j]) for i in range(len(pts)) for j in range(i + 1, len(pts))]
    cv.lines(segs, "thin")
    for p in pts:
        cv.dot(p, 1.8)
    items.append(cv.item("sacred-metatrons-cube", "Metatron's Cube", "The thirteen centres of the Fruit of Life joined by every possible line (78 lines)."))
    # vesica piscis
    Rv = S * 0.5
    cv = Cv(); c1, c2 = (0.0, 0.0), (Rv, 0.0)
    cv.circle(c1, Rv, "thin"); cv.circle(c2, Rv, "thin")
    top, bot = (Rv / 2, -Rv * sqrt(3) / 2), (Rv / 2, Rv * sqrt(3) / 2)
    d = (f"M {fmt(top[0])} {fmt(top[1])} A {fmt(Rv)} {fmt(Rv)} 0 0 0 {fmt(bot[0])} {fmt(bot[1])} "
         f"A {fmt(Rv)} {fmt(Rv)} 0 0 0 {fmt(top[0])} {fmt(top[1])} Z")
    cv.path(d, "gold")
    cv.line(c1, c2, "dash"); cv.line(top, bot, "dash"); cv.dot(c1, 1.8); cv.dot(c2, 1.8)
    items.append(cv.item("sacred-vesica-piscis", "Vesica piscis", "Two circles of radius r with each centre on the other's circumference. The lens is r wide and √3·r tall (ratio 1 : 1.732)."))
    cv = Cv(); cv.circle(c1, Rv, "thin"); cv.circle(c2, Rv, "thin")
    third = (Rv / 2, -Rv * sqrt(3) / 2)
    cv.circle(third, Rv, "thin")
    cv.poly([c1, c2, third], "gold"); cv.dot(c1, 1.8); cv.dot(c2, 1.8); cv.dot(third, 1.8)
    items.append(cv.item("sacred-vesica-triangle", "Vesica piscis · equilateral triangle", "Third circle on the lens apex: the centres form an equilateral triangle of side r."))
    cv = Cv(); cv.circle(c1, Rv, "help"); cv.circle(c2, Rv, "help"); cv.path(d, "thin")
    cv.poly([top, c1, bot, c2], "gold")
    items.append(cv.item("sacred-vesica-rhombus", "Vesica piscis · rhombus", "The rhombus joining the lens tips and the circle centres: angles 60° and 120°."))
    # three overlapping circles (Venn)
    cv = Cv()
    rv = S * 0.35
    for i in range(3):
        cv.circle(clock((0, 0), rv * 0.6, 120 * i), rv, "thin")
    items.append(cv.item("sacred-trinity", "Three circles · triple overlap", "Three equal circles whose centres form an equilateral triangle."))
    cv = Cv()
    for i in range(4):
        cv.circle(clock((0, 0), rv * 0.55, 90 * i + 45), rv, "thin")
    items.append(cv.item("sacred-four-circles", "Four circles · square arrangement", "Four equal circles whose centres form a square."))
    cv = Cv()
    for i in range(5):
        cv.circle(clock((0, 0), rv * 0.75, 72 * i), rv, "thin")
    items.append(cv.item("sacred-five-circles", "Five circles · pentagon arrangement", "Five equal circles whose centres form a regular pentagon."))
    # fold grids
    R = S / 2; c0 = (R, R)
    for n in (4, 5, 6, 8, 10, 12):
        cv = Cv(); cv.circle(c0, R, "main")
        P = ngon(c0, R, n)
        cv.poly(P, "thin"); cv.lines([(c0, p) for p in P], "help")
        for k in {4: (), 5: (2,), 6: (2,), 8: (2, 3), 10: (3,), 12: (3, 5)}[n]:
            for loop in star_loops(n, k, c0, R):
                cv.poly(loop, "help" if k > 2 or n == 5 else "thin")
            cv.circle(c0, R * cos(pi * k / n) / cos(pi * (k - 1) / n), "dash")
        if n == 4:
            cv.line((0, R), (S, R), "help")
        cv.dot(c0, 1.7)
        items.append(cv.item(f"islamic-{n}-fold-grid", f"Islamic · {n}-fold construction",
                             f"Starter grid for {n}-fold patterns: circle, regular {n}-gon, spokes, star polygons and the circles through their inner vertices."))
    # star patch grids
    s0 = S * 0.5
    cv = Cv()
    for i in range(3):
        for j in range(3):
            cc = (s0 * (i + 0.5), s0 * (j + 0.5))
            cv.poly([(cc[0] - s0 / 2, cc[1] - s0 / 2), (cc[0] + s0 / 2, cc[1] - s0 / 2), (cc[0] + s0 / 2, cc[1] + s0 / 2), (cc[0] - s0 / 2, cc[1] + s0 / 2)], "help")
            for loop in star_loops(8, 2, cc, s0 / 2):
                cv.poly(loop, "thin")
    items.append(cv.item("islamic-8-star-patch", "Islamic · 8-point star grid (3 × 3)", "Square lattice with one {8/2} star (two squares at 45°) in each cell: the points touch at the cell midpoints."))
    cv = Cv(); rr = S * 0.26
    for p in hex_centres(2 * rr, 1):
        for loop in star_loops(6, 2, p, rr):
            cv.poly(loop, "thin")
        cv.circle(p, rr, "help")
    items.append(cv.item("islamic-6-star-patch", "Islamic · 6-point star grid (7)", "Hexagrams on a triangular lattice, tip touching tip: seven stars with their circumcircles."))
    cv = Cv(); rr = S * 0.16
    for i in range(4):
        for j in range(4):
            cc = (2 * rr * i, 2 * rr * j)
            cv.circle(cc, rr, "thin")
            cv.circle((cc[0] + rr, cc[1] + rr), rr, "thin") if i < 3 and j < 3 else None
    items.append(cv.item("sacred-square-lattice-circles", "Circles · square lattice (offset)", "Touching circles on a square lattice with a second offset lattice in the gaps."))
    return items


# ---------------------------------------------------------------------------
# Grids and guide patches
# ---------------------------------------------------------------------------
def clip_seg(p, q, w, h):
    """Liang-Barsky clip of segment pq to [0,w]x[0,h]."""
    x0, y0 = p; dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x0), (dx, w - x0), (-dy, y0), (dy, h - y0)):
        if abs(pp) < 1e-12:
            if qq < -1e-9:
                return None
        else:
            r = qq / pp
            if pp < 0:
                if r > t1:
                    return None
                t0 = max(t0, r)
            else:
                if r < t0:
                    return None
                t1 = min(t1, r)
    return ((x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy))


def line_family(w, h, theta_deg, spacing, offset=0.0):
    """Parallel lines at math angle theta (0 = horizontal, 90 = vertical), perpendicular spacing."""
    a = math.radians(theta_deg)
    u = (cos(a), -sin(a))        # direction in SVG coordinates
    n = (sin(a), cos(a))         # normal
    corners = [(0, 0), (w, 0), (w, h), (0, h)]
    vals = [x * n[0] + y * n[1] for x, y in corners]
    k0, k1 = math.floor((min(vals) - offset) / spacing), math.ceil((max(vals) - offset) / spacing)
    segs = []
    L = 4 * (w + h)
    for k in range(k0, k1 + 1):
        off = k * spacing + offset
        base = (n[0] * off, n[1] * off)
        seg = clip_seg((base[0] - u[0] * L, base[1] - u[1] * L), (base[0] + u[0] * L, base[1] + u[1] * L), w, h)
        if seg and dist(*seg) > 1e-6:
            segs.append(seg)
    return segs


def grid_items():
    items = []
    W, H = S * 1.5, S
    a = S / 4                        # lattice side
    hh = a * sqrt(3) / 2
    cv = Cv(); cv.poly(rect_pts(W, H), "main")
    for th in (0, 60, 120):
        cv.lines(line_family(W, H, th, hh), "thin")
    items.append(cv.item("grid-triangular", "Grid · triangular (patch)", "Triangular (equilateral) lattice, side 1/4 of the nominal square: horizontal base lines."))
    cv = Cv(); cv.poly(rect_pts(W, H), "main")
    for th in (90, 30, 150):
        cv.lines(line_family(W, H, th, hh), "thin")
    items.append(cv.item("grid-isometric", "Grid · isometric (patch)", "Isometric drawing grid: vertical lines plus lines at 30° and 150°."))
    # isometric dots
    cv = Cv(); rows = 8
    for j in range(rows):
        for i in range(10):
            cv.dot((i * a + (a / 2 if j % 2 else 0), j * hh * 1.0), 1.4, t.C_BORDER)
    items.append(cv.item("grid-triangular-dots", "Dot grid · triangular", "Dots on a triangular lattice, side 1/4 of the nominal square."))
    cv = Cv()
    for j in range(7):
        for i in range(7):
            cv.dot((i * U, j * U), 1.4, t.C_BORDER)
    items.append(cv.item("grid-square-dots", "Dot grid · square (cell = U)", "Seven by seven dots at the toolkit's 11/36 in cell spacing."))
    cv = Cv(); cv.poly(rect_pts(6 * U, 6 * U), "main")
    cv.lines([((i * U, 0), (i * U, 6 * U)) for i in range(1, 6)] + [((0, i * U), (6 * U, i * U)) for i in range(1, 6)], "help")
    items.append(cv.item("grid-square-6", "Grid · square, 6 × 6 cells (U)", "Six by six cells at exactly the toolkit cell size U = 11/36 in; snaps to the document grid."))
    cv = Cv(); cv.poly(rect_pts(12 * U, 8 * U), "main")
    cv.lines([((i * U, 0), (i * U, 8 * U)) for i in range(1, 12)] + [((0, i * U), (12 * U, i * U)) for i in range(1, 8)], "help")
    items.append(cv.item("grid-square-12x8", "Grid · square, 12 × 8 cells (U)", "Twelve by eight cells at the toolkit cell size."))
    # honeycomb
    rr = S * 0.14
    cv = Cv()
    for i in range(4):
        for j in range(4):
            cx = i * 1.5 * rr; cy = j * sqrt(3) * rr + (sqrt(3) / 2 * rr if i % 2 else 0)
            cv.poly([(cx + rr * cos(math.radians(60 * k)), cy + rr * sin(math.radians(60 * k))) for k in range(6)], "thin")
    items.append(cv.item("grid-honeycomb", "Grid · honeycomb (flat-top hexagons)", "4 × 4 hexagons sharing edges."))
    cv = Cv()
    for j in range(4):
        for i in range(4):
            cx = i * sqrt(3) * rr + (sqrt(3) / 2 * rr if j % 2 else 0); cy = j * 1.5 * rr
            cv.poly([(cx + rr * sin(math.radians(60 * k)), cy - rr * cos(math.radians(60 * k))) for k in range(6)], "thin")
    items.append(cv.item("grid-honeycomb-pointy", "Grid · honeycomb (pointy-top hexagons)", "4 × 4 hexagons with vertices up."))
    # isometric cube
    e = S * 0.4
    O = (0.0, 0.0)
    ex = (e * cos(math.radians(30)), e * sin(math.radians(30)))
    ey = (-e * cos(math.radians(30)), e * sin(math.radians(30)))
    ez = (0.0, -e)
    def add(p, q): return (p[0] + q[0], p[1] + q[1])
    cv = Cv()
    P = {}
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                P[(x, y, z)] = (x * ex[0] + y * ey[0] + z * ez[0], x * ex[1] + y * ey[1] + z * ez[1])
    edges = []
    for k in P:
        for ax in range(3):
            if k[ax] == 0:
                k2 = list(k); k2[ax] = 1; edges.append((k, tuple(k2)))
    hidden = {((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, 0), (0, 0, 1))}
    for a_, b_ in edges:
        cv.line(P[a_], P[b_], "dash" if (a_, b_) in hidden else "main")
    items.append(cv.item("grid-isometric-cube", "Isometric cube · hidden edges dashed", "Cube drawn in isometric projection: all edges at 30°/90°, the three hidden edges dashed."))
    cv = Cv()
    top_f = [P[(0, 0, 1)], P[(1, 0, 1)], P[(1, 1, 1)], P[(0, 1, 1)]]
    left_f = [P[(0, 1, 0)], P[(0, 1, 1)], P[(1, 1, 1)], P[(1, 1, 0)]]
    right_f = [P[(1, 0, 0)], P[(1, 0, 1)], P[(1, 1, 1)], P[(1, 1, 0)]]
    for face in (top_f, left_f, right_f):
        cv.poly(face, "main")
    items.append(cv.item("grid-isometric-cube-solid", "Isometric cube · solid", "Cube in isometric projection showing the three visible faces."))
    # polar grids
    Rg = S / 2; cg = (Rg, Rg)
    for sectors, rings in ((12, 5), (24, 6)):
        cv = Cv(); cv.circle(cg, Rg, "main")
        for k in range(1, rings):
            cv.circle(cg, Rg * k / rings, "help")
        cv.lines([(cg, clock(cg, Rg, 360 * k / sectors)) for k in range(sectors)], "help")
        cv.dot(cg, 1.7)
        items.append(cv.item(f"grid-polar-{sectors}", f"Grid · polar, {sectors} sectors", f"Polar grid: {sectors} spokes ({360 / sectors:g}° apart) and {rings} equally spaced rings."))
    # perspective grids
    PW, PH = S * 1.5, S
    vp = (PW / 2, PH * 0.4)
    cv = Cv(); cv.poly(rect_pts(PW, PH), "main"); cv.line((0, vp[1]), (PW, vp[1]), "dashdot")
    for k in range(-8, 9):
        cv.line(vp, (PW / 2 + k * PW / 16, PH), "help")
    for z in (0.12, 0.25, 0.42, 0.65, 1.0):
        y = vp[1] + (PH - vp[1]) * z
        cv.line((vp[0] - (vp[0]) * z, y), (vp[0] + (PW - vp[0]) * z, y), "help")
    cv.dot(vp, 2.4, t.C_GOLD)
    items.append(cv.item("grid-perspective-1pt", "Perspective · one point", "One-point perspective: horizon (dash-dot), vanishing point, receding lines and floor lines at diminishing spacing."))
    cv = Cv(); cv.poly(rect_pts(PW * 1.0, PH * 0.8), "main")
    hy = PH * 0.3
    v1, v2 = (-PW * 0.0, hy), (PW, hy)
    cv.line((0, hy), (PW, hy), "dashdot")
    for k in range(0, 9):
        yy = PH * 0.8 * k / 8
        cv.line(v1, (PW, yy), "help")
        cv.line(v2, (0, yy), "help")
    cv.dot(v1, 2.4, t.C_GOLD); cv.dot(v2, 2.4, t.C_GOLD)
    items.append(cv.item("grid-perspective-2pt", "Perspective · two points (sketch)", "Two vanishing points on the horizon with receding lines to the opposite edge."))
    return items


# ---------------------------------------------------------------------------
# Annotation: a minimal set of arrows, dimension line, marks and the sacred-geometry angles.
# Pieces that differ only by rotation or reflection are deliberately NOT included:
# rotate with Object > Transform (Shift+Ctrl+M) or flip with H / V instead.
# ---------------------------------------------------------------------------
ANGLES = (15, 30, 36, 45, 54, 60, 72, 90, 108, 120, 135)


def angle_item(a):
    """A single plain line, 1 inch long, from the origin at exactly a degrees above horizontal (counter-clockwise).
    No arrowhead, second ray, arc or label: drop it, then rotate/flip/position it as needed."""
    L = 96.0
    cv = Cv()
    cv.line((0.0, 0.0), (L * cos(math.radians(a)), -L * sin(math.radians(a))), "main")
    return cv.item(f"line-{a}", f"Line {a}°",
                   f"Plain straight line, 1 in long, already set at {a}° from horizontal (counter-clockwise, starting at its "
                   f"lower end, so the other end rises to the right for angles under 90° and to the left above 90°). "
                   f"No arrow, no reference line, no label. Flip with H / V for the mirror image.")


def annotation_items():
    items = []
    L = S * 0.9
    INK = "ink"

    def arrow_line(cv, p, q, both=False, kind=INK, size=6.0):
        ang = math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))
        cv.line(p, q, kind)
        cv.arrowhead(q, ang, size)
        if both:
            cv.arrowhead(p, ang + 180, size)

    cv = Cv(); arrow_line(cv, (0, 0), (L, 0))
    items.append(cv.item("arrow-straight", "Arrow · straight", "The one straight arrow (pointing right). Rotate with Object > Transform, flip with H or V."))
    r = S * 0.5
    cv = Cv(); cv.arc((0, 0), r, 0, 90, INK); cv.arrowhead(clock((0, 0), r, 90), 180, 6.0)
    items.append(cv.item("arrow-curved", "Arrow · curved (quarter turn)", "The one curved arrow: a clockwise quarter circle. Flip with H or V for the other direction; rotate to taste."))
    Dl = S * 0.9
    cv = Cv()
    cv.line((0, -10), (0, 12), "dim"); cv.line((Dl, -10), (Dl, 12), "dim")
    arrow_line(cv, (Dl / 2, 4), (0, 4), kind="dim", size=5); arrow_line(cv, (Dl / 2, 4), (Dl, 4), kind="dim", size=5)
    cv.text((Dl / 2, -2), "length", 7)
    items.append(cv.item("dim-line", "Dimension line", "Extension lines, dimension line with arrowheads and a label. Rotate 90° for a vertical dimension; unlink (Shift+Alt+D) to edit the label."))
    for a in ANGLES:
        items.append(angle_item(a))
    cv = Cv(); cv.line((0, 0), (S * 0.5, 0), "main"); cv.line((0, 0), (0, -S * 0.5), "main"); cv.poly([(8, 0), (8, -8), (0, -8)], "ink", close=False)
    items.append(cv.item("mark-right-angle", "Mark · right angle", "Two rays with a right-angle square."))
    for n in (1, 2, 3):
        cv = Cv(); cv.line((0, 0), (L * 0.7, 0), "main")
        for i in range(n):
            x = L * 0.35 + (i - (n - 1) / 2) * 5
            cv.line((x - 1.5, -5), (x + 1.5, 5), INK)
        items.append(cv.item(f"mark-equal-{n}", f"Mark · equal length ({n} tick{'s' if n > 1 else ''})", "Short ticks across a line mark segments of equal length."))
    for n in (1, 2):
        cv = Cv(); cv.line((0, 0), (L * 0.7, 0), "main")
        for i in range(n):
            x = L * 0.35 + (i - (n - 1) / 2) * 7
            cv.poly([(x - 2.5, -4), (x + 2.5, 0), (x - 2.5, 4)], "ink", close=False)
        items.append(cv.item(f"mark-parallel-{n}", f"Mark · parallel ({'>' * n})", "Chevrons on lines mark them as parallel."))
    cv = Cv(); cv.line((-9, 0), (9, 0), "dash"); cv.line((0, -9), (0, 9), "dash"); cv.circle((0, 0), 5, "ink")
    items.append(cv.item("mark-centre", "Mark · centre point", "Circle and crosshair marking a centre."))
    cv = Cv(); cv.line((0, 0), (L * 0.9, 0), "dashdot")
    items.append(cv.item("mark-centre-line", "Line · centre line (dash-dot)", "Dash-dot centre line."))
    cv = Cv(); cv.line((0, 0), (L * 0.9, 0), "dash")
    items.append(cv.item("mark-construction-line", "Line · construction (dashed)", "Dashed construction line."))
    cv = Cv(); cv.poly([(3, 0), (0, 0), (0, L * 0.6), (3, L * 0.6)], "ink", close=False)
    items.append(cv.item("mark-bracket", "Mark · bracket", "Square bracket spanning a group."))
    cv = Cv(); cv.path(f"M 0 0 C 0 -7 {fmt(L*.2)} -5 {fmt(L*.3)} -8 C {fmt(L*.4)} -5 {fmt(L*.6)} -7 {fmt(L*.6)} 0", INK); cv._b(0, -9); cv._b(L * .6, 1)
    items.append(cv.item("mark-brace", "Mark · brace", "Curly brace spanning a group."))
    cv = Cv(); cv.poly([(0, 0), (L * 0.35, -L * 0.3), (L * 0.35 + 14, -L * 0.3)], "ink", close=False); cv.dot((0, 0), 2)
    cv.text((L * 0.35 + 16, -L * 0.3 + 2.5), "label", 7.5, "start")
    items.append(cv.item("mark-leader", "Mark · leader with label", "Leader line with a dot and label. Unlink (Shift+Alt+D) to edit the word."))
    cv = Cv(); cv.dot((0, 0), 2.6); items.append(cv.item("point-dot", "Point · dot", "Filled point."))
    cv = Cv(); cv.circle((0, 0), 3.2, "ink"); items.append(cv.item("point-ring", "Point · ring", "Open point."))
    cv = Cv(); cv.line((-4, 0), (4, 0), "ink"); cv.line((0, -4), (0, 4), "ink"); items.append(cv.item("point-plus", "Point · plus", "Plus marker."))
    cv = Cv(); cv.line((-3.5, -3.5), (3.5, 3.5), "ink"); cv.line((-3.5, 3.5), (3.5, -3.5), "ink"); items.append(cv.item("point-cross", "Point · cross", "Cross marker."))
    cv = Cv(); cv.dot((0, 0), 3.0, t.C_GOLD); cv.circle((0, 0), 6, "gold"); items.append(cv.item("point-focus", "Point · focus (gold)", "Gold point with ring, to highlight an intersection."))
    return items


# Pieces that would only be a rotation or reflection of another piece in the library.
DROP = {"geo-tri-quarters-medial",       # identical to tri-sub-4
        "geo-sq-thirds-h",               # sq-thirds-v rotated 90 degrees
        "geo-poly-6-flat", "geo-poly-8-flat",   # poly-6 / poly-8 rotated
        "geo-grid-isometric",            # grid-triangular rotated 90 degrees
        "geo-grid-honeycomb-pointy"}     # grid-honeycomb rotated 30 degrees


def symbol_items():
    items = []
    for fn in (tri_items, rect_items, circle_items, polygon_items, star_items, golden_items, root_items,
               canon_items, sacred_items, grid_items, annotation_items):
        items += fn()
    items = [i for i in items if i[0] not in DROP]
    ids = [i[0] for i in items]
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    return items


DESCRIPTION = ("Exact construction geometry: triangles divided into equal parts, triangle centres, squares, circles, "
               "polygons and stars, golden-ratio and root rectangles, book-page canons, sacred geometry, grids and annotation marks.")

if __name__ == "__main__":
    its = symbol_items()
    print(len(its))
