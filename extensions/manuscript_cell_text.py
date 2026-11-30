#!/usr/bin/env python3
"""Extensions > Manuscript > Cells and Teaching > Cell Text...

Type a word or phrase; each character is placed, centred, in its own cell of
a practice grid.  Meant for Hebrew, Arabic, Greek, Latin, numerals ... but any
text works.  It replaces the old "generic # cell" symbols.

INPUT   Type the letters directly, or choose a script under "Type with Latin
        keys" and write e.g. shalom for the Hebrew word.  (The Letter Keyboard
        extension is the point-and-click way to enter text.)
LAYOUT  * One letter per cell
        * One word per box (the word is a single text, so Arabic stays joined)
        * Arabic letter forms: every letter on its own row of four cells:
          isolated | final | medial | initial
STYLE   plain lines, "writing" cells and "tracing" cells exactly as in the
        Manuscript templates (optionally with the shared half-cell padding),
        1-8 squares per cell (use 2-4 for numerals), 3-row tall cells,
        faint "tracing" letters, and a small romanisation under each letter.
Right-to-left: the first character goes in the RIGHT-most cell.
A letter followed by combining marks (Hebrew points, harakat, accents) stays
in one cell.  A space leaves an empty cell; type \\n for a new row.
Every letter is a normal <text> object: click it to edit afterwards.
"""
import unicodedata

import inkex
from inkex import Color

import manuscript_common as mc
import manuscript_keys as keys
import manuscript_pieces as pc

FORM_LABELS = ["Isolated", "Final", "Medial", "Initial"]
TRACE_GREY = "#B9C3D0"


def clusters(text):
    """Split ``text`` into display units: one base character together with
    any combining marks that follow it.  '\\n' is its own unit."""
    out = []
    for ch in text:
        combining = unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me")
        if combining and out and out[-1] != "\n":
            out[-1] += ch
        else:
            out.append(ch)
    return out


class LayoutError(ValueError):
    """Raised by compute_layout() when there is nothing to lay out."""


class Item(object):
    """One character cell.  All positions are in squares, measured from the
    top-left corner of the whole grid (the Insert step multiplies by the cell
    size and adds the grid origin; the Letter Keyboard preview draws them
    directly, so the preview and the inserted drawing cannot disagree)."""
    __slots__ = ("row", "col", "cc", "text", "label", "cx", "base", "label_y")

    def __init__(self, row, col, cc, text, label, cx, base, label_y):
        self.row, self.col, self.cc, self.text, self.label = row, col, cc, text, label
        self.cx, self.base, self.label_y = cx, base, label_y


class Layout(object):
    """Result of compute_layout(): geometry in squares, no drawing."""

    def summary(self):
        cells, rows = self.rows * self.ncols, self.rows
        return "%d %s, %d %s" % (cells, "cell" if cells == 1 else "cells", rows, "row" if rows == 1 else "rows")


