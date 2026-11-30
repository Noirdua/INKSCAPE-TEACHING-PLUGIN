#!/usr/bin/env python3
"""Build the teaching page templates (US Letter landscape, Inkscape layers)."""

from __future__ import annotations

from pathlib import Path

import make_template as mt
import toolkit_lib as t
from toolkit_lib import U, fmt, MARGIN as M, PAGE_W as W, PAGE_H as H

X0, X1 = M, W - M
Y_BOTTOM = H - M
CW = X1 - X0
Y_HEAD = M + 24
Y0 = Y_HEAD + 1.5 * U + 12


def place(bits, x, y):
    return ['<g transform="translate(%s,%s)">' % (fmt(x), fmt(y)) + "".join(bits) + "</g>"]


def label(x, y, s, **kw):
    kw.setdefault("size", 6.8 * t.PT)
    kw.setdefault("fill", t.C_LABEL)
    kw.setdefault("weight", "700")
    kw.setdefault("spacing", 0.6)
    return t.text(x, y, s.upper(), **kw)


def frame_layer(title, sub, fields):
    return t.page_title(X0, M + 12, title, sub) + t.header_bar(X0, Y_HEAD, CW, fields) + t.footer_mark()


def doc(name, title, desc, layers, short):
    return t.svg_doc(w=W, h=H, title=title, desc=desc, layers=layers,
                     template=(name, short, "manuscript teaching lesson worksheet"))


# ---------------------------------------------------------------------------
def lesson_plan():
    head = frame_layer("Lesson Plan", None, [("Lesson #", 0.8), ("Date", 1.3), ("Student / group", 2.4),
                                              ("Script", 1.5), ("Focus letters", 2.2), ("Duration", 1.1)])
    gap = 12
    cw = (CW - 2 * gap) / 3
    xs = [X0 + i * (cw + gap) for i in range(3)]
    sec, cells = [], []
    # Column 1
    sec += t.section_box(xs[0], Y0, cw, 150, "Objectives")
    y = Y0 + 162
    sec += t.section_box(xs[0], y, cw, 155, "Letters of the day", rules=False)
    u2 = 2 * U
    n = 4
    gx = 14
    total = n * u2 + (n - 1) * gx
    for i in range(n):
        w_, h_, b, _ = t.cells_block(1, 1, u=u2, padded=True)
        cells += place(b, xs[0] + (cw - total) / 2 + i * (u2 + gx), y + 18 + 10)
    y += 167
    sec += t.section_box(xs[0], y, cw, Y_BOTTOM - y, "Materials")
    # Column 2
    sec += t.section_box(xs[1], Y0, cw, 140, "Warm-up", note="___ min")
    sec += t.section_box(xs[1], Y0 + 152, cw, 230, "Guided practice", note="___ min")
    y = Y0 + 394
    sec += t.section_box(xs[1], y, cw, Y_BOTTOM - y, "Independent practice", note="___ min")
    # Column 3
    sec += t.section_box(xs[2], Y0, cw, 200, "Assessment", rules=False)
    items = ["Recognizes the letters", "Says the name and sound", "Uses the correct stroke order",
             "Writes them in the square", "Reads them inside words"]
    for i, it in enumerate(items):
        yy = Y0 + 30 + i * 24
        sec += place(t.checkbox(), xs[2] + 10, yy)
        sec.append(t.text(xs[2] + 10 + 0.5 * U + 8, yy + 11, it, size=8 * t.PT, fill=t.C_SUB))
    sec += t.ruled_lines(xs[2] + 8, Y0 + 30 + 5 * 24, cw - 16, 200 - (30 + 5 * 24), step=24, first=8)
    sec += t.section_box(xs[2], Y0 + 212, cw, 130, "Homework")
    y = Y0 + 354
    sec += t.section_box(xs[2], y, cw, Y_BOTTOM - y, "Teacher notes", fill="#FFFDF8")
    return doc("Manuscript – Lesson Plan", "Lesson Plan",
               "Lesson plan: objectives, letters of the day, warm-up, guided and independent practice, assessment, homework, notes.",
               [("layer-frame", "Frame & header", head), ("layer-sections", "Sections", sec),
                ("layer-cells", "Writing cells", cells)],
               "Lesson plan page with letters-of-the-day cells")


