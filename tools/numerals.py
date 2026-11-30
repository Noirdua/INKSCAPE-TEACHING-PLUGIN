#!/usr/bin/env python3
"""Number-system converters for the Manuscript Practice numerals pages.

    from numerals import convert, SYSTEMS
    convert("hebrew", 5786)   # 'ה׳תשפ״ו'

Systems: western, arabic (Arabic-Indic), persian (Persian/Urdu), hebrew,
greek, roman, slavonic (Church Slavonic / Cyrillic letters with titlo),
abjad (Arabic letter numerals). Each converter returns a string in logical
order; Hebrew and abjad strings run right to left when displayed.
"""

from __future__ import annotations

WESTERN_DIGITS = "0123456789"
ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"      # U+0660..0669
PERSIAN = "۰۱۲۳۴۵۶۷۸۹"           # U+06F0..06F9 (4, 5, 6 differ in shape)

GERESH, GERSHAYIM = "\u05f3", "\u05f4"
KERAIA, LOWER_NUMERAL = "\u0374", "\u0375"     # Greek numeral sign, lower-left sign
VINCULUM = "\u0305"                              # combining overline
TITLO, THOUSANDS = "\u0483", "\u0482"            # Cyrillic titlo, thousands sign

HEB_UNITS = "אבגדהוזחט"
HEB_TENS = "יכלמנסעפצ"
HEB_HUNDREDS = ["ק", "ר", "ש", "ת", "תק", "תר", "תש", "תת", "תתק"]   # 100..900
HEB_FINALS = {500: "ך", 600: "ם", 700: "ן", 800: "ף", 900: "ץ"}      # older 500-900 convention

GR_UNITS = "αβγδεϛζηθ"            # 6 = stigma (ϛ, formerly digamma ϝ)
GR_TENS = "ικλμνξοπϟ"             # 90 = koppa (ϟ; archaic form ϙ)
GR_HUNDREDS = "ρστυφχψωϡ"         # 900 = sampi (ϡ)

ROMAN = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
         (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]

SL_UNITS = "авгдєѕзиѳ"            # 1..9   (5 = є, 6 = ѕ, 9 = ѳ)
SL_TENS = "іклмнѯопч"             # 10..90 (60 = ѯ, 90 = ч)
SL_HUNDREDS = "рстуфхѱѡц"         # 100..900 (400 = у, 700 = ѱ, 800 = ѡ)

ABJAD = [(1000, "غ"), (900, "ظ"), (800, "ض"), (700, "ذ"), (600, "خ"), (500, "ث"), (400, "ت"),
         (300, "ش"), (200, "ر"), (100, "ق"), (90, "ص"), (80, "ف"), (70, "ع"), (60, "س"),
         (50, "ن"), (40, "م"), (30, "ل"), (20, "ك"), (10, "ي"), (9, "ط"), (8, "ح"),
         (7, "ز"), (6, "و"), (5, "ه"), (4, "د"), (3, "ج"), (2, "ب"), (1, "ا")]

LIMITS = {"western": (0, 10**9), "arabic": (0, 10**9), "persian": (0, 10**9), "hebrew": (1, 9999),
          "greek": (1, 9999), "roman": (1, 3999999), "slavonic": (1, 9999), "abjad": (1, 1999)}
NAMES = {"western": "Western digits", "arabic": "Arabic-Indic digits", "persian": "Persian / Urdu digits",
         "hebrew": "Hebrew letters", "greek": "Greek letters", "roman": "Roman numerals",
         "slavonic": "Church Slavonic letters", "abjad": "Arabic abjad letters"}
SYSTEMS = list(NAMES)


def _digits(n, table):
    return "".join(table[int(c)] for c in str(n))


def western(n):
    return str(n)


def arabic(n):
    return _digits(n, ARABIC_INDIC)


def persian(n):
    return _digits(n, PERSIAN)


# ---- Hebrew ---------------------------------------------------------------
def _heb_letters(n):
    """Letters for 1..999 (no punctuation). 15 and 16 are written 9+6 and 9+7."""
    out = ""
    h, r = divmod(n, 100)
    if h:
        out += HEB_HUNDREDS[h - 1]
    if r == 15:
        out += "טו"
    elif r == 16:
        out += "טז"
    else:
        t, u = divmod(r, 10)
        if t:
            out += HEB_TENS[t - 1]
        if u:
            out += HEB_UNITS[u - 1]
    return out


def _heb_punct(letters):
    return letters + GERESH if len(letters) == 1 else letters[:-1] + GERSHAYIM + letters[-1]


def hebrew(n):
    th, r = divmod(n, 1000)
    out = ""
    if th:
        out += HEB_UNITS[th - 1] + GERESH          # thousands: unit letter + geresh
    if r:
        out += _heb_punct(_heb_letters(r))
    return out


# ---- Greek ----------------------------------------------------------------
def greek(n):
    th, r = divmod(n, 1000)
    out = ""
    if th:
        out += LOWER_NUMERAL + GR_UNITS[th - 1]
    h, rr = divmod(r, 100)
    t, u = divmod(rr, 10)
    if h:
        out += GR_HUNDREDS[h - 1]
    if t:
        out += GR_TENS[t - 1]
    if u:
        out += GR_UNITS[u - 1]
    if r:                                          # keraia closes the numeral
        out += KERAIA
    return out


