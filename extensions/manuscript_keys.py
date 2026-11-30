"""Letter tables shared by the Cell Text and Letter Keyboard extensions.

* LAYOUTS - what the on-screen keyboard shows (tabs > sections > keys).
* transliterate() - type Latin letters, get Hebrew / Greek / Arabic.
* romanize() - the reverse for a single letter (used for the optional label under each cell).
* arabic_forms() - isolated / final / medial / initial forms of an Arabic letter.

This file has no Inkscape or GTK dependency, so it can be unit-tested anywhere.
"""
import unicodedata

DOTTED = "\u25cc"          # dotted circle: shown behind a combining mark on a key

# ---------------------------------------------------------------------------
# Keyboard layouts.  Section: (title, keys, font, rtl).  A key is one string; a
# combining mark is detected automatically and drawn on a dotted circle.
# ---------------------------------------------------------------------------
HEB_FONT = "Noto Serif Hebrew"
GRK_FONT = "Noto Serif"
ARB_FONT = "Noto Naskh Arabic"
SANS = "Noto Sans"

HEBREW_LETTERS = list("אבגדהוזחטיכלמנסעפצקרשת")
HEBREW_FINALS = list("ךםןףץ")
HEBREW_MARKS = ["\u05b0", "\u05b1", "\u05b2", "\u05b3", "\u05b4", "\u05b5", "\u05b6", "\u05b7", "\u05b8", "\u05b9",
                "\u05ba", "\u05bb", "\u05bc", "\u05bd", "\u05bf", "\u05c1", "\u05c2", "\u05c7"]
HEBREW_PUNCT = ["\u05f3", "\u05f4", "\u05be", "\u05c3", "\u05f0", "\u05f1", "\u05f2", "ﬠ"]

GREEK_LOWER = list("αβγδεζηθικλμνξοπρσςτυφχψω")
GREEK_UPPER = list("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")
GREEK_TONOS = list("άέήίόύώϊϋΐΰ") + list("ΆΈΉΊΌΎΏΪΫ")
GREEK_MARKS = ["\u0301", "\u0300", "\u0342", "\u0308", "\u0313", "\u0314", "\u0345", "\u0304", "\u0306"]
GREEK_EXTRA = list("ϝϙϛϟϡͷϸͲ") + ["\u0374", "\u0375", ";", "·"]