# ---------------------------------------------------------------------------
def letter_of_the_day():
    head = frame_layer("Letter of the Day", None, [("Name", 2.4), ("Date", 1.3), ("Script", 1.4),
                                                    ("Letter", 1.2), ("Lesson #", 0.8)])
    cols = 23
    left_w = CW - 16 - cols * U
    xr = X0 + left_w + 16
    sec, cells, marks = [], [], []
    # Left: model — 3-row cell at 2u per square (6u), baseline at 4u
    mh = 18 + 8 + 6 * U + 8 + 48
    sec += t.section_box(X0, Y0, left_w, mh, "Model letter", rules=False)
    mx = X0 + (left_w - 6 * U) / 2
    my = Y0 + 26
    w_, h_, b, _ = t.tall_cells(3, u=2 * U)
    cells += place(b, mx, my)
    for i, lab in enumerate(("Name", "Sound")):
        yy = my + 6 * U + 30 + i * 24
        sec.append(t.text(X0 + 10, yy - 3, lab, size=8 * t.PT, fill=t.C_SUB))
        sec.append(t.line(X0 + 52, yy, X0 + left_w - 10, yy, stroke=t.C_RULE))
    y = Y0 + mh + 12
    sh = 18 + 8 + 3 * U + 22
    sec += t.section_box(X0, y, left_w, sh, "Stroke order", rules=False)
    gx = 4
    sw, sh_cell = 2 * U, 3 * U
    total = 4 * sw + 3 * gx
    for i in range(4):
        cx = X0 + (left_w - total) / 2 + i * (sw + gx)
        w_, h_, b, _ = t.tall_cells(2, u=U)
        cells += place(b, cx, y + 26)
        marks += place(t.marker(i + 1, r=0.22 * U), cx + 2, y + 28)
    sec.append(t.text(X0 + left_w / 2, y + 26 + 3 * U + 15, "add one stroke per square", size=7 * t.PT, fill=t.C_LABEL, anchor="middle"))
    y += sh + 12
    dh = 50
    sec += t.section_box(X0, y, left_w, dh, "Direction", rules=False)
    for i, rtl in enumerate((True, False)):
        bx = X0 + 12 + i * 4.4 * U
        marks += place(t.checkbox(), bx, y + 26)
        marks += place(t.direction_marker(rtl), bx + 0.5 * U + 4, y + 18)
    y += dh + 12
    sec += t.section_box(X0, y, left_w, Y_BOTTOM - y, "Draw something with this letter", rules=False)
    marks += place(t.fine_grid(left_w - 16, Y_BOTTOM - y - 26), X0 + 8, y + 22)

    # Right
    y = Y0
    sec.append(label(xr, y + 9, "Trace"))
    w_, h_, b, _ = t.tall_cells(cols, kind="tracing", merged=False)
    cells += place(b, xr, y + 14)
    y += 14 + h_ + 10
    sec.append(label(xr, y + 9, "Practice"))
    # two 3-square-tall practice rows, stacked with no gap (one 6-row block looks like two letters)
    w_, h_, b, _ = t.tall_cells(cols, rows=3, kind="writing", merged=False)
    cells += place(b, xr, y + 14)
    w_, h_, b, _ = t.tall_cells(cols, rows=3, kind="writing", merged=False)
    cells += place(b, xr, y + 14 + 3 * U)
    y += 14 + 6 * U + 10
    sec.append(label(xr, y + 9, "Words with this letter"))
    for k in range(3):
        w_, h_, b = t.word_cell(6, tall=True)
        wx = xr + k * 8.5 * U
        cells += place(b, wx, y + 14)
        ly = y + 14 + h_ + 16
        sec.append(t.text(wx, ly - 3, "meaning", size=6.5 * t.PT, fill=t.C_LABEL))
        sec.append(t.line(wx + 40, ly, wx + 6 * U, ly, stroke=t.C_RULE))
    y += 14 + 3 * U + 26
    sec.append(label(xr, y + 9, "Self-check"))
    yy = y + 16
    marks += place(t.stars3(), xr, yy)
    marks += place(t.smileys3(), xr + 3.8 * U, yy)
    for lab, off in (("I can trace it", 8.8 * U), ("I can write it alone", 13.4 * U), ("I can read it in a word", 18.6 * U)):
        marks += place(t.checkbox(), xr + off, yy + 0.25 * U)
        marks.append(t.text(xr + off + 0.5 * U + 6, yy + 0.25 * U + 11, lab, size=8 * t.PT, fill=t.C_SUB))
    y = yy + U + 14
    sec += t.section_box(xr, y, cols * U, Y_BOTTOM - y, "Teacher note", fill="#FFFDF8")
    return doc("Manuscript – Letter of the Day", "Letter of the Day",
               "Letter-of-the-day worksheet: 3-square-tall model letter (baseline at 4u), stroke-order squares, direction, tall tracing and practice rows, word cells, self-check.",
               [("layer-frame", "Frame & header", head), ("layer-sections", "Labels & boxes", sec),
                ("layer-cells", "Writing cells", cells), ("layer-marks", "Markers & self-check", marks)],
               "Worksheet for one letter: model, strokes, trace, practice, words")


