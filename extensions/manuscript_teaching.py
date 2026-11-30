#!/usr/bin/env python3
"""Extensions > Manuscript > Cells and Teaching > Teaching Piece...

One extension for the small classroom pieces that used to be symbols:

  stroke marker (numbered circle, optional filled) | letter model (big glyph
  square + practice strip, optional letter) | checkbox | 3 stars | 3 smileys |
  scale 1-5 | teacher note box | lesson header bar | dictation lines |
  matching column | direction marker (RTL/LTR) | rubric cell or rubric row | stamp circle

"Size of one square" scales the piece (default 1 cell = 11/36 in).  Text
parts (marker number, note title, letter) are normal text objects.
Straight and curved stroke arrows are made with Angle Line (use Bend).
"""
import inkex

import manuscript_common as mc
import manuscript_pieces as pc

U = pc.U


def piece_group(ext, bits, w, h, S, label):
    """Place pieces (drawn at the template unit) centred, scaled by S."""
    c = mc.anchor_point(ext)
    grp = mc.markup_group(bits, c.x - w * S / 2.0, c.y - h * S / 2.0, S)
    mc.place(ext, grp, label)
    grp.set("id", ext.svg.get_unique_id("manuscript_piece"))
    return grp


def shifted(bits, x, y):
    return ['<g transform="translate(%s,%s)">%s</g>' % (pc.fmt(x), pc.fmt(y), "".join(bits))]


class Teaching(mc.ManuscriptEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="marker")
        pars.add_argument("--text", default="1")
        pars.add_argument("--count", type=int, default=5)
        pars.add_argument("--flag", type=inkex.Boolean, default=False)
        pars.add_argument("--width", type=float, default=8.0)
        pars.add_argument("--height", type=float, default=4.0)
        pars.add_argument("--cell", type=float, default=1.0)
        pars.add_argument("--unit", default="cells")

    def draw(self):
        o = self.options
        S = mc.to_user(self.svg, o.cell, o.unit) / U
        k = o.kind
        n = max(1, min(40, o.count))
        W, w_, h_ = None, max(1.0, o.width) * U, max(1.0, o.height) * U
        txt = o.text or "#"
        if k == "marker":
            r = 0.32 * U
            W, H, bits, label = 2 * r, 2 * r, pc.marker(txt, r=r, filled=o.flag), "Stroke marker"
        elif k == "letter_model":
            gw, gh, gb, _ = pc.cells_block(1, 1, u=4 * U, padded=False, kind="writing")
            pw, ph, pb, _ = pc.cells_block(4, 1, padded=True, kind="writing")
            bits = gb + [pc.rect(0, 0, 4 * U, 4 * U, stroke=pc.C_OUTER, sw=pc.SW_OUTER)]
            if o.text.strip() and o.text != "1":
                bits.append(pc.text(2 * U, 2.9 * U, txt, size=3 * U, fill=pc.C_TITLE, anchor="middle"))
            bits += shifted(pb, 0, 4 * U + 0.25 * U)
            W, H, label = 4 * U, 4 * U + 0.25 * U + ph, "Letter model"
        elif k == "checkbox":
            W = H = 0.5 * U
            bits, label = pc.checkbox(), "Checkbox"
        elif k == "stars":
            W, H, bits, label = 3 * U, U, pc.stars3(), "3 stars"
        elif k == "smileys":
            W, H, bits, label = 3 * U, U, pc.smileys3(), "Smileys"
        elif k == "scale":
            W, H, bits, label = 5 * U, U, pc.scale_1_to_5(), "Scale 1-5"
        elif k == "note":
            W, H, bits, label = w_, h_, pc.note_box(w=w_, h=h_, title=o.text if o.text != "1" else "Teacher note"), "Note box"
        elif k == "header":
            W, H = 32 * U, 1.5 * U
            bits = pc.header_bar(0, 0, W, [("Lesson #", 0.9), ("Date", 1.4), ("Student", 2.4), ("Script", 1.6),
                                           ("Focus letters", 2.4)])
            label = "Lesson header"
        elif k == "dictation":
            W, H = 14 * U, n * 1.5 * U
            bits = []
            for i in range(n):
                bits += shifted(pc.dictation_line(14 * U, number=(i + 1) if o.flag else None), 0, i * 1.5 * U)
            label = "Dictation lines"
        elif k == "matching":
            W, H, bits, label = 10 * U, n * 1.5 * U, pc.matching_column(n), "Matching column"
        elif k == "direction":
            W, H, bits, label = 3 * U, U, pc.direction_marker(not o.flag), "Direction marker"
        elif k == "rubric":
            if n <= 1:
                W, H, bits, label = 3 * U, 1.5 * U, pc.rubric_cell(), "Rubric cell"
            else:
                levels = min(n, 8)
                W, H = (6 + 3 * levels) * U, 1.5 * U
                bits = [pc.rect(0, 0, 6 * U, 1.5 * U, fill=pc.C_HEAD, stroke=pc.C_BORDER, sw=pc.SW_BOX)]
                for i in range(levels):
                    bits += shifted(pc.rubric_cell(), 6 * U + i * 3 * U, 0)
                    bits.append(pc.text(6 * U + i * 3 * U + 3 * U - 5, 10, str(i + 1), size=6.5 * pc.PT,
                                        fill=pc.C_LABEL, anchor="end", weight="700"))
                label = "Rubric row"
        elif k == "stamp":
            W = H = 2.5 * U
            bits, label = pc.stamp_circle(), "Stamp circle"
        else:
            raise inkex.AbortExtension("Unknown piece: %s" % k)
        piece_group(self, bits, W, H, S, label)


if __name__ == "__main__":
    Teaching().run()
