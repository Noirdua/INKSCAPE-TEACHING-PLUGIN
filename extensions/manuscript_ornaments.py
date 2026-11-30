#!/usr/bin/env python3
"""Extensions > Manuscript > Cells and Teaching > Ornaments...

Decorative pieces for manuscript pages: initial box | illuminated frame |
corner flourish | fleuron | divider | margin vine.

"Size" is in squares (1 square = 11/36 in at the default scale): the side of a
box/frame/flourish, the width of a divider, the height of a vine.  Flip H / V
mirrors a corner flourish so one piece serves all four corners.
"""
import inkex

import manuscript_common as mc
import manuscript_pieces as pc
from manuscript_teaching import piece_group

U = pc.U


class Ornaments(mc.ManuscriptEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="initial")
        pars.add_argument("--size", type=float, default=3.0)
        pars.add_argument("--flip_h", type=inkex.Boolean, default=False)
        pars.add_argument("--flip_v", type=inkex.Boolean, default=False)
        pars.add_argument("--cell", type=float, default=1.0)
        pars.add_argument("--unit", default="cells")

    def draw(self):
        o = self.options
        S = mc.to_user(self.svg, o.cell, o.unit) / U
        s = max(0.3, o.size) * U
        k = o.kind
        if k == "initial":
            W = H = s
            bits, label = pc.initial_box(s), "Initial box"
        elif k == "illuminated":
            W = H = s
            bits, label = pc.illuminated_frame(s), "Illuminated frame"
        elif k == "corner":
            W = H = s
            bits = pc.flipped(pc.corner_flourish(s), s, s, o.flip_h, o.flip_v)
            label = "Corner flourish"
        elif k == "fleuron":
            W = H = s
            bits, label = pc.fleuron(s), "Fleuron"
        elif k == "divider":
            W, H = s, 0.6 * U
            bits, label = pc.divider(s), "Divider"
        elif k == "vine":
            W, H = 1.5 * U, s
            bits, label = pc.margin_vine(h=s), "Margin vine"
        else:
            raise inkex.AbortExtension("Unknown ornament: %s" % k)
        piece_group(self, bits, W, H, S, label)


if __name__ == "__main__":
    Ornaments().run()