# ---------------------------------------------------------------------------
def tracker_rows(script):
    V = mt.SLOT_VALUES
    if script == "hebrew":
        return [(V[i], mt.HEBREW_LETTERS[i], mt.HEBREW_NAMES[i], i >= 22) for i in range(27)], t.FONT_HEBREW, True
    if script == "arabic":
        return [(V[i], mt.ARABIC_LETTERS[i], mt.ARABIC_NAMES[i], False) for i in range(28)], t.FONT_ARABIC, True
    if script == "greek":
        return [(V[i], f"{mt.GREEK_UPPER[i]} {mt.GREEK_LOWER[i]}", mt.GREEK_NAMES[i], i in mt.SPECIAL_SLOTS["greek"]) for i in range(27)], t.FONT_SERIF, False
    if script == "cyrillic":
        return [(V[i], f"{mt.CYRILLIC_UPPER[i]} {mt.CYRILLIC_LOWER[i]}", mt.CYRILLIC_NAMES[i], i in mt.SPECIAL_SLOTS["cyrillic"]) for i in range(27)], t.FONT_SERIF, False
    if script == "latin":
        return [(i + 1, f"{mt.LATIN_UPPER[i]} {mt.LATIN_LOWER[i]}", mt.LATIN_NAMES[i], False) for i in range(26)], t.FONT_SERIF, False
    return [("", "", "", False) for _ in range(28)], t.FONT_SERIF, False


TRACKER_TITLES = {
    "hebrew": ("Hebrew", "22 letters + 5 finals (finals at 500–900), gematria values"),
    "arabic": ("Arabic", "28 letters in abjad order, abjad values"),
    "greek": ("Greek", "24 letters + digamma 6, koppa 90, sampi 900 (isopsephy values)"),
    "cyrillic": ("Cyrillic", "Church Slavonic numeral letters, values 1–900"),
    "latin": ("Latin", "A–Z, order numbers only"),
    "blank": ("Any script", "write the letters in the first columns"),
}