ARABIC_LETTERS = list("ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
ARABIC_EXTRA = list("ءآأإؤئىة")
PERSIAN = list("پچژگکی")
ARABIC_MARKS = ["\u064b", "\u064c", "\u064d", "\u064e", "\u064f", "\u0650", "\u0651", "\u0652", "\u0670", "\u0653",
                "\u0654", "\u0655"]
ARABIC_DIGITS = list("٠١٢٣٤٥٦٧٨٩")
PERSIAN_DIGITS = list("۰۱۲۳۴۵۶۷۸۹")
ARABIC_PUNCT = ["،", "؛", "؟", "ـ", "«", "»"]

CYR_LOWER = list("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")
CYR_UPPER = list("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
CYR_EXTRA = list("іїєґђљњћџѣѳѵ") + ["\u0482", "\u0483", "\u0301"]

LATIN_LOWER = list("àáâãäåāăąæçćčďđèéêëēėęěğìíîïīįıłñńňòóôõöøōőœŕřśšşßťùúûüūůűųýÿźżž")
LATIN_UPPER = list("ÀÁÂÃÄÅĀĂĄÆÇĆČĎĐÈÉÊËĒĖĘĚĞÌÍÎÏĪĮİŁÑŃŇÒÓÔÕÖØŌŐŒŔŘŚŠŞŤÙÚÛÜŪŮŰŲÝŸŹŻŽ")
LATIN_MARKS = ["\u0301", "\u0300", "\u0302", "\u0303", "\u0304", "\u0306", "\u0307", "\u0308", "\u030a", "\u030b",
               "\u030c", "\u0323", "\u0331", "\u0327", "\u0328"]
TRANSLIT_MARKS = list("ʾʿʻʼ") + ["ḥ", "ṭ", "ṣ", "ḍ", "ẓ", "ḫ", "ṯ", "ḏ", "ġ", "š", "ṣ̌", "ǧ", "ā", "ī", "ū", "ē", "ō", "ḳ"]

NUM_SIGNS = ["\u05f3", "\u05f4", "\u0374", "\u0375", "\u0482", "\u0483", "\u0305", "\u033f", "\u2160", "\u2164",
             "\u2169", "\u216c", "\u216d", "\u216f", "\u2170", "\u2174", "\u2179", "\u217c", "\u217d", "\u217f"]
LATIN_DIGITS = list("0123456789")
HEB_NUMERALS = list("אבגדהוזחטיכלמנסעפצקרשת")

LAYOUTS = [
    ("Hebrew", [
        ("Letters", HEBREW_LETTERS, HEB_FONT, True),
        ("Final forms", HEBREW_FINALS, HEB_FONT, True),
        ("Points (nikud) - tap after a letter", HEBREW_MARKS, HEB_FONT, True),
        ("Punctuation", HEBREW_PUNCT, HEB_FONT, True),
    ]),
    ("Greek", [
        ("Lower case", GREEK_LOWER, GRK_FONT, False),
        ("Upper case", GREEK_UPPER, GRK_FONT, False),
        ("Accented letters", GREEK_TONOS, GRK_FONT, False),
        ("Accent marks - tap after a letter", GREEK_MARKS, GRK_FONT, False),
        ("Archaic and numeral signs", GREEK_EXTRA, GRK_FONT, False),
    ]),
    ("Arabic", [
        ("Letters", ARABIC_LETTERS, ARB_FONT, True),
        ("Hamza forms and others", ARABIC_EXTRA, ARB_FONT, True),
        ("Persian / Urdu", PERSIAN, ARB_FONT, True),
        ("Harakat - tap after a letter", ARABIC_MARKS, ARB_FONT, True),
        ("Digits", ARABIC_DIGITS + PERSIAN_DIGITS, ARB_FONT, True),
        ("Punctuation", ARABIC_PUNCT, ARB_FONT, True),
    ]),
    ("Cyrillic", [
        ("Lower case", CYR_LOWER, GRK_FONT, False),
        ("Upper case", CYR_UPPER, GRK_FONT, False),
        ("Old and extra letters", CYR_EXTRA, GRK_FONT, False),
    ]),
    ("Latin", [
        ("Lower case with accents", LATIN_LOWER, GRK_FONT, False),
        ("Upper case with accents", LATIN_UPPER, GRK_FONT, False),
        ("Combining marks - tap after a letter", LATIN_MARKS, GRK_FONT, False),
        ("Transliteration letters", TRANSLIT_MARKS, GRK_FONT, False),
    ]),
    ("Numerals", [
        ("Digits", LATIN_DIGITS + ARABIC_DIGITS + PERSIAN_DIGITS, SANS, False),
        ("Hebrew, Greek and Slavonic number signs; Roman numerals; vinculum/titlo", NUM_SIGNS, GRK_FONT, False),
    ]),
]


# Font stacks used when the font is "auto": a Noto face if installed, then fonts every Windows / Mac ships.
FONT_STACKS = {
    "hebrew": "'Noto Serif Hebrew', 'Noto Sans Hebrew', 'David', 'Times New Roman', 'Arial', serif",
    "arabic": "'Noto Naskh Arabic', 'Noto Sans Arabic', 'Traditional Arabic', 'Segoe UI', 'Arial', serif",
    "greek": "'Noto Serif', 'Noto Sans', 'Times New Roman', 'Arial', serif",
    "other": "'Noto Sans', 'Segoe UI', 'Arial', sans-serif",
}


def script_of(text):
    """'hebrew', 'arabic', 'greek' or 'other' - whichever script appears first."""
    for ch in text:
        o = ord(ch)
        if 0x0590 <= o <= 0x05FF or 0xFB1D <= o <= 0xFB4F:
            return "hebrew"
        if 0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0xFB50 <= o <= 0xFEFF:
            return "arabic"
        if 0x0370 <= o <= 0x03FF or 0x1F00 <= o <= 0x1FFF:
            return "greek"
    return "other"


def font_family(font, text):
    """CSS font-family value: the stack for 'auto', a list as typed, or one quoted name."""
    f = (font or "").strip()
    if not f or f.lower() == "auto":
        return FONT_STACKS[script_of(text)]
    if "," in f or "'" in f or '"' in f:
        return f
    return "'%s'" % f


def is_mark(ch):
    return bool(unicodedata.combining(ch)) or unicodedata.category(ch) in ("Mn", "Me")


def key_caption(ch):
    """What to print on a key: marks sit on a dotted circle so they are visible."""
    return DOTTED + ch if len(ch) == 1 and is_mark(ch) else ch


# ---------------------------------------------------------------------------
# Transliteration.   Each table is (keys, output) pairs; longest key wins.
# Matching is case-insensitive unless the table says otherwise.
# ---------------------------------------------------------------------------
HEBREW_KEYS = [
    ("sh", "ש"), ("ts", "צ"), ("tz", "צ"), ("ch", "ח"), ("kh", "כ"), ("th", "ת"), ("ph", "פ"),
    ("b", "ב"), ("v", "ו"), ("g", "ג"), ("d", "ד"), ("h", "ה"), ("w", "ו"), ("z", "ז"), ("y", "י"),
    ("k", "כ"), ("l", "ל"), ("m", "מ"), ("n", "נ"), ("s", "ס"), ("p", "פ"), ("f", "פ"), ("q", "ק"),
    ("r", "ר"), ("t", "ת"), ("'", "א"), ("`", "ע"),
]
HEBREW_CASE = {"H": "ח", "T": "ט", "S": "צ", "E": "ע", "A": "א", "K": "ק", "C": "כ"}   # capitals: exact letters
HEBREW_FINAL = {"כ": "ך", "מ": "ם", "נ": "ן", "פ": "ף", "צ": "ץ"}
HEBREW_VOWELS = {"a": None, "e": None, "i": "י", "o": "ו", "u": "ו"}    # None = leave out inside a word

GREEK_KEYS = [
    ("th", "θ"), ("ph", "φ"), ("ch", "χ"), ("ps", "ψ"), ("ee", "η"), ("oo", "ω"),
    ("a", "α"), ("b", "β"), ("g", "γ"), ("d", "δ"), ("e", "ε"), ("z", "ζ"), ("h", "η"), ("i", "ι"),
    ("k", "κ"), ("l", "λ"), ("m", "μ"), ("n", "ν"), ("x", "ξ"), ("o", "ο"), ("p", "π"), ("r", "ρ"),
    ("s", "σ"), ("t", "τ"), ("u", "υ"), ("y", "υ"), ("f", "φ"), ("c", "κ"), ("w", "ω"), ("j", "ι"),
    ("q", "θ"), ("v", "β"),
]

# Buckwalter-style (case matters); a, i, u are the SHORT-vowel marks, A is alif.
ARABIC_KEYS = [
    ("sh", "ش"), ("kh", "خ"), ("th", "ث"), ("dh", "ذ"), ("gh", "غ"), ("aa", "ا"),
    ("A", "ا"), ("b", "ب"), ("t", "ت"), ("v", "ث"), ("j", "ج"), ("H", "ح"), ("x", "خ"), ("d", "د"),
    ("*", "ذ"), ("r", "ر"), ("z", "ز"), ("s", "س"), ("$", "ش"), ("S", "ص"), ("D", "ض"), ("T", "ط"),
    ("Z", "ظ"), ("E", "ع"), ("g", "غ"), ("f", "ف"), ("q", "ق"), ("k", "ك"), ("l", "ل"), ("m", "م"),
    ("n", "ن"), ("h", "ه"), ("w", "و"), ("y", "ي"), ("'", "ء"), ("|", "آ"), (">", "أ"), ("<", "إ"),
    ("&", "ؤ"), ("}", "ئ"), ("Y", "ى"), ("p", "ة"), ("`", "ٰ"), ("{", "ا"),
    ("a", "\u064e"), ("i", "\u0650"), ("u", "\u064f"), ("F", "\u064b"), ("N", "\u064c"), ("K", "\u064d"),
    ("~", "\u0651"), ("o", "\u0652"), ("e", "\u064e"),
    ("0", "٠"), ("1", "١"), ("2", "٢"), ("3", "٣"), ("4", "٤"), ("5", "٥"), ("6", "٦"), ("7", "٧"), ("8", "٨"), ("9", "٩"),
    ("?", "؟"), (",", "،"), (";", "؛"), ("_", "ـ"),
]
ARABIC_CI = {"sh", "kh", "th", "dh", "gh", "aa"}      # digraphs accepted in lower case only

SCRIPTS = {"hebrew": "Hebrew", "greek": "Greek", "arabic": "Arabic"}


def _tokens(table, ci):
    """Return {key: output} sorted so longer keys are tried first."""
    d = {}
    for k, v in table:
        d[k] = v
    return d, sorted({len(k) for k in d}, reverse=True)


_GREEK_UP = {c: c.upper() for _k, c in GREEK_KEYS}


def transliterate(text, script):
    """Latin keys -> Hebrew / Greek / Arabic.  Characters that are already in the
    target script, digits (Hebrew/Greek), spaces and unknown symbols pass through."""
    script = (script or "").lower()
    if script == "hebrew":
        return _translit_hebrew(text)
    if script == "greek":
        return _translit_greek(text)
    if script == "arabic":
        return _translit_arabic(text)
    return text


def _is_latin_letter(ch):
    return ch.isalpha() and ch.isascii() or ch in "'`"


def _translit_hebrew(text):
    table = dict(HEBREW_KEYS)
    out = []
    i, n = 0, len(text)
    in_word = False          # have we already written a letter in this word?
    while i < n:
        ch = text[i]
        if not (ch.isascii() and (ch.isalpha() or ch in "'`")):
            out.append(ch)               # space, digit, punctuation, or a letter already in Hebrew
            if ch.isspace() or ch in ".,;:!?()[]/\\\n":
                in_word = False
            i += 1
            continue
        pair = text[i:i + 2].lower()
        if len(pair) == 2 and pair in table and pair[0].isalpha():
            out.append(table[pair]); i += 2; in_word = True       # sh ts tz ch kh th ph
            continue
        if ch in HEBREW_CASE:                                      # H T S E A K C: the exact letter
            out.append(HEBREW_CASE[ch]); i += 1; in_word = True
            continue
        c = ch.lower()
        if c in HEBREW_VOWELS:
            if not in_word:                                        # a vowel that starts a word needs a carrier
                out.append("י" if c == "i" else "א")
                in_word = True
            elif HEBREW_VOWELS[c]:                                 # o u i inside a word: vav / yod
                out.append(HEBREW_VOWELS[c])
            i += 1                                                 # a, e inside a word: nothing written
            continue
        out.append(table.get(c, ch))
        in_word = True
        i += 1
    res = []                                                       # final forms at the end of each word
    for k, ch in enumerate(out):
        nxt = out[k + 1] if k + 1 < len(out) else " "
        if ch in HEBREW_FINAL and not ("\u05d0" <= nxt <= "\u05ea" or "\u05b0" <= nxt <= "\u05c7"):
            res.append(HEBREW_FINAL[ch])
        else:
            res.append(ch)
    return "".join(res)


def _translit_greek(text):
    table, lens = _tokens(GREEK_KEYS, True)
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        matched = False
        if ch.isascii() and ch.isalpha():
            for ln in lens:
                chunk = text[i:i + ln]
                if len(chunk) == ln and chunk.lower() in table:
                    g = table[chunk.lower()]
                    out.append(g.upper() if (chunk[0].isupper()) else g)
                    i += ln
                    matched = True
                    break
        if not matched:
            out.append(ch)
            i += 1
    res = []
    for k, ch in enumerate(out):
        nxt = out[k + 1] if k + 1 < len(out) else " "
        if ch == "σ" and not ("\u0370" <= nxt <= "\u03ff" or "\u1f00" <= nxt <= "\u1fff"):
            res.append("ς")
        else:
            res.append(ch)
    return "".join(res)


def _translit_arabic(text):
    table, lens = _tokens(ARABIC_KEYS, False)
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        matched = False
        if ch.isascii() and not ch.isspace():
            for ln in lens:
                chunk = text[i:i + ln]
                if len(chunk) != ln:
                    continue
                if ln > 1 and chunk not in ARABIC_CI:
                    continue
                if chunk in table:
                    out.append(table[chunk])
                    i += ln
                    matched = True
                    break
        if not matched:
            out.append(ch)
            i += 1
    return "".join(out)


_REV = {}


def _build_rev():
    for script, table in (("hebrew", HEBREW_KEYS), ("greek", GREEK_KEYS), ("arabic", ARABIC_KEYS)):
        rev = {}
        for k, v in table:
            rev.setdefault(v, k)
        _REV[script] = rev
    _REV["hebrew"].update({"ח": "H", "ט": "T", "צ": "ts", "ע": "`", "ו": "w", "ש": "sh", "כ": "kh", "ת": "t", "ק": "q",
                           "א": "'", "ך": "kh", "ם": "m", "ן": "n", "ף": "f", "ץ": "ts", "פ": "p"})
    _REV["greek"].update({"ς": "s", "η": "ē", "ω": "ō", "υ": "u", "κ": "k", "φ": "ph", "θ": "th", "χ": "ch", "ψ": "ps"})
    _REV["arabic"].update({"ا": "ā", "ب": "b", "ت": "t", "ث": "th", "ج": "j", "ح": "ḥ", "خ": "kh", "د": "d", "ذ": "dh",
                           "ر": "r", "ز": "z", "س": "s", "ش": "sh", "ص": "ṣ", "ض": "ḍ", "ط": "ṭ", "ظ": "ẓ", "ع": "ʿ",
                           "غ": "gh", "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h", "و": "w",
                           "ي": "y", "ء": "ʾ", "ة": "a", "ى": "ā"})


_build_rev()


def romanize(cluster):
    """Short Latin name for one cell's character, or '' if unknown."""
    base = cluster[0] if cluster else ""
    lower = base.lower()
    for script in ("hebrew", "greek", "arabic"):
        rev = _REV[script]
        if base in rev:
            return rev[base]
        if lower in rev:
            r = rev[lower]
            return r.upper() if base != lower else r
    return ""


# ---------------------------------------------------------------------------
# Arabic letter forms
# ---------------------------------------------------------------------------
_FORMS = {}


def _build_forms():
    for cp in range(0xFE70, 0xFEFF):
        ch = chr(cp)
        dec = unicodedata.decomposition(ch)
        if not dec.startswith("<"):
            continue
        tag, _, rest = dec.partition(" ")
        base = "".join(chr(int(x, 16)) for x in rest.split())
        if len(base) != 1:
            continue
        key = {"<isolated>": "iso", "<final>": "fin", "<medial>": "med", "<initial>": "ini"}.get(tag)
        if key:
            _FORMS.setdefault(base, {})[key] = ch
    for cp in range(0xFB50, 0xFBFF):                 # Persian / Urdu letters (peh, tcheh, gaf ...)
        ch = chr(cp)
        dec = unicodedata.decomposition(ch)
        if not dec.startswith("<"):
            continue
        tag, _, rest = dec.partition(" ")
        base = "".join(chr(int(x, 16)) for x in rest.split())
        key = {"<isolated>": "iso", "<final>": "fin", "<medial>": "med", "<initial>": "ini"}.get(tag)
        if key and len(base) == 1:
            _FORMS.setdefault(base, {})[key] = ch


_build_forms()


def arabic_forms(letter):
    """Return [isolated, final, medial, initial] for an Arabic base letter.
    Non-joining-on-the-left letters (alif, dal, ra, waw ...) have no medial/initial
    form: those entries are '' and the cell is left empty."""
    f = _FORMS.get(letter[0] if letter else "", {})
    if not f:
        return [letter, "", "", ""]
    return [f.get("iso", letter), f.get("fin", ""), f.get("med", ""), f.get("ini", "")]
