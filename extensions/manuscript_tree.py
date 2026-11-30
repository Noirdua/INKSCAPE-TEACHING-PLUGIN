#!/usr/bin/env python3
"""Extensions > Manuscript > Tree of Life...

Draws the Kabbalistic Tree of Life (Kircher / Golden Dawn layout, Pillar of
Mercy on the right): ten sephiroth, the dashed Daath circle and the 22 paths.

* Sephirah labels: none, "#" placeholders, numbers 1-10, Hebrew names or
  English names (the text is real text: edit it with the Text tool).
* Path discs: none, empty "#" discs, Hebrew letters or path numbers 11-32.
* Also: a single sephirah circle, or a single path disc.

Size = the distance between the two outer pillars (the Tree is about
2 x that wide and 3.9 x that tall).
"""
import math

import inkex

import manuscript_common as mc
from manuscript_pen import GeoEffect

HEB = "'Noto Serif Hebrew', 'Noto Sans Hebrew', 'David', serif"

SEPH = [  # number, name, hebrew, english, x, y (units), pillar, planet key, planet name
    (1, "Kether", "כתר", "Crown", 0.0, 0.0, "Balance", None, "Primum Mobile"),
    (2, "Chokmah", "חכמה", "Wisdom", 1.0, 1.0, "Mercy", None, "Zodiac (fixed stars)"),
    (3, "Binah", "בינה", "Understanding", -1.0, 1.0, "Severity", "saturn", "Saturn"),
    (4, "Chesed", "חסד", "Mercy", 1.0, 2.8, "Mercy", "jupiter", "Jupiter"),
    (5, "Geburah", "גבורה", "Strength", -1.0, 2.8, "Severity", "mars", "Mars"),
    (6, "Tiphareth", "תפארת", "Beauty", 0.0, 3.95, "Balance", "sun", "Sun"),
    (7, "Netzach", "נצח", "Victory", 1.0, 5.1, "Mercy", "venus", "Venus"),
    (8, "Hod", "הוד", "Splendor", -1.0, 5.1, "Severity", "mercury", "Mercury"),
    (9, "Yesod", "יסוד", "Foundation", 0.0, 6.35, "Balance", "moon", "Moon"),
    (10, "Malkuth", "מלכות", "Kingdom", 0.0, 7.85, "Balance", "earth", "Earth (the four elements)"),
]
PATHS = [(11, "א", "Aleph", 1, 2), (12, "ב", "Bet", 1, 3), (13, "ג", "Gimel", 1, 6), (14, "ד", "Dalet", 2, 3),
         (15, "ה", "He", 2, 6), (16, "ו", "Vav", 2, 4), (17, "ז", "Zayin", 3, 6), (18, "ח", "Chet", 3, 5),
         (19, "ט", "Tet", 4, 5), (20, "י", "Yod", 4, 6), (21, "כ", "Kaf", 4, 7), (22, "ל", "Lamed", 5, 6),
         (23, "מ", "Mem", 5, 8), (24, "נ", "Nun", 6, 7), (25, "ס", "Samekh", 6, 9), (26, "ע", "Ayin", 6, 8),
         (27, "פ", "Pe", 7, 8), (28, "צ", "Tsadi", 7, 9), (29, "ק", "Qof", 7, 10), (30, "ר", "Resh", 8, 9),
         (31, "ש", "Shin", 8, 10), (32, "ת", "Tav", 9, 10)]
DAATH = ("Daath", "דעת", "Knowledge", 0.0, 1.9)
LABEL_AT = {13: (0.0, 0.55), 25: (0.0, 5.62)}   # Gimel / Samekh sit off the crossings


class TreeOfLife(GeoEffect):
    def add_arguments(self, pars):
        pars.add_argument("--kind", default="tree")
        pars.add_argument("--size", type=float, default=1.0)
        pars.add_argument("--unit", default="in")
        pars.add_argument("--sephirah_labels", default="hash")
        pars.add_argument("--path_labels", default="none")
        pars.add_argument("--daath", type=inkex.Boolean, default=True)
        self.add_style_arguments(pars)

    def draw(self):
        o = self.options
        u = mc.to_user(self.svg, o.size, o.unit)
        pen = self.make_pen(ref=u * 4)
        r = 0.42 * u
        if o.kind == "sephirah":
            pen.circle((0, 0), r, "main")
            self.seph_label(pen, 0, 0, r, u, 0, o.sephirah_labels, "#", "", "")
            self.finish(pen, "Sephirah")
            return
        if o.kind == "disc":
            pen.disc((0, 0), 0.2 * u, "#ffffff", "main")
            pen.text((0, 0.07 * u), "#", 0.3 * u, kind="ink", weight="700")
            self.finish(pen, "Path disc")
            return

        pos = {n: (x * u, y * u) for n, _nm, _h, _e, x, y, *_ in SEPH}
        for num, _l, _n, a, b in PATHS:
            (x1, y1), (x2, y2) = pos[a], pos[b]
            d = math.hypot(x2 - x1, y2 - y1)
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            pen.line((x1 + ux * r, y1 + uy * r), (x2 - ux * r, y2 - uy * r), "thin")
        if o.daath:
            pen.circle((DAATH[3] * u, DAATH[4] * u), 0.34 * u, "dash")
        for n, nm, heb, eng, x, y, *_ in SEPH:
            pen.circle(pos[n], r, "main")
            self.seph_label(pen, x * u, y * u, r, u, n, o.sephirah_labels, "#", heb, nm)
        if o.daath and o.sephirah_labels == "hash":
            pen.text((DAATH[3] * u, DAATH[4] * u + 0.1 * u), "#", 0.3 * u, kind="ink", weight="700")
        elif o.daath and o.sephirah_labels in ("heb", "eng"):
            pen.text((DAATH[3] * u, DAATH[4] * u + 0.07 * u), DAATH[1] if o.sephirah_labels == "heb" else "Daath",
                     0.14 * u if o.sephirah_labels == "eng" else 0.24 * u,
                     kind="ink", font=HEB if o.sephirah_labels == "heb" else None)
        if o.path_labels != "none":
            for num, heb, _nm, a, b in PATHS:
                if num in LABEL_AT:
                    mx, my = LABEL_AT[num][0] * u, LABEL_AT[num][1] * u
                else:
                    mx, my = (pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2
                pen.disc((mx, my), 0.2 * u, "#ffffff", "thin")
                if o.path_labels == "hash":
                    pen.text((mx, my + 0.07 * u), "#", 0.26 * u, kind="ink", weight="700")
                elif o.path_labels == "num":
                    pen.text((mx, my + 0.07 * u), str(num), 0.22 * u, kind="ink")
                else:
                    pen.text((mx, my + 0.12 * u), heb, 0.36 * u, kind="ink", font=HEB)
        self.finish(pen, "Tree of Life")

    @staticmethod
    def seph_label(pen, x, y, r, u, n, mode, hashch, heb, eng):
        if mode == "hash":
            pen.text((x, y + 0.14 * u), "#", 0.42 * u, kind="ink", weight="700")
        elif mode == "num" and n:
            pen.text((x, y + 0.1 * u), str(n), 0.3 * u, kind="ink", weight="700")
        elif mode == "heb" and heb:
            pen.text((x, y + 0.1 * u), heb, 0.3 * u, kind="ink", font=HEB)
        elif mode == "eng" and eng:
            pen.text((x, y + 0.05 * u), eng, 0.15 * u, kind="ink")


if __name__ == "__main__":
    TreeOfLife().run()