def progress_tracker(script):
    rows, font, rtl = tracker_rows(script)
    name, sub = TRACKER_TITLES[script]
    head = frame_layer(f"Progress Tracker · {name}", None,
                       [("Student", 2.4), ("Teacher", 1.8), ("Script", 1.3), ("Start date", 1.2), ("Goal date", 1.2)])
    head.append(t.text(X1, M + 12, sub, size=7.5 * t.PT, fill=t.C_LABEL, anchor="end"))
    if script == "arabic":
        head.append(t.text(X1 - len(sub) * 5.3 - 14, M + 12, mt.ABJAD_WORDS, size=9 * t.PT, fill=t.C_SUB,
                           anchor="start", font=t.FONT_ARABIC, rtl=True))
    skills = ["Recognize", "Name", "Sound", "Write", "In words"]
    fixed = [("#", 34), ("Letter", 56), ("Name", 86)] + [(s, 58) for s in skills]
    fixed_w = sum(w for _, w in fixed)
    ndates = 8
    dw = (CW - fixed_w) / ndates
    legend_h = 24
    head_h = 34
    n = len(rows)
    row_h = min(24.0, (Y_BOTTOM - Y0 - head_h - legend_h) / n)
    table_h = head_h + n * row_h
    grid, content, marks = [], [], []
    # Header bands
    grid.append(t.rect(X0, Y0, CW, head_h, fill=t.C_HEAD, stroke=None))
    xs = [X0]
    for _, w in fixed:
        xs.append(xs[-1] + w)
    for _ in range(ndates):
        xs.append(xs[-1] + dw)
    sk0, sk1 = xs[3], xs[3 + len(skills)]
    grid.append(t.rect(sk0, Y0, sk1 - sk0, 14, fill=t.C_HEAD_GROUP, stroke=None))
    grid.append(t.rect(sk1, Y0, X1 - sk1, 14, fill=t.C_HEAD_GROUP, stroke=None))
    content.append(label((sk0 + sk1) / 2, Y0 + 10, "Skills · fill a quarter per step", anchor="middle", size=6.3 * t.PT))
    content.append(label((sk1 + X1) / 2, Y0 + 10, "Review dates · write the date, then a level 1–4", anchor="middle", size=6.3 * t.PT))
    for i, (lab, w) in enumerate(fixed):
        content.append(label(xs[i] + w / 2, Y0 + 28, lab, anchor="middle", size=6.3 * t.PT))
    for k in range(ndates):
        content.append(t.text(xs[8 + k] + dw / 2, Y0 + 28, "__ / __", size=7 * t.PT, fill=t.C_LABEL, anchor="middle"))
    # Rows
    yb = Y0 + head_h
    for r, (val, glyph, nm, special) in enumerate(rows):
        y = yb + r * row_h
        fill = t.C_PARCH if special else ("#F6F8FA" if r % 2 else None)
        if fill:
            grid.append(t.rect(X0, y, CW, row_h, fill=fill, stroke=None))
        cy = y + row_h / 2
        if val != "":
            content.append(t.text(xs[0] + 34 - 6, cy + 3.5, str(val), size=7.5 * t.PT, fill=t.C_LABEL, anchor="end"))
        if glyph:
            content.append(t.text(xs[1] + 28, cy + row_h * 0.3, glyph, size=row_h * 0.72, fill=t.C_LETTER,
                                  anchor="middle", font=font, rtl=rtl))
        if nm:
            content.append(t.text(xs[2] + 43, cy + 4, nm, size=8.5 * t.PT if rtl else 7.8 * t.PT, fill=t.C_SUB,
                                  anchor="middle", font=font, rtl=rtl))
        for s in range(len(skills)):
            marks += t.mastery_dot(xs[3 + s] + 29, cy, min(6.5, row_h * 0.3))
    # Grid lines
    ys = [Y0 + head_h + r * row_h for r in range(1, n)]
    grid.append(t.path(" ".join(f"M {fmt(X0)} {fmt(yy)} H {fmt(X1)}" for yy in ys), stroke=t.C_FAINT, sw=t.SW_RULE))
    grid.append(t.line(X0, Y0 + head_h, X1, Y0 + head_h, stroke=t.C_BORDER, sw=t.SW_BOX))
    vx = xs[1:-1]
    grid.append(t.path(" ".join(f"M {fmt(x)} {fmt(Y0 + (14 if x > sk0 + 1 and x != sk1 else 0))} V {fmt(Y0 + table_h)}" for x in vx),
                       stroke=t.C_FAINT, sw=t.SW_RULE))
    grid.append(t.path(f"M {fmt(sk0)} {fmt(Y0)} V {fmt(Y0 + table_h)} M {fmt(sk1)} {fmt(Y0)} V {fmt(Y0 + table_h)}",
                       stroke=t.C_BORDER, sw=t.SW_BOX))
    grid.append(t.rect(X0, Y0, CW, table_h, stroke=t.C_BORDER, sw=t.SW_BOX))
    # Legend
    ly = Y0 + table_h + 15
    lx = X0
    content.append(label(lx, ly + 3, "Mastery", size=6.5 * t.PT))
    lx += 56
    for frac, lab in ((0, "not yet"), (0.25, "introduced"), (0.5, "practicing"), (0.75, "nearly there"), (1, "mastered")):
        marks += t.mastery_dot(lx + 6, ly, 6, frac)
        content.append(t.text(lx + 16, ly + 3.5, lab, size=7.5 * t.PT, fill=t.C_SUB))
        lx += 26 + len(lab) * 5.4
    if any(s for *_, s in rows):
        grid.append(t.rect(lx + 10, ly - 6, 16, 12, fill=t.C_PARCH, stroke=t.C_FAINT, sw=0.3 * t.PT))
        content.append(t.text(lx + 32, ly + 3.5, "archaic / final / extended forms", size=7.5 * t.PT, fill=t.C_SUB))
    return doc(f"Manuscript – Progress Tracker ({name})", f"Progress Tracker · {name}",
               f"Mastery chart for {name}: letter rows, five skills with quarter-fill dots, eight review-date columns.",
               [("layer-frame", "Frame & header", head), ("layer-grid", "Table", grid),
                ("layer-content", "Letters & labels", content), ("layer-marks", "Mastery dots", marks)],
               f"Progress tracker: {name} letters × skills × dates")