def compute_layout(raw_text, layout="letters", script="none", cols=10, cell_width=1, rtl=False, tall=False,
                   style="plain", padded=False, labels=False, font_size=0.85, font="auto"):
    """Lay the characters of ``raw_text`` out on a (row, column) grid.

    This is the single layout routine behind Cell Text, Insert in the Letter
    Keyboard and the keyboard's live preview.  Returns a Layout whose ``items``
    carry positions in squares; raises LayoutError if there is nothing to show."""
    text = (raw_text or "").replace("\\n", "\n")
    if not text.strip():
        raise LayoutError("type some text first.")
    if script and script != "none":
        text = keys.transliterate(text, script)
    n = max(1, min(12, int(cell_width)))
    if layout == "forms":
        items = [c for c in clusters(text) if c.strip() and c != "\n"]
        if not items:
            raise LayoutError("no letters to show.")
        placed = []
        for r, cl in enumerate(items):
            for c, f in enumerate(keys.arabic_forms(cl)):
                placed.append((r, c, f, FORM_LABELS[c]))
        rows, ncols, words = len(items), 4, False
        rtl = True if rtl or all("\u0600" <= (c[0]) <= "\u06ff" for c in items) else rtl
    elif layout == "words":
        ws = [w for w in text.replace("\n", " ").split(" ") if w]
        placed = [(r, 0, w, "") for r, w in enumerate(ws)]
        rows, ncols, words = len(ws), 1, True
        n = max(2, max(len(clusters(w)) for w in ws) + 1, n)
    else:
        cols = max(1, int(cols))
        placed, row, col = [], 0, 0
        for cl in clusters(text):
            if cl == "\n":
                row, col = row + 1, 0
                continue
            if col >= cols:
                row, col = row + 1, 0
            lab = keys.romanize(cl) if labels and cl.strip() else ""
            placed.append((row, col, cl, lab))
            col += 1
        rows = row + 1
        ncols = cols if rows > 1 else max(1, len(placed))
        words = False

    L = Layout()
    piece_style = style in ("writing", "tracing")
    L.style, L.rows, L.ncols, L.n, L.rtl, L.words, L.tall = style, rows, ncols, n, bool(rtl), words, bool(tall)
    L.padded = bool(padded and piece_style and not tall)
    L.body_h = 3.0 if tall else 1.0
    L.band = 0.0 if (L.padded or not labels and layout != "forms") else 0.6
    L.pitch = pitch = 1.5 if L.padded else L.body_h + L.band
    top_off = 0.5 if L.padded else 0.0                  # body top inside a row piece, in squares
    L.width = ncols * n
    L.height = rows * pitch + (0.5 if L.padded else 0.0)
    L.size = font_size
    L.base_in_body = 2.0 if tall else 0.76               # baseline below the top of the body, in squares
    L.fam = keys.font_family(font, "".join(p[2] for p in placed))
    L.trace_letters_ok = True
    L.kind = style
    if style == "plain":
        L.plain_blocks = ([(r * pitch, 1) for r in range(rows)] if L.band else [(0.0, rows)])
    else:
        L.plain_blocks = []
    L.items = []
    for r, c, cl, lab in placed:
        cc = (ncols - 1 - c) if L.rtl else c             # RTL: mirror columns
        body_top = r * pitch + top_off
        L.items.append(Item(r, c, cc, cl, lab, (cc + 0.5) * n, body_top + L.base_in_body, body_top + L.body_h + 0.38))
    return L


def grid_markup(L):
    """SVG markup (px at the template unit U) of the writing / tracing cells of a Layout.
    Used by Insert (scaled into the drawing) and by the keyboard preview (drawn with cairo)."""
    pitch, n, ncols, kind = L.pitch, L.n, L.ncols, L.style
    bits_all = []
    for r in range(L.rows):
        ry = r * pitch * pc.U
        if n == 1:
            if L.tall:
                _w, _h, bits, _b = pc.tall_cells(ncols, 3, kind=kind, merged=False)
            else:
                _w, _h, bits, _b = pc.cells_block(ncols, 1, padded=L.padded, kind=kind, merged=False)
            bits_all.append('<g transform="translate(0,%s)">%s</g>' % (pc.fmt(ry), "".join(bits)))
        else:
            for c in range(ncols):
                if L.tall:
                    _w, _h, bits, _b = pc.tall_cells(n, 3, kind=kind, merged=True)
                else:
                    _w, _h, bits, _b = pc.cells_block(n, 1, padded=L.padded, kind=kind, merged=True)
                bits_all.append('<g transform="translate(%s,%s)">%s</g>' % (
                    pc.fmt(c * n * pc.U), pc.fmt(ry), "".join(bits)))
    return bits_all


