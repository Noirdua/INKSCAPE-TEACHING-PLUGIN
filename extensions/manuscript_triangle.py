#!/usr/bin/env python3
"""Extensions > Manuscript > Geometry > Triangle Constructions...

Draws a triangle and, on request, the classical constructions on it:

  Triangle   equilateral, scalene, right 3-4-5, 30-60-90, 45-45-90,
             golden (36-72-72)    -- sized by the length of the BASE (side BC).
  Divide     in halves (median, or equal-area parallel line), N equal parts
             as a fan from the apex, N equal-AREA strips parallel to the
             base (cut at height*sqrt(k/N)), N x N small triangles, or three
             parts from the centroid.
  Centres    medians + centroid, altitudes + orthocentre, angle bisectors +
             incentre, perpendicular bisectors + circumcentre, incircle,
             circumcircle, medial triangle, Euler line (O, G, H).

Everything is drawn as thin lines in one group; each family of lines is its
own path so it can be restyled or deleted on its own.
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect, PHI, centroid, dist, lerp

SQ3 = math.sqrt(3)


def triangle_points(kind, b):
    """Vertices A (apex), B (left), C (right) for a base of length b (y down)."""
    if kind == "scalene":
        return (0.42 * b, 0.0), (0.0, 0.80 * b), (b, 0.66 * b)
    if kind == "right345":
        k = b / 3.0
        return (0.0, 0.0), (0.0, 4 * k), (3 * k, 4 * k)
    if kind == "t306090":
        return (0.0, 0.0), (0.0, b * SQ3), (b, b * SQ3)
    if kind == "t454590":
        return (0.0, 0.0), (0.0, b), (b, b)
    if kind == "golden":
        hh = math.sqrt(PHI ** 2 - 0.25) * b
        return (b / 2, 0.0), (0.0, hh), (b, hh)
    h = b * SQ3 / 2
    return (b / 2, 0.0), (0.0, h), (b, h)


def circumcentre(p, q, r):
    ax, ay = p
    bx, by = q
    cx, cy = r
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    return (ux, uy)


def foot(p, q, r):
    """Foot of the perpendicular from p onto line qr."""
    dx, dy = r[0] - q[0], r[1] - q[1]
    k = ((p[0] - q[0]) * dx + (p[1] - q[1]) * dy) / (dx * dx + dy * dy)
    return (q[0] + k * dx, q[1] + k * dy)


def bisector_foot(V, X, Y):
    """Point where the bisector of the angle at V meets side XY."""
    lx, ly = dist(V, X), dist(V, Y)
    return lerp(X, Y, lx / (lx + ly))


class Triangle(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="equilateral")
        pars.add_argument("--size", type=float, default=2.0)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--division", default="none")
        pars.add_argument("--parts", type=int, default=3)
        for n in ("medians", "altitudes", "bisectors", "perp_bisectors", "incircle", "circumcircle",
                  "medial", "euler", "labels"):
            pars.add_argument("--" + n, type=inkex.Boolean, default=False)
        self.add_style_arguments(pars)

    def draw(self):
        o = self.options
        b = mc.to_user(self.svg, o.size, o.unit)
        A, B, C = triangle_points(o.kind, b)
        pen = self.make_pen(ref=b)
        n = max(2, o.parts)
        G = centroid(A, B, C)
        mid = {"a": lerp(B, C, .5), "b": lerp(C, A, .5), "c": lerp(A, B, .5)}

        # --- division ---------------------------------------------------
        if o.division == "halves_median":
            pen.line(A, mid["a"])
        elif o.division == "halves_parallel":
            k = math.sqrt(.5)
            pen.line(lerp(A, B, k), lerp(A, C, k))
        elif o.division == "fan":
            pen.lines([(A, lerp(B, C, i / n)) for i in range(1, n)])
        elif o.division == "strips":
            pen.lines([(lerp(A, B, math.sqrt(i / n)), lerp(A, C, math.sqrt(i / n))) for i in range(1, n)])
        elif o.division == "small":
            P = [A, B, C]
            segs = []
            for i in range(3):
                V, X, Y = P[i], P[(i + 1) % 3], P[(i + 2) % 3]
                for k in range(1, n):
                    segs.append((lerp(V, X, k / n), lerp(V, Y, k / n)))
            pen.lines(segs)
        elif o.division == "centroid":
            pen.lines([(G, A), (G, B), (G, C)])
            pen.dot(G)

        # --- centres ----------------------------------------------------
        O = circumcentre(A, B, C)
        la, lb, lc = dist(B, C), dist(C, A), dist(A, B)
        I = ((la * A[0] + lb * B[0] + lc * C[0]) / (la + lb + lc), (la * A[1] + lb * B[1] + lc * C[1]) / (la + lb + lc))
        r_in = abs((B[0] - A[0]) * (A[1] - I[1]) - (A[0] - I[0]) * (B[1] - A[1])) / lc
        H = (A[0] + B[0] + C[0] - 2 * O[0], A[1] + B[1] + C[1] - 2 * O[1])
        if o.medians:
            pen.lines([(A, mid["a"]), (B, mid["b"]), (C, mid["c"])], "thin")
            pen.dot(G)
        if o.altitudes:
            for V, X, Y in ((A, B, C), (B, C, A), (C, A, B)):
                F = foot(V, X, Y)
                pen.line(V, F, "thin")
                # right-angle mark at the foot (skipped if the foot is outside the side)
                far = Y if dist(F, Y) > dist(F, X) else X
                if min(dist(F, X), dist(F, Y)) > 1e-6 and dist(V, F) > 1e-6:
                    pen.right_angle(F, (V[0] - F[0], V[1] - F[1]), (far[0] - F[0], far[1] - F[1]), b * 0.04)
            pen.dot(H)
        if o.bisectors:
            pen.lines([(A, bisector_foot(A, B, C)), (B, bisector_foot(B, C, A)), (C, bisector_foot(C, A, B))],
                      "help" if o.incircle else "thin")
            pen.dot(I)
        if o.perp_bisectors:
            for P1, P2, M in ((B, C, mid["a"]), (C, A, mid["b"]), (A, B, mid["c"])):
                dx, dy = O[0] - M[0], O[1] - M[1]
                L = math.hypot(dx, dy)
                if L > 1e-6:
                    ux, uy = dx / L, dy / L
                    pen.line((M[0] - ux * b * 0.08, M[1] - uy * b * 0.08), O, "thin")
                    pen.right_angle(M, (ux, uy), (P2[0] - P1[0], P2[1] - P1[1]), b * 0.035)
                else:
                    pen.dot(M)
            pen.dot(O)
        if o.incircle:
            pen.circle(I, r_in, "thin")
            pen.dot(I)
        if o.circumcircle:
            pen.circle(O, dist(O, A), "help")
            pen.dot(O)
        if o.medial:
            pen.poly([mid["a"], mid["b"], mid["c"]], "thin")
        if o.euler:
            pen.line(O, H, "thin")
            pen.dot(G, kind="gold")
            pen.dot(O)
            pen.dot(H)
            if dist(O, H) > b * 0.03:
                pen.text((O[0] - b * 0.05, O[1] - b * 0.03), "O", anchor="end")
                pen.text((G[0] + b * 0.04, G[1] + b * 0.06), "G", anchor="start")
                pen.text((H[0] + b * 0.04, H[1] - b * 0.03), "H", anchor="start")

        # --- outline last (on top) and right-angle marks -----------------
        pen.poly([A, B, C], "main")
        if o.kind in ("right345", "t306090", "t454590"):
            pen.right_angle(B, (0, -1), (1, 0), b * 0.06, "ink")
        if o.labels:
            off = b * 0.06
            pen.text((A[0], A[1] - off * 0.5), "A")
            pen.text((B[0] - off, B[1] + off * 0.2), "B", anchor="end")
            pen.text((C[0] + off, C[1] + off * 0.2), "C", anchor="start")
        self.finish(pen, "Triangle - %s" % o.kind)


if __name__ == "__main__":
    Triangle().run()
