#!/usr/bin/env python3
"""Extensions > Manuscript > Geometry > Page Canon & Villard...

Book-design page constructions, sized by the PAGE HEIGHT:

  Page canon (Van de Graaf / Tschichold): one page or a double-page spread
     in the proportion you choose (2:3, 3:4, golden 1:1.618, 1:1.414, 1:1),
     with the text block at inner margin W/9, top H/9, outer 2W/9, bottom
     2H/9 (margins inner : top : outer : bottom = 2 : 3 : 4 : 6 on a 2:3
     page).  Options: Van de Graaf diagonals, the 9 x 9 grid, margin
     dimension marks.
  Villard diagram: divide a width into N equal parts with a ruler-free
     construction (diagonals and lines from the top corners).
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect, PHI

RATIOS = {"0.6667": 2 / 3.0, "0.75": 0.75, "0.618": 1 / PHI, "0.7071": 1 / math.sqrt(2), "1": 1.0}


def box(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


class PageCanon(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="canon")
        pars.add_argument("--height", type=float, default=4.0)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--ratio", default="0.6667")
        pars.add_argument("--spread", type=inkex.Boolean, default=True)
        pars.add_argument("--diagonals", type=inkex.Boolean, default=True)
        pars.add_argument("--grid9", type=inkex.Boolean, default=False)
        pars.add_argument("--block", type=inkex.Boolean, default=True)
        pars.add_argument("--dims", type=inkex.Boolean, default=False)
        pars.add_argument("--parts", type=int, default=5)
        self.add_style_arguments(pars)

    def draw(self):
        o = self.options
        H = mc.to_user(self.svg, o.height, o.unit)
        W = H * RATIOS.get(o.ratio, 2 / 3.0)
        pen = self.make_pen(ref=H)

        if o.kind == "villard":
            n = max(2, min(24, o.parts))
            hw, hh = W, H
            pen.line((0, hh), (hw, 0), "help")
            for k in range(int(math.ceil(n / 2.0)), n):
                y1 = hh * (n - k) / float(k)
                if y1 <= hh + 1e-9:
                    pen.line((0, 0), (hw, y1), "help")
                    pen.line((hw, 0), (0, y1), "help")
            for j in range(1, n):
                pen.line((hw * j / n, 0), (hw * j / n, hh), "thin")
            pen.poly(box(0, 0, hw, hh), "main")
            self.finish(pen, "Villard diagram - %d parts" % n)
            return

        pages = 2 if o.spread else 1
        # left page text block (inner margin on the RIGHT of the left page)
        block_l = box(2 * W / 9, H / 9, 6 * W / 9, 6 * H / 9)
        block_r = box(W + W / 9, H / 9, 6 * W / 9, 6 * H / 9)
        if o.grid9:
            for p in range(pages):
                x0 = p * W
                pen.lines([((x0 + i * W / 9, 0), (x0 + i * W / 9, H)) for i in range(1, 9)]
                          + [((x0, i * H / 9), (x0 + W, i * H / 9)) for i in range(1, 9)], "help")
        if o.diagonals:
            pen.lines([((0, H), (W, 0)), ((0, 0), (W, H))], "help")
            if o.spread:
                pen.lines([((W, H), (2 * W, 0)), ((W, 0), (2 * W, H)), ((0, 0), (2 * W, H)), ((0, H), (2 * W, 0))], "help")
        if o.block:
            pen.poly(block_l, "thin")
            for p in block_l:
                pen.dot(p)
            if o.spread:
                pen.poly(block_r, "thin")
                for p in block_r:
                    pen.dot(p)
        if o.dims:
            yb = H + H * 0.03
            tick = H * 0.01
            for x0, x1, lab in ((0, 2 * W / 9, "4"), (2 * W / 9, 8 * W / 9, ""), (8 * W / 9, W, "2")):
                pen.line((x0, yb), (x1, yb), "dim")
                pen.line((x0, yb - tick), (x0, yb + tick), "dim")
                pen.line((x1, yb - tick), (x1, yb + tick), "dim")
                if lab:
                    pen.text(((x0 + x1) / 2, yb + pen.font * 1.1), lab)
            xl = -H * 0.03
            for y0, y1, lab in ((0, H / 9, "3"), (H / 9, 7 * H / 9, ""), (7 * H / 9, H, "6")):
                pen.line((xl, y0), (xl, y1), "dim")
                pen.line((xl - tick, y0), (xl + tick, y0), "dim")
                pen.line((xl - tick, y1), (xl + tick, y1), "dim")
                if lab:
                    pen.text((xl - pen.font * 0.5, (y0 + y1) / 2 + pen.font * 0.3), lab, anchor="end")
        for p in range(pages):
            pen.poly(box(p * W, 0, W, H), "main")
        self.finish(pen, "Page canon %s" % ("spread" if o.spread else "page"))


if __name__ == "__main__":
    PageCanon().run()