# ---- Roman ----------------------------------------------------------------
def _roman_basic(n):
    out = ""
    for v, s in ROMAN:
        while n >= v:
            out += s
            n -= v
    return out


def roman(n, vinculum=True):
    if n >= 4000:
        th, r = divmod(n, 1000)
        return "".join(c + VINCULUM for c in _roman_basic(th)) + _roman_basic(r)
    return _roman_basic(n)


# ---- Church Slavonic -------------------------------------------------------
def slavonic_letters(n):
    th, r = divmod(n, 1000)
    h, rr = divmod(r, 100)
    letters = []
    if th:
        letters.append(SL_UNITS[th - 1])
    if h:
        letters.append(SL_HUNDREDS[h - 1])
    if 11 <= rr <= 19:                            # teens: units first
        letters += [SL_UNITS[rr - 11], SL_TENS[0]]
    else:
        t, u = divmod(rr, 10)
        if t:
            letters.append(SL_TENS[t - 1])
        if u:
            letters.append(SL_UNITS[u - 1])
    return th, letters


def slavonic(n):
    th, letters = slavonic_letters(n)
    # a titlo goes over the group; it is set over the last-but-one letter
    # (over the letter itself when there is only one)
    k = len(letters) - 2 if len(letters) > 1 else 0
    body = ""
    for i, c in enumerate(letters):
        body += c + (TITLO if i == k else "")
    if th:
        # the thousands sign precedes the whole numeral; the first letter is the thousands count
        return THOUSANDS + body
    return body


# ---- Abjad ----------------------------------------------------------------
def abjad(n):
    out = ""
    for v, s in ABJAD:
        while n >= v:
            out += s
            n -= v
    return out


CONVERTERS = {"western": western, "arabic": arabic, "persian": persian, "hebrew": hebrew,
              "greek": greek, "roman": roman, "slavonic": slavonic, "abjad": abjad}


def in_range(system, n):
    lo, hi = LIMITS[system]
    return lo <= n <= hi


def convert(system, n):
    if not in_range(system, n):
        raise ValueError(f"{n} is outside the range of {NAMES[system]} {LIMITS[system]}")
    return CONVERTERS[system](n)


def _selftest():
    c, K, L, T, TH, V = convert, KERAIA, LOWER_NUMERAL, TITLO, THOUSANDS, VINCULUM
    assert c("hebrew", 15) == "ט" + GERSHAYIM + "ו" and c("hebrew", 16) == "ט" + GERSHAYIM + "ז"
    assert c("hebrew", 5786) == "ה" + GERESH + "תשפ" + GERSHAYIM + "ו", c("hebrew", 5786)
    assert c("hebrew", 1987) == "א" + GERESH + "תתקפ" + GERSHAYIM + "ז"
    assert c("hebrew", 2026) == "ב" + GERESH + "כ" + GERSHAYIM + "ו"
    assert c("hebrew", 1) == "א" + GERESH and c("hebrew", 11) == "י" + GERSHAYIM + "א"
    assert c("hebrew", 115) == "קט" + GERSHAYIM + "ו" and c("hebrew", 500) == "ת" + GERSHAYIM + "ק"
    assert c("hebrew", 5000) == "ה" + GERESH
    assert c("greek", 1987) == L + "αϡπζ" + K, c("greek", 1987)
    assert c("greek", 2026) == L + "βκϛ" + K and c("greek", 5786) == L + "εψπϛ" + K and c("greek", 1000) == L + "α"
    assert c("greek", 6) == "ϛ" + K and c("greek", 90) == "ϟ" + K and c("greek", 900) == "ϡ" + K
    assert c("roman", 1987) == "MCMLXXXVII" and c("roman", 2026) == "MMXXVI" and c("roman", 49) == "XLIX"
    assert c("roman", 5786) == "V" + V + "DCCLXXXVI" and c("roman", 3999) == "MMMCMXCIX"
    assert c("roman", 4000) == "I" + V + "V" + V
    assert c("slavonic", 1706) == TH + "аѱ" + T + "ѕ", c("slavonic", 1706)
    assert c("slavonic", 11) == "а" + T + "і" and c("slavonic", 1000) == TH + "а" + T
    assert c("slavonic", 2026) == TH + "вк" + T + "ѕ"
    assert c("abjad", 1987) == "غظفز" and c("abjad", 10) == "ي"
    assert c("arabic", 2026) == "٢٠٢٦" and c("persian", 2026) == "۲۰۲۶"
    assert c("arabic", 456) == "٤٥٦" and c("persian", 456) == "۴۵۶"


_selftest()

if __name__ == "__main__":
    import sys
    nums = [int(a) for a in sys.argv[1:]] or [1987, 5786, 2026]
    for n in nums:
        print(n)
        for s in SYSTEMS:
            print(f"  {NAMES[s]:26} " + (convert(s, n) if in_range(s, n) else "-"))
