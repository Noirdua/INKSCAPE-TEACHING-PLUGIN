"""Stroke-order skeletons for numerals: Western digits, Eastern Arabic-Indic
digits, the Persian/Urdu variants of 4 5 6, and the archaic numeral letters
and marks (Greek stigma, koppa, sampi, digamma; Church Slavonic dze, ye, fita,
ksi, psi, omega, ou, i; the Greek numeral signs and the thousands sign).

Same conventions as stroke_data.py: x 0..100 across the square, y 0 = top of
the body, y 100 = baseline; paths use absolute M/L/C/Q only; ("dot", x, y)
is a dot. Digits fill y 0..100. These are approximate classroom guides.
"""

from __future__ import annotations

import stroke_data as sd

D = sd.D

DIGITS_WESTERN = {
    "0": ["M50 0 C22 0 20 30 20 50 C20 75 28 100 50 100 C72 100 80 75 80 50 C80 25 72 0 50 0"],
    "1": ["M28 22 L52 0 L52 100"],
    "2": ["M22 22 C24 0 76 -2 78 25 C80 48 40 70 20 100 L80 100"],
    "3": ["M22 12 C35 -4 76 0 76 25 C76 42 55 48 42 48 C62 48 80 56 80 75 C80 98 40 106 20 88"],
    "4": ["M60 0 L14 70 L86 70", "M62 100 L62 8"],
    "5": ["M24 0 L22 46 C40 36 80 40 80 68 C80 100 36 104 20 86", "M76 0 L28 0"],
    "6": ["M70 6 C40 10 20 40 20 68 C20 100 80 104 80 70 C80 42 30 44 21 70"],
    "7": ["M20 0 L80 0 L40 100"],
    "8": ["M50 48 C26 44 24 0 50 0 C76 0 74 44 50 48 C22 52 20 100 50 100 C80 100 78 52 50 48"],
    "9": ["M78 36 C78 -6 22 -6 22 32 C22 68 78 68 78 36 C78 70 70 100 42 100 C32 100 24 96 20 92"],
}

DIGITS_ARABIC = {
    "٠": [(D, 50, 60)],
    "١": ["M38 2 C46 30 54 62 56 98"],
    "٢": ["M26 24 C32 8 62 0 74 16 C82 30 58 44 38 54 C34 70 36 88 38 99"],
    "٣": ["M24 22 C28 8 50 2 60 12 C66 22 52 32 38 36 C50 34 70 38 72 52 C74 64 54 68 38 68 C36 82 38 92 40 99"],
    "٤": ["M56 1 C44 14 30 28 26 36 C40 44 60 40 56 54 C52 68 40 76 36 86 C50 98 64 90 82 84"],
    "٥": ["M50 17 C26 30 18 60 28 80 C34 92 66 92 72 80 C80 60 70 30 50 17"],
    "٦": ["M14 6 L72 6 C78 40 76 70 82 98"],
    "٧": ["M16 2 C28 46 42 84 52 98 C62 80 74 40 86 4"],
    "٨": ["M16 98 C24 76 40 40 51 2 C62 40 76 70 86 96"],
    "٩": ["M62 28 C60 8 44 0 32 4 C16 10 14 36 26 44 C38 50 56 44 62 30 C62 60 68 82 78 98"],
}

DIGITS_PERSIAN = {
    "۴": ["M30 10 C34 30 40 60 38 98", "M72 10 C58 -2 40 14 52 28 C62 36 76 30 82 24"],
    "۵": ["M42 3 C20 30 18 72 30 90 C40 100 52 96 52 76 C54 96 70 100 80 88 C90 76 86 40 54 4"],
    "۶": ["M72 14 C54 -2 26 6 26 28 C26 44 50 48 62 44 C48 66 32 80 22 98"],
}

# archaic numeral letters / signs (lowercase x-height 40..100, as the other lowercase guides)
NUMERAL_LETTERS = {
    "ϛ": ["M72 39 C46 38 28 48 28 68 C28 92 54 98 62 104 C72 112 70 124 60 126"],
    "ϟ": ["M32 14 C48 20 54 30 44 48 L28 80 L74 62 L56 106 C52 118 62 126 74 122"],
    "ϡ": ["M30 40 C60 46 62 80 52 126", "M28 68 L56 72", "M30 86 L56 90"],
    "ϙ": ["M50 41 C32 41 25 58 28 72 C30 88 44 94 50 94 C60 94 74 88 76 72 C78 58 68 41 50 41", "M50 94 L50 128"],
    "ϝ": ["M48 42 L48 124", "M26 43 L76 43", "M48 87 L68 87"],
    "ѕ": sd.LATIN_LOWER["s"],
    "є": ["M73 52 C60 38 30 40 28 69 C30 98 60 102 73 89", "M38 69 L64 69"],
    "ѳ": ["M50 40 C30 40 26 58 26 70 C26 88 36 100 50 100 C64 100 74 88 74 70 C74 54 66 40 50 40",
          "M30 70 C40 62 46 78 56 70 C62 66 66 70 70 70"],
    "ѯ": sd.GREEK_LOWER["ξ"],
    "ѱ": sd.GREEK_LOWER["ψ"],
    "ѡ": sd.GREEK_LOWER["ω"],
    "ѹ": [],   # filled below (o + у)
    "і": sd.LATIN_LOWER["i"],
    "ѻ": sd.LATIN_LOWER["o"],
    "ʹ": ["M52 21 L45 46"],     # keraia (U+0374), upper right
    "͵": ["M54 88 L46 118"],     # lower numeral sign (U+0375), lower left
    "҂": ["M28 44 L74 98", "M74 44 L28 98"],   # Cyrillic thousands sign
}


def _squeeze(strokes, x0, x1):
    out = []
    for s in strokes:
        if isinstance(s, tuple):
            out.append((D, x0 + s[1] * (x1 - x0) / 100, s[2]))
        else:
            out.append(sd._map(s, lambda x: x0 + x * (x1 - x0) / 100, lambda y: y))
    return out


NUMERAL_LETTERS["ѹ"] = _squeeze(sd.LATIN_LOWER["o"], 2, 48) + _squeeze(sd.CYR_LOWER["у"], 50, 98)

for _tab in (DIGITS_WESTERN, DIGITS_ARABIC, DIGITS_PERSIAN, NUMERAL_LETTERS):
    for _k, _v in _tab.items():
        sd.ALL.setdefault(_k, _v)
