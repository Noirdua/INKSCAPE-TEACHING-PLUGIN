#!/usr/bin/env python3
"""Extensions > Manuscript > Cells and Teaching > Cell Grid...

Draws a rows x columns grid of practice cells.  The cell size defaults to one
manuscript cell (11/36 in) but can be set in inches, mm, px or cells.

Kinds
  plain           simple square cells (optionally 3 squares tall, "model rows")
  writing         the solid cells used on the Manuscript front page, with midlines
  tracing         dashed light cells for a grey guide letter
  vowel           Hebrew vowel cells: mark band above and below a 1.25-square body
  vowel (wide)    Arabic harakat cells: 2-square body with mark bands
  fine drawing    quarter-cell drawing grid (the drawing gutters and tiles)

"Padded" adds the shared half-cell guide band above and below each block
(ascender / descender room), as on the templates.  "Tall rows" makes each row
3 squares high with the baseline at 2/3 of the row.
"""
import inkex
from inkex import Color

import manuscript_common as mc
import manuscript_pieces as pc


class CellGrid(mc.ManuscriptEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="plain")
        pars.add_argument("--rows", type=int, default=10)
        pars.add_argument("--cols", type=int, default=12)
        pars.add_argument("--cell", type=float, default=1.0)
        pars.add_argument("--unit", default="cells")
        pars.add_argument("--cell_width", type=int, default=1)
        pars.add_argument("--tall", type=inkex.Boolean, default=False)
        pars.add_argument("--padded", type=inkex.Boolean, default=False)
        pars.add_argument("--line_width", type=float, default=0.75)
        pars.add_argument("--border_width", type=float, default=1.5)
        pars.add_argument("--colour", type=mc.parse_colour, default=Color("#6E7F94"))
        pars.add_argument("--guide_colour", type=mc.parse_colour, default=Color("#B9C3D0"))

    def draw(self):
        o = self.options
        rows, cols = max(1, o.rows), max(1, o.cols)
        n = max(1, min(12, o.cell_width))
        cw = mc.to_user(self.svg, o.cell, o.unit)        # one square
        centre = mc.anchor_point(self)
        kind = o.kind

        if kind == "plain":
            rh = cw * (3 if o.tall else 1)
            lw = mc.to_user(self.svg, o.line_width, "px")
            bw = mc.to_user(self.svg, o.border_width, "px")
            W, H = cols * cw * n, rows * rh
            grp = mc.build_grid(centre.x - W / 2.0, centre.y - H / 2.0, cols, rows, cw * n, rh, o.tall, lw, bw,
                                o.colour, o.guide_colour)
            label = "Cell grid %d x %d (%s)" % (rows, cols, "tall rows" if o.tall else "square cells")
        else:
            S = cw / pc.U
            bits = []
            if kind in ("writing", "tracing"):
                if o.tall:
                    for r in range(rows):
                        w, h, b, _ = pc.tall_cells(cols * n if n == 1 else n, 3, kind=kind, merged=(n > 1))
                        if n == 1:
                            bits.append('<g transform="translate(0,%s)">%s</g>' % (pc.fmt(r * 3 * pc.U), "".join(b)))
                        else:
                            for c in range(cols):
                                bits.append('<g transform="translate(%s,%s)">%s</g>' % (
                                    pc.fmt(c * n * pc.U), pc.fmt(r * 3 * pc.U), "".join(b)))
                            w = cols * n * pc.U
                    W, H = cols * n * pc.U, rows * 3 * pc.U
                elif n == 1:
                    W, H, b, _ = pc.cells_block(cols, rows, padded=o.padded, kind=kind, merged=False)
                    bits += b
                else:
                    pitch = 1.5 if o.padded else 1.0
                    for r in range(rows):
                        for c in range(cols):
                            w, h, b, _ = pc.cells_block(n, 1, padded=o.padded, kind=kind, merged=True)
                            bits.append('<g transform="translate(%s,%s)">%s</g>' % (
                                pc.fmt(c * n * pc.U), pc.fmt(r * pitch * pc.U), "".join(b)))
                    W = cols * n * pc.U
                    H = (rows * pitch + (0.5 if o.padded else 0.0)) * pc.U
                label = "%s grid %d x %d" % (kind.capitalize(), rows, cols)
            elif kind in ("vowel", "vowel_tracing", "vowel_wide", "vowel_wide_tracing"):
                wide = "wide" in kind
                trace = "tracing" in kind
                cwv = (2 if wide else 1) * pc.U * n
                body, band = (2 * pc.U, 0.60 * pc.U) if wide else (1.25 * pc.U, 0.70 * pc.U)
                H = 0.0
                for r in range(rows):
                    w, h, b = pc.vowel_cells(cols, cwv, "tracing" if trace else "writing", body=body, band=band)
                    bits.append('<g transform="translate(0,%s)">%s</g>' % (pc.fmt(H), "".join(b)))
                    H += h
                W = cols * cwv
                label = "Vowel cells %d x %d%s" % (rows, cols, " (wide)" if wide else "")
            elif kind == "fine":
                W, H = cols * n * pc.U, rows * pc.U
                bits += pc.fine_grid(W, H)
                label = "Fine drawing grid"
            else:
                raise inkex.AbortExtension("Unknown grid kind: %s" % kind)
            grp = mc.markup_group(bits, centre.x - W * S / 2.0, centre.y - H * S / 2.0, S)

        mc.place(self, grp, label)
        grp.set("id", self.svg.get_unique_id("cell_grid"))


if __name__ == "__main__":
    CellGrid().run()