# ---------------------------------------------------------------------------
def vocabulary():
    head = frame_layer("Vocabulary Practice", None, [("Name", 2.4), ("Date", 1.3), ("Script", 1.4), ("Topic", 2.2), ("Unit", 0.8)])
    gap = 12
    cw = (CW - gap) / 2
    ch = (Y_BOTTOM - Y0 - 3 * gap) / 4
    frames, cells, labels = [], [], []
    k = 0
    for r in range(4):
        for c in range(2):
            k += 1
            x = X0 + c * (cw + gap)
            y = Y0 + r * (ch + gap)
            frames.append(t.rect(x, y, cw, ch, fill="#FFFFFF", stroke=t.C_BORDER, sw=t.SW_BOX))
            pic = 4 * U
            frames += place(t.fine_grid(pic, pic), x + 8, y + (ch - pic) / 2)
            labels += place(t.marker(k, r=0.22 * U), x + 11, y + (ch - pic) / 2 + 3)
            wx = x + 8 + pic + 14
            labels.append(label(wx, y + 15, "Word"))
            labels.append(label(wx + 5.6 * U, y + 15, "Write it"))
            w_, h_, b = t.word_cell(5, tall=True)
            cells += place(b, wx, y + 19)
            w_, h_, b, _ = t.tall_cells(5, kind="writing", merged=False)
            cells += place(b, wx + 5.6 * U, y + 19)
            for i, lab in enumerate(("meaning", "sentence")):
                ly = y + 19 + 3 * U + 18 + i * 20
                if ly > y + ch - 6:
                    break
                if lab:
                    labels.append(t.text(wx, ly - 3, lab, size=6.5 * t.PT, fill=t.C_LABEL))
                frames.append(t.line(wx + (44 if lab else 0), ly, x + cw - 10, ly, stroke=t.C_RULE))
    return doc("Manuscript – Vocabulary Practice", "Vocabulary Practice",
               "Eight word cards: picture grid, 3-square-tall model word cell (5 squares), practice cells, meaning and sentence lines.",
               [("layer-frame", "Frame & header", head), ("layer-cards", "Cards", frames),
                ("layer-cells", "Word cells", cells), ("layer-labels", "Labels", labels)],
               "Eight word cards with picture box, word cell, practice and meaning")