class CellText(mc.ManuscriptEffect):
    def add_arguments(self, pars):
        pars.add_argument("--text", default="")
        pars.add_argument("--script", default="none")
        pars.add_argument("--layout", default="letters")
        pars.add_argument("--font", default="auto")
        pars.add_argument("--font_size", type=float, default=0.85)
        pars.add_argument("--cols", type=int, default=10)
        pars.add_argument("--cell_width", type=int, default=1)
        pars.add_argument("--rtl", type=inkex.Boolean, default=False)
        pars.add_argument("--tall", type=inkex.Boolean, default=False)
        pars.add_argument("--style", default="plain")
        pars.add_argument("--padded", type=inkex.Boolean, default=False)
        pars.add_argument("--trace_letters", type=inkex.Boolean, default=False)
        pars.add_argument("--labels", type=inkex.Boolean, default=False)
        pars.add_argument("--cell", type=float, default=1.0)
        pars.add_argument("--unit", default="cells")
        pars.add_argument("--text_colour", type=mc.parse_colour, default=Color("#243140"))
        pars.add_argument("--grid_colour", type=mc.parse_colour, default=Color("#6E7F94"))
        # old option name, kept so saved presets still load
        pars.add_argument("--draw_cells", type=inkex.Boolean, default=True)

    # ------------------------------------------------------------------
    def draw(self):
        self.build_from(self.options.text)

    def layout_options(self):
        """The options compute_layout() needs, taken from the parsed arguments."""
        o = self.options
        return dict(layout=o.layout, script=o.script, cols=o.cols, cell_width=o.cell_width, rtl=o.rtl,
                    tall=o.tall, style=o.style if o.draw_cells else "none", padded=o.padded,
                    labels=o.labels, font_size=o.font_size, font=o.font)

    def build_from(self, raw_text):
        o = self.options
        try:
            L = compute_layout(raw_text, **self.layout_options())
        except LayoutError as exc:
            raise inkex.AbortExtension("Cell Text: %s" % exc)
        n, style, rtl, words = L.n, L.style, L.rtl, L.words
        rows, ncols, pitch = L.rows, L.ncols, L.pitch
        u = mc.to_user(self.svg, o.cell, o.unit)           # one square
        S = u / pc.U                                        # pieces are drawn at U
        W, H = L.width * u, L.height * u
        centre = mc.anchor_point(self)
        x0, y0 = centre.x - W / 2.0, centre.y - H / 2.0

        outer = inkex.Group()

        # 2. The grid underneath --------------------------------------------
        lw = mc.to_user(self.svg, 0.75, "px")
        bw = mc.to_user(self.svg, 1.5, "px")
        if style == "plain":
            for by, brows in L.plain_blocks:
                outer.append(mc.build_grid(x0, y0 + by * u, ncols, brows, n * u, L.body_h * u, L.tall, lw, bw,
                                           o.grid_colour, Color("#B9C3D0")))
        elif style in ("writing", "tracing"):
            outer.append(mc.markup_group(grid_markup(L), x0, y0, S))
            outer[-1].set("inkscape:label", "Cells")

        # 3. One <text> per character, centred in its cell -----------------
        letters = inkex.Group()
        letters.set("inkscape:label", "Letters")
        labels = inkex.Group()
        labels.set("inkscape:label", "Labels")
        hexcol, opacity = mc.colour_parts(o.text_colour)
        if L.trace_letters_ok and o.trace_letters:
            hexcol, opacity = TRACE_GREY, 1.0
        size = u * L.size
        for it in L.items:
            cx = x0 + it.cx * u
            if it.text.strip():
                t = inkex.TextElement()
                t.set("x", "%.4f" % cx)
                t.set("y", "%.4f" % (y0 + it.base * u))
                st = {"font-family": L.fam, "font-size": "%.4fpx" % size,
                      "text-anchor": "middle", "text-align": "center",
                      "fill": hexcol, "fill-opacity": "%.3f" % opacity, "stroke": "none"}
                if rtl and words:
                    st["direction"] = "rtl"
                    st["unicode-bidi"] = "embed"
                t.style = inkex.Style(st)
                t.text = it.text
                letters.append(t)
            if it.label:
                lt = inkex.TextElement()
                lt.set("x", "%.4f" % cx)
                lt.set("y", "%.4f" % (y0 + it.label_y * u))
                lt.style = inkex.Style({"font-family": "'Noto Sans', sans-serif", "font-size": "%.4fpx" % (u * 0.26),
                                        "text-anchor": "middle", "fill": "#5B6C82", "stroke": "none"})
                lt.text = it.label
                labels.append(lt)
        outer.append(letters)
        if len(labels):
            outer.append(labels)

        mc.place(self, outer, "Cell text (%d characters)" % len(L.items))
        outer.set("id", self.svg.get_unique_id("cell_text"))


if __name__ == "__main__":
    CellText().run()