# ---------------------------------------------------------------------------
def unit_planner():
    head = frame_layer("Unit / Weekly Planner", None, [("Unit", 2.6), ("Weeks", 1.0), ("Script", 1.3), ("Level / group", 1.6), ("Teacher", 1.8)])
    cols = [("Session", 0.09), ("Focus letters", 0.12), ("Objectives", 0.19), ("Activities", 0.23),
            ("Materials", 0.12), ("Homework", 0.12), ("Assessment / notes", 0.13)]
    xs = [X0]
    for _, f in cols:
        xs.append(xs[-1] + CW * f)
    hh, rh, n = 22, 84, 5
    th = hh + n * rh
    grid, content, marks = [], [], []
    grid.append(t.rect(X0, Y0, CW, hh, fill=t.C_HEAD, stroke=None))
    for i, (lab, _) in enumerate(cols):
        content.append(label(xs[i] + 7, Y0 + 14.5, lab, size=6.8 * t.PT))
    for r in range(n):
        y = Y0 + hh + r * rh
        if r % 2:
            grid.append(t.rect(X0, y, CW, rh, fill="#F8FAFB", stroke=None))
        content.append(t.text(xs[0] + 7, y + 16, f"Session {r + 1}", size=8.5 * t.PT, fill=t.C_TITLE, weight="700"))
        content.append(t.text(xs[0] + 7, y + 36, "date", size=6.5 * t.PT, fill=t.C_LABEL))
        grid.append(t.line(xs[0] + 7, y + 50, xs[1] - 7, y + 50, stroke=t.C_RULE, dash=t.PAD_DASH))
        content.append(t.text(xs[0] + 7, y + 72, "___ min", size=7 * t.PT, fill=t.C_LABEL))
        for c in range(1, len(cols)):
            grid += t.ruled_lines(xs[c] + 6, y, xs[c + 1] - xs[c] - 12, rh, step=21)
        if r:
            grid.append(t.line(X0, y, X1, y, stroke=t.C_BORDER, sw=0.4 * t.PT))
    grid.append(t.line(X0, Y0 + hh, X1, Y0 + hh, stroke=t.C_BORDER, sw=t.SW_BOX))
    grid.append(t.path(" ".join(f"M {fmt(x)} {fmt(Y0)} V {fmt(Y0 + th)}" for x in xs[1:-1]), stroke=t.C_FAINT, sw=t.SW_RULE))
    grid.append(t.rect(X0, Y0, CW, th, stroke=t.C_BORDER, sw=t.SW_BOX))
    y = Y0 + th + 12
    gw = CW * 0.55
    bh = Y_BOTTOM - y
    grid += t.section_box(X0, y, gw, bh, "Unit goals", rules=False)
    for i in range(8):
        cx = X0 + 10 + (i // 4) * (gw / 2)
        cy = y + 28 + (i % 4) * ((bh - 34) / 4)
        marks += place(t.checkbox(), cx, cy)
        grid.append(t.line(cx + 0.5 * U + 6, cy + 0.5 * U, cx + gw / 2 - 20, cy + 0.5 * U, stroke=t.C_RULE))
    grid += t.section_box(X0 + gw + 12, y, CW - gw - 12, bh, "Review & reflection", fill="#FFFDF8")
    return doc("Manuscript – Unit Planner", "Unit / Weekly Planner",
               "Five sessions × focus letters, objectives, activities, materials, homework, assessment; unit goals and reflection.",
               [("layer-frame", "Frame & header", head), ("layer-grid", "Table", grid),
                ("layer-labels", "Labels", content), ("layer-marks", "Checkboxes", marks)],
               "Five-session unit planner with goals checklist")


# ---------------------------------------------------------------------------
def assessment():
    head = frame_layer("Assessment", None, [("Name", 2.3), ("Date", 1.2), ("Script", 1.2), ("Lesson / unit", 1.4), ("Score", 1.0)])
    lw = 480
    rx = X0 + lw + 12
    rw = X1 - rx
    sec, cells, marks = [], [], []
    # A
    ah = 18 + 8 + 2 * (2 * U) + 10 + 8
    sec += t.section_box(X0, Y0, lw, ah, "A · Write the letter you hear", rules=False)
    total = 6 * 2 * U + 5 * 10
    for i in range(12):
        cx = X0 + (lw - total) / 2 + (i % 6) * (2 * U + 10)
        cy = Y0 + 26 + (i // 6) * (2 * U + 10)
        w_, h_, b, _ = t.cells_block(1, 1, u=2 * U, padded=False)
        cells += place(b + [t.rect(0, 0, 2 * U, 2 * U, stroke=t.C_OUTER, sw=t.SW_OUTER)], cx, cy)
        marks += place(t.marker(i + 1, r=0.2 * U), cx + 2, cy + 2)
    # B
    y = Y0 + ah + 12
    bh = 18 + 8 + 3 * (2 * U + 8)
    sec += t.section_box(X0, y, lw, bh, "B · Write the word you hear", rules=False)
    for i in range(6):
        cx = X0 + 14 + (i % 2) * (lw / 2)
        cy = y + 26 + (i // 2) * (2 * U + 8)
        marks += place(t.marker(i + 1, r=0.24 * U), cx, cy + U - 0.24 * U)
        w_, h_, b = t.word_cell(6)
        cells += place(b, cx + 0.7 * U, cy)
    y += bh + 12
    sh = 64
    sec += t.section_box(X0, y, lw, sh, "How did I do?", rules=False)
    marks += place(t.stars3(), X0 + 14, y + 28)
    marks += place(t.smileys3(), X0 + 14 + 4 * U, y + 28)
    marks += place(t.scale_1_to_5(), X0 + 14 + 8.5 * U, y + 28)
    y += sh + 12
    stamp = 2.5 * U
    sec += t.section_box(X0, y, lw - stamp - 14, Y_BOTTOM - y, "Teacher comment", fill="#FFFDF8")
    marks += place(t.stamp_circle(d=stamp), X0 + lw - stamp, y + (Y_BOTTOM - y - stamp) / 2)
    # C
    ch = 26 + 6 * 1.25 * U + 8
    sec += t.section_box(rx, Y0, rw, ch, "C · Connect each letter to its name", rules=False)
    mw = 12 * U
    marks += place(t.matching_column(6, w=mw, row_h=1.25 * U), rx + (rw - mw) / 2, Y0 + 26)
    # D rubric
    y = Y0 + ch + 12
    crit = ["Letter shape", "Size & position in the square", "Stroke order & direction", "Spacing", "Neatness & consistency"]
    levels = ["1 Beginning", "2 Developing", "3 Proficient", "4 Excellent"]
    hr, rr = 26, 38
    dh = 18 + hr + len(crit) * rr
    sec += t.section_box(rx, y, rw, dh, "D · Rubric", rules=False)
    c0 = 150
    lwid = (rw - c0) / 4
    ty = y + 18
    sec.append(t.rect(rx, ty, rw, hr, fill=t.C_HEAD, stroke=None))
    sec.append(t.rect(rx, ty + hr, c0, len(crit) * rr, fill="#F8FAFB", stroke=None))
    for j, lv in enumerate(levels):
        sec.append(t.text(rx + c0 + j * lwid + lwid / 2, ty + 17, lv, size=7.5 * t.PT, fill=t.C_TITLE, anchor="middle", weight="700"))
    for i, cr in enumerate(crit):
        yy = ty + hr + i * rr
        sec.append(t.text(rx + 8, yy + rr / 2 + 3.5, cr, size=8 * t.PT, fill=t.C_SUB))
        for j in range(4):
            marks.append(t.circle(rx + c0 + (j + 1) * lwid - 10, yy + rr - 10, 4.5, fill="#FFFFFF", stroke=t.C_SUB, sw=0.5 * t.PT))
    sec.append(t.path(" ".join(f"M {fmt(rx)} {fmt(ty + hr + i * rr)} H {fmt(rx + rw)}" for i in range(len(crit))),
                      stroke=t.C_FAINT, sw=t.SW_RULE))
    sec.append(t.path(" ".join(f"M {fmt(rx + c0 + j * lwid)} {fmt(ty)} V {fmt(ty + hr + len(crit) * rr)}" for j in range(4)),
                      stroke=t.C_FAINT, sw=t.SW_RULE))
    # Score
    y += dh + 12
    sec += t.section_box(rx, y, rw, Y_BOTTOM - y, "Result", rules=False)
    yy = y + 40
    sec.append(t.text(rx + 10, yy, "Total", size=9 * t.PT, fill=t.C_TITLE, weight="700"))
    sec.append(t.line(rx + 46, yy + 2, rx + 96, yy + 2, stroke=t.C_RULE))
    sec.append(t.text(rx + 102, yy, "/", size=9 * t.PT, fill=t.C_TITLE))
    sec.append(t.line(rx + 112, yy + 2, rx + 162, yy + 2, stroke=t.C_RULE))
    ox = rx + 190
    for lab in ("introduced", "practicing", "mastered"):
        marks += place(t.checkbox(), ox, yy - 11)
        sec.append(t.text(ox + 0.5 * U + 5, yy, lab, size=8 * t.PT, fill=t.C_SUB))
        ox += 0.5 * U + 14 + len(lab) * 5.6
    yy += 40
    sec.append(t.text(rx + 10, yy, "Teacher", size=8 * t.PT, fill=t.C_SUB))
    sec.append(t.line(rx + 60, yy + 2, rx + rw - 10, yy + 2, stroke=t.C_RULE))
    return doc("Manuscript – Assessment", "Assessment",
               "Quiz: letter dictation (12), word dictation (6), matching, self-assessment, 5-criterion rubric, result, teacher comment, stamp.",
               [("layer-frame", "Frame & header", head), ("layer-sections", "Sections", sec),
                ("layer-cells", "Writing cells", cells), ("layer-marks", "Markers & checkboxes", marks)],
               "Quiz sheet with dictation, matching and a rubric")


# ---------------------------------------------------------------------------
def certificate():
    orn, txt, lines = [], [], []
    orn.append(t.rect(M, M, CW, H - 2 * M, fill=t.C_PARCH, stroke=t.C_OUTER, sw=1.2 * t.PT))
    inset = 10
    orn.append(t.rect(M + inset, M + inset, CW - 2 * inset, H - 2 * M - 2 * inset, fill="#FFFDF8", stroke=t.C_GOLD, sw=0.7 * t.PT))
    S = 3.2 * U
    fl = t.corner_flourish(S)
    ix0, iy0 = M + inset + 6, M + inset + 6
    ix1, iy1 = W - M - inset - 6 - S, H - M - inset - 6 - S
    for fx, fy, ox, oy in ((0, 0, ix0, iy0), (1, 0, ix1, iy0), (0, 1, ix0, iy1), (1, 1, ix1, iy1)):
        orn += place(t.flipped(fl, S, S, fx, fy), ox, oy)
    cx = W / 2
    txt.append(t.text(cx, 200, "CERTIFICATE OF COMPLETION", size=26 * t.PT, fill=t.C_TITLE, anchor="middle",
                      font=t.FONT_SERIF, weight="700", spacing=3))
    orn += place(t.divider(16 * U), cx - 8 * U, 218)
    orn += place(t.fleuron(1.2 * U), cx - 1.2 * U / 2, 108)
    txt.append(t.text(cx, 290, "This certificate is presented to", size=13 * t.PT, fill=t.C_SUB, anchor="middle", font=t.FONT_SERIF))
    lines.append(t.line(cx - 230, 360, cx + 230, 360, stroke=t.C_RULE, sw=0.6 * t.PT))
    txt.append(t.text(cx, 376, "name", size=7 * t.PT, fill=t.C_LABEL, anchor="middle"))
    txt.append(t.text(cx, 420, "for completing", size=13 * t.PT, fill=t.C_SUB, anchor="middle", font=t.FONT_SERIF))
    lines.append(t.line(cx - 230, 480, cx + 230, 480, stroke=t.C_RULE, sw=0.6 * t.PT))
    txt.append(t.text(cx, 496, "course · script · level", size=7 * t.PT, fill=t.C_LABEL, anchor="middle"))
    sd = 3.6 * U
    orn += place(t.stamp_circle(d=sd), cx - sd / 2, 560)
    txt.append(t.text(cx, 560 + sd + 14, "seal", size=7 * t.PT, fill=t.C_LABEL, anchor="middle"))
    for x0, lab in ((cx - 380, "date"), (cx + 160, "teacher")):
        lines.append(t.line(x0, 620, x0 + 220, 620, stroke=t.C_RULE, sw=0.6 * t.PT))
        txt.append(t.text(x0 + 110, 636, lab, size=7 * t.PT, fill=t.C_LABEL, anchor="middle"))
    return doc("Manuscript – Certificate", "Certificate of Completion",
               "Certificate with parchment frame, corner flourishes, name/course lines, date, teacher signature and seal circle.",
               [("layer-ornaments", "Ornaments", orn), ("layer-lines", "Lines", lines), ("layer-text", "Text", txt)],
               "Certificate of completion with ornament frame")


PAGES = [
    ("01_lesson_plan", lesson_plan),
    ("02_letter_of_the_day", letter_of_the_day),
    ("03_progress_tracker_hebrew", lambda: progress_tracker("hebrew")),
    ("03_progress_tracker_arabic", lambda: progress_tracker("arabic")),
    ("03_progress_tracker_greek", lambda: progress_tracker("greek")),
    ("03_progress_tracker_cyrillic", lambda: progress_tracker("cyrillic")),
    ("03_progress_tracker_latin", lambda: progress_tracker("latin")),
    ("03_progress_tracker_blank", lambda: progress_tracker("blank")),
    ("04_vocabulary", vocabulary),
    ("05_unit_planner", unit_planner),
    ("06_assessment", assessment),
    ("07_certificate", certificate),
]


def build(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, fn in PAGES:
        p = out_dir / f"manuscript_{name}.svg"
        p.write_text(fn(), encoding="utf-8")
        paths.append(p)
    return paths


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "toolkit" / "templates"
    for p in build(out):
        print(p)
