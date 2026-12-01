Manuscript Practice — Teaching Toolkit
=====================================

Everything is built on the manuscript template unit: 11/36 in squares
(29.333 px at 96 px/in), US Letter landscape, Noto fonts, Inkscape layers.

Contents
--------

The zip (manuscript_toolkit.zip) holds only symbols/, templates/, tools/,
extensions/, README.txt and inkscape_tutorial.pdf. The pdf/, samples/ and preview/
folders are built alongside the toolkit for you to look at, but they are
left out of the zip to keep it small; rebuild them anytime with the tools.


inkscape_tutorial.pdf   A 25-page practical Inkscape guide (Windows, Inkscape 1.2-1.4): interface,
                        shortcuts, Symbols panel, clones vs copies, editable text in symbols, making
                        your own symbol collection, scanning calligraphy into symbols, snapping and
                        the 11/36 in grid, Align/Distribute/Transform, dividing shapes, layers,
                        templates, printing and booklets, RTL text, export, troubleshooting, and how to install and use the Manuscript extensions.

symbols/      One Inkscape symbol library (Symbols panel: "Manuscript – Glyphs")
  manuscript_glyphs.svg        "Manuscript – Glyphs"        34 pieces, all of them artwork that is easier to drag than
                               to generate. 32 glyph outlines (no font needed): the seven classical
                               planets, Uranus, Neptune, Pluto, the lunar nodes, the twelve zodiac signs,
                               the four alchemical elements (each its own piece because the orientation
                               and bar carry the meaning), the Spirit wheel, sulfur, salt and a circled
                               cross; plus 2 ornaments (a corner flourish and a fleuron).
                               Everything that can be calculated is made by an extension instead:
                               grids, cells, numerals, teaching pieces, every line, shape, star, canon,
                               sacred-geometry figure, grid, mark and the Tree of Life (see extensions/).
                               This release replaced the earlier seven libraries (321 symbols:
                               Grids, Teaching, Ornaments, Arabic Forms, Numerals, Geometry, Esoteric) with
                               this one file; delete the old files from your symbols folder.

templates/    Page templates (editable SVG, Inkscape layers, text kept as text)
  - manuscript_00_back_alphabets.svg
  - manuscript_00_front.svg
  - manuscript_01_lesson_plan.svg
  - manuscript_02_letter_of_the_day.svg
  - manuscript_03_progress_tracker_arabic.svg
  - manuscript_03_progress_tracker_blank.svg
  - manuscript_03_progress_tracker_cyrillic.svg
  - manuscript_03_progress_tracker_greek.svg
  - manuscript_03_progress_tracker_hebrew.svg
  - manuscript_03_progress_tracker_latin.svg
  - manuscript_04_vocabulary.svg
  - manuscript_05_unit_planner.svg
  - manuscript_06_assessment.svg
  - manuscript_07_certificate.svg
  - manuscript_08_full_grid.svg
  - manuscript_08_full_grid_padded.svg
  - manuscript_09_arabic_forms_1.svg
  - manuscript_09_arabic_forms_2.svg
  - manuscript_09_arabic_forms_3.svg
  - manuscript_09_arabic_forms_4.svg
  - manuscript_09_arabic_forms_5.svg
  - manuscript_10_nikud_1.svg
  - manuscript_10_nikud_2.svg
  - manuscript_11_harakat_1.svg
  - manuscript_11_harakat_2.svg
  - manuscript_12_stroke_arabic.svg
  - manuscript_12_stroke_cyrillic_lower.svg
  - manuscript_12_stroke_cyrillic_upper.svg
  - manuscript_12_stroke_greek_lower.svg
  - manuscript_12_stroke_greek_upper.svg
  - manuscript_12_stroke_hebrew.svg
  - manuscript_12_stroke_latin_lower.svg
  - manuscript_12_stroke_latin_upper.svg
  - manuscript_12_stroke_numerals_arabic.svg
  - manuscript_12_stroke_numerals_letters.svg
  - manuscript_12_stroke_numerals_western.svg
  - manuscript_13_numerals_examples.svg
  - manuscript_13_numerals_notes_1.svg
  - manuscript_13_numerals_notes_2.svg
  - manuscript_13_numerals_reference_1.svg
  - manuscript_13_numerals_reference_2.svg
  - manuscript_13_numerals_roman_chart.svg
  - manuscript_14_numerals_arabic_1.svg
  - manuscript_14_numerals_arabic_2.svg
  - manuscript_14_numerals_arabic_3.svg
  - manuscript_14_numerals_greek_1.svg
  - manuscript_14_numerals_greek_2.svg
  - manuscript_14_numerals_greek_3.svg
  - manuscript_14_numerals_greek_4.svg
  - manuscript_14_numerals_hebrew_1.svg
  - manuscript_14_numerals_hebrew_2.svg
  - manuscript_14_numerals_hebrew_3.svg
  - manuscript_14_numerals_hebrew_4.svg
  - manuscript_14_numerals_roman_1.svg
  - manuscript_14_numerals_roman_2.svg
  - manuscript_14_numerals_roman_3.svg
  - manuscript_14_numerals_slavonic_1.svg
  - manuscript_14_numerals_slavonic_2.svg
  - manuscript_14_numerals_slavonic_3.svg
  - manuscript_14_numerals_slavonic_4.svg
  - manuscript_14_numerals_western_1.svg
  - manuscript_14_numerals_western_2.svg
  - manuscript_15_transliteration_1.svg
  - manuscript_15_transliteration_2.svg
  - manuscript_15_transliteration_3.svg
  - manuscript_16_kabbalah_correspondences_1.svg
  - manuscript_16_kabbalah_correspondences_2.svg

  New in this release:
  08_full_grid           the whole page in letter squares: 34 x 26 squares of 11/36 in
                         (10.389 x 7.944 in), centred inside a 0.25 in printer-safe
                         margin (0.306 in at the sides, 0.278 in top/bottom). No title,
                         drawing areas, gutter or columns. A hidden "Helper midlines" layer can
                         be switched on. (36 x 27 squares would need 11 x 8.25 in with no margin
                         at all, more than any printer prints edge to edge.)
  08_full_grid_padded    same width, 17 writing rows with shared half-square padding.
  09_arabic_forms_1–5    all 28 letters (hijāʾī order) in isolated, initial, medial and final
                         form; each form has a model, a tracing and a blank cell, all 3 squares
                         tall, with the baseline at the bottom of the middle square so there is
                         room for ascenders (alif, lam, kaf) and descenders (ra, waw, mim, nun,
                         ya and the final forms). Pages 1–4: the 22 letters that join on both
                         sides (6, 6, 5, 5). Page 5: the six non-connecting letters ا د ذ ر ز و
                         (their initial = isolated and medial = final, shaded) plus lam-alif.
                         Shaped with zero-width joiners in Noto Naskh Arabic.
  10_nikud_1–2           Hebrew vowel marks: kamatz, patach, tsere, segol, hiriq, holam, kubutz,
                         shuruk, sheva, hataf patach/segol/kamatz, dagesh. Cells have a 1.25-square
                         body and 0.70-square mark bands above and below.
  11_harakat_1–2         Arabic marks: fatha, kasra, damma, sukun, shadda, fathatan, kasratan,
                         dammatan, madda. Cells have a 2-square-tall body (so descenders stay
                         inside it) and 0.60-square mark bands above and below. Each row has
                         the mark name, three reference letters, tracing cells and blank cells,
                         then free-practice rows.
  12_stroke_numerals_*   stroke-order guides for Western digits 0–9; Arabic-Indic ٠–٩ with the
                         three Persian/Urdu shapes (tinted); and the archaic Greek/Slavonic numeral
                         letters and signs (ϛ ϟ ϡ ϙ ϝ ѕ є ѳ ѯ ѱ ѡ ѹ і ѻ, keraia, lower sign, ҂).
                         Approximate, like the other stroke sheets. The ordinary letters used as
                         numerals reuse the Hebrew / Greek / Cyrillic / Latin stroke sheets.
  13_numerals_*          reference and rule pages: reference_1–2 line up Western, Arabic-Indic,
                         Persian/Urdu, Hebrew, Greek, Roman, Slavonic and abjad by value (0–9,
                         10–90, 100–900, 1000/2000/5000, and 11/15/16/19), in the style of the
                         back alphabet sheet; examples = 1987 / 5786 / 2026 in every system (the
                         answers to the compose exercises); roman_chart = I to C; notes_1–2 = the
                         rules of each system (Hebrew gematria with 15 = ט״ו and 16 = ט״ז, geresh and
                         gershayim, thousands; Greek keraia, lower sign, stigma/koppa/sampi; Church
                         Slavonic titlo and ҂; Roman subtractive pairs and vinculum; digits; abjad)
                         with worked examples.
  14_numerals_<system>_n practice pages. Every item has a value block, a model cell, tracing cells
                         and blank cells, all 3 squares tall (baseline at 2 squares), two items per
                         row, six rows per page. western 1–2, arabic 1–3 (digits, the Persian
                         variants, compose), hebrew 1–4, greek 1–4, roman 1–3, slavonic 1–4. The last
                         page of each system is "compose": write 1987, 5786 and 2026 (model +
                         tracing, then three free rows). Hebrew and Arabic pages run right to left;
                         digit strings still read left to right.
  15_transliteration_1–3 transliteration charts (US Letter landscape, live text, tinted cells).
                         1 = by lineage and order: one row per letter position, Phoenician with
                         Hebrew and Arabic (abjad order) on the Semitic side, then Greek (capital,
                         small, name, number), Cyrillic and Latin, with the English letters, a
                         scholarly romanization and the IPA value. Gold cells mark where the lineage
                         breaks (alef is a silent glottal stop but alpha is "a"; hē to epsilon; wāw
                         splitting into digamma and upsilon, then F U V W Y; ḥēt to eta and H; ʿayin to
                         omicron and O; qōp to koppa and Q); grey "—" cells have no counterpart; the
                         six rows after tāw are the Greek additions, the Hebrew final forms (500–900)
                         and Arabic's six extra letters. So "Alef = Alpha = A" can be read across.
                         2 and 3 = by sound: vowels, stops, fricatives (2); sibilants and affricates,
                         nasals, liquids and glides, gutturals and emphatics (3). Each sound shows the
                         letter in Hebrew, Greek, Arabic and Cyrillic with its romanization, and the
                         popular English spelling. Page 2 states the scheme each column follows;
                         page 3 adds a digraph strip (sh kh th dh gh ts ch zh ph ps) and a diacritic
                         strip (ʾ ʿ ḥ ṭ ṣ ḍ ẓ, macron, caron, DIN 31635 and SBL academic marks).
                         Schemes: Hebrew = SBL Handbook of Style general-purpose (academic forms in
                         grey); Greek = Classical (scholarly) transliteration as in SBL; Arabic = DIN
                         31635 (ALA-LC differences in grey); Cyrillic = ISO 9:1995 (scientific /
                         Slavist differences in grey); English = popular spelling, not a standard.
                         Conventions vary by school and tutor: edit the text freely, it is all live.
  16_kabbalah_correspondences_1–2  teaching references for Kabbalah. Page 1: the 22 Hebrew letters in
                         the three classes of Sefer Yetzirah: 3 mothers (א מ ש = air, water, fire), 7
                         doubles (= the planets) and 12 simples (= the zodiac signs and Hebrew months). Each
                         card has a 3-square-tall model cell for the letter, its number and its Golden Dawn
                         path number. The doubles show two planet orders side by side because they disagree on
                         every letter: SY = Sefer Yetzirah ch. 4 (Gra version: Bet Moon, Gimel Mars, Dalet Sun, Kaf
                         Venus, Pe Mercury, Resh Saturn, Tav Jupiter) and GD = Golden Dawn (Bet Mercury, Gimel
                         Moon, Dalet Venus, Kaf Jupiter, Pe Mars, Resh Sun, Tav Saturn). Page 2: the Tree of Life
                         (Kircher / Golden Dawn layout, Pillar of Mercy on the right, letters on paths 11-32) and a
                         table of the ten sephiroth and Daath with Hebrew names, meanings, planets (Golden Dawn) and
                         pillars. Small type on both pages says attributions vary by tradition (the Thoth tradition
                         swaps He and Tsadi); confirm against your own source. Symbols are outlines; text is live.
  12_stroke_*            stroke-order reference sheets: Hebrew block, Arabic isolated forms,
                         Greek, Cyrillic (modern Russian 33) and Latin, capitals and small letters.
                         Numbered strokes, a start dot and a direction arrow for each stroke;
                         dots are one step.
                         THESE ARE APPROXIMATE GUIDES. They follow common classroom conventions
                         (top to bottom; left to right for Latin, Greek and Cyrillic; right to left
                         for Hebrew and Arabic), but schools and teachers differ, and some letters
                         (Hebrew א ש צ, Arabic ك ه, Greek ξ ζ) are taught several ways. Check them
                         against the method you teach and edit the "Stroke guides" layer freely.

extensions/   Inkscape extensions (Extensions > Manuscript): 15 menu items that ask you for
              numbers and draw the result, instead of hunting for a symbol. Each is a pair of
              files (.inx = the dialog, .py = the code); manuscript_common.py, manuscript_pen.py,
              manuscript_pieces.py and manuscript_keys.py are shared helpers, so copy EVERY file in
              the folder (34 files). See "Extensions" below to install and use.
  Manuscript                  Angle Line... (line, dashed, bent arc, arrows), Divide Shape...
                              (rays, strips, N x N triangles, nested, diagonals, stars), Tree of Life...
  Manuscript > Geometry       Triangle Constructions... , Rectangles, Golden and Root... ,
                              Circle Divisions... , Sacred Geometry... , Pattern Grids... ,
                              Page Canon and Villard... , Marks...
  Manuscript > Cells and Teaching   Cell Grid... , Cell Text... (with Latin-key typing and
                              Arabic letter forms), Teaching Piece... , Ornaments... ,
                              Letter Keyboard... (on-screen Hebrew / Greek / Arabic keyboard)

pdf/          Print-ready PDFs of every template (text converted to outlines),
              manuscript_toolkit_all_pages.pdf (every template in one file), the vocabulary
              samples, numbers_sample.pdf, and booklet_practice_sample.pdf.

samples/      Example output: tracing worksheet (Hebrew אבג), the same with --stroke-guides,
              vocabulary sheets from the three sample CSVs, numeral practice sheets from make_numbers.py
              (Hebrew, Greek, Roman and an answer key), and the booklet sample with its plan.

tools/        The Python generators (Python 3, fontTools, pypdf for booklets, Inkscape on PATH,
              Noto fonts). Run them from inside tools/.

  make_worksheet.py   tracing worksheets for any letters
      python3 make_worksheet.py --script hebrew --letters אבג --pdf --png
      python3 make_worksheet.py --script latin --letters "Aa Bb" --stroke-guides --pdf
      --stroke-guides shows the numbered stroke guide in each model square.
      Model and practice cells are 3 squares tall (baseline at 2u) so Arabic
      and other descenders stay inside the rectangle.

  make_vocab.py       vocabulary sheets from a CSV word list
      python3 make_vocab.py vocab_samples/vocab_hebrew.csv --title "Unit 1" --pdf --png
      Columns: word, transliteration, meaning, script (script optional; detected from the
      letters). 6 words per page, as many pages as needed. Each word gets a 3-square-tall
      model word cell, a tracing word cell and practice squares to the end of the row;
      Hebrew and Arabic rows run right to left.

  check_overflow.py   verify that prefilled glyphs stay inside their cell rectangles
      python3 check_overflow.py --dir templates --dir samples

  make_numbers.py     numeral practice sheets for any numbers, in any system
      python3 make_numbers.py 1987 5786 2026 --pdf --png
      python3 make_numbers.py 1-12 100 --systems hebrew,greek,roman --title "Unit 4" --key --pdf
      python3 make_numbers.py 2026 --convert        (print Western, Arabic-Indic, Persian, Hebrew,
                                                     Greek, Roman and Slavonic forms)
      Systems: western arabic persian hebrew greek roman slavonic abjad (abjad: 1–1999).
      One page set per system (six numbers per page; model + tracing + blank cells, 3 squares
      tall; Hebrew and Arabic mirrored). --mode trace or blank removes the model;
      --key adds an answer-key page. numerals.py holds the converters
      (convert("hebrew", 5786) -> ה׳תשפ״ו) and can be imported on its own.

  make_booklet.py     saddle-stitch booklet imposition
      python3 make_booklet.py pages.pdf -o booklet.pdf
      python3 make_booklet.py pages.pdf -o booklet.pdf --sheet tabloid   (Letter pages at 100%)
      python3 make_booklet.py pages.pdf -o booklet.pdf --rtl             (opens right to left)
      python3 make_booklet.py pages.pdf -o booklet.pdf --no-rotate       (pages stay upright)

  make_tutorial.py    builds inkscape_tutorial.pdf (the Inkscape guide, 20 pages)
      python3 make_tutorial.py inkscape_tutorial.pdf      (needs Google Chrome or Chromium)

  make_toolkit.py     rebuilds everything, including this zip.


Install on Windows
------------------

1. Close Inkscape.
2. Press Win+R, type  %APPDATA%\inkscape  and press Enter.
   (If there is no "symbols" or "templates" folder there, create it.)
3. Symbols: copy manuscript_glyphs.svg from symbols\ into
       %APPDATA%\inkscape\symbols\
   If you installed the earlier libraries (manuscript_grids.svg, manuscript_teaching.svg,
   manuscript_ornaments.svg, manuscript_arabic_forms.svg, manuscript_numerals.svg,
   manuscript_geometry.svg, manuscript_esoteric.svg or the very first manuscript_symbols.svg),
   DELETE them: their pieces are now extensions.
4. Templates: copy the files from templates\ into
       %APPDATA%\inkscape\templates\
5. Extensions: find the "User extensions" folder. In Inkscape it is Edit > Preferences >
   System > "User extensions"; on Windows it is
       C:\Users\<you>\AppData\Roaming\inkscape\extensions
   (the same as %APPDATA%\inkscape\extensions). FIRST delete every old manuscript_* file
   there, then copy ALL the files from the toolkit's extensions\ folder (.inx, .py) straight
   into that folder, not into a sub-folder.
   EASIEST (Windows, macOS, Linux): close Inkscape, unzip the whole toolkit, open a terminal or
   Command Prompt in that folder and run   py update.py --install-only   (Windows) or
   python3 update.py --install-only   (macOS, Linux). It finds Inkscape's user folder, deletes the
   old manuscript_* files, copies every new file and checks that they all arrived. Add --dry-run to
   preview it, --yes to skip questions, --config-dir PATH to choose the folder.
   Every file must be replaced together: a new .inx with an old .py makes Apply and Live
   preview fail with an "unrecognized arguments: --tab=..." message.
6. Start Inkscape again. The extensions appear under Extensions > Manuscript (and its
   Geometry and Cells and Teaching submenus). If the Manuscript menu is missing, check the
   files sit directly in the User extensions folder and that no old copy was left behind.

   Dialogs and the screen: Inkscape's extension dialogs cannot scroll or be resized, so the
   options are split into TABS (Shape, Metatron, Rings, Spirals, Look ...) to keep every
   dialog short enough for a laptop screen. Click a tab to reach more options, then press
   Apply. Tip: if a dialog is ever taller than your screen, press Tab until Apply is
   highlighted and press Space.

Symbols:   Object › Symbols (Ctrl+Shift+Y). The library dropdown defaults to
           "Current document", so switch it to one of the "Manuscript – …" sets.
Templates: File › New from Template (Ctrl+Alt+N), then look under the
           user/custom templates (search "manuscript"). You can also just open a
           template file and use File › Save As to start a new page.

Linux:  ~/.config/inkscape/symbols/  and  ~/.config/inkscape/templates/  and  ~/.config/inkscape/extensions/
macOS:  ~/Library/Application Support/org.inkscape.Inkscape/config/inkscape/
        (symbols/, templates/ and extensions/ inside it)

Fonts: install Noto Sans, Noto Serif, Noto Serif Hebrew and Noto Naskh Arabic
(free, fonts.google.com/noto) on Windows so editable text looks as designed.
The PDFs don't need them.


Extensions
----------

Open Extensions > Manuscript > ... , fill in the dialog and tick Live preview to see the
result before you press Apply. Nothing is changed if you press Close. New objects go into
the current layer, centred on whatever is selected, or on the middle of the page when
nothing is selected. Lengths can be typed in in, mm, px or "cells" (1 cell = 11/36 in).
Every dialog lists the shapes in the order of the menu below; each drawing is one group whose
parts (outline, divisions, circles, labels ...) are separate paths you can restyle.
Angles are always COUNTER-CLOCKWISE from horizontal as you see them (0 = right, 90 = up).

Extensions > Manuscript
  Angle Line...     Angle, Length + unit, anchor (Start or Centre), line style (solid, dashed,
                    dash-dot), Bend (0 = straight; 90 = quarter-turn arc; 270 = curved stroke
                    arrow), stroke width and colour, arrowhead at the end and/or the start
                    (both = a dimension line). Replaces every line and arrow symbol.
  Divide Shape...   Sides (3 to 60) and side length; divide by equal-angle rays, equal-AREA
                    strips, N x N small triangles (triangle), nested polygons through the side
                    midpoints, all diagonals, centre to corners, or symmetry axes; "star step"
                    k draws the star polygon n over k (5/2 pentagram, 7/3, 8/3 ...);
                    optional incircle, circumcircle and centre dot.
  Tree of Life...   The whole Tree (10 sephiroth, Daath, 22 paths; Kircher / Golden Dawn
                    layout) or one sephirah or one path disc. Labels are real text: none, #,
                    numbers 1-10, Hebrew names or transliterated names; path discs show
                    Hebrew letters, path numbers 11-32 or #.

Extensions > Manuscript > Geometry
  Triangle Constructions...   Equilateral, scalene, 3-4-5, 30-60-90, 45-45-90 or golden triangle
                    by base length; divide in halves (median or equal-area), a fan of N parts,
                    N equal-AREA strips, N x N small triangles or three parts from the centroid;
                    medians, altitudes (with right-angle marks), bisectors, perpendicular
                    bisectors, incircle, circumcircle, medial triangle, Euler line, vertex labels.
  Rectangles, Golden and Root...   Golden, square, 3:2, 4:3, 16:9, 1:2, root 2 / 3 / 5 or a custom
                    ratio, landscape or portrait; outline, grid (columns x rows), centre cross,
                    diagonals, rule of thirds, diamond, nested midpoint rectangles, circles,
                    diagonal + perpendicular, removed squares, golden spiral, Fibonacci squares,
                    compass construction of the golden ratio, root rectangles in a square.
  Circle Divisions...   N equal sectors, N equal-width or equal-AREA rings, polar grid, axes with
                    ticks, 360 and 180 degree protractors, clock face.
  Sacred Geometry...   Seed, Flower and Fruit of Life, Metatron's cube, vesica piscis (+ triangle or
                    rhombus), N circles around a ring (3, 4, 5 ...), overlapping-circle lattice,
                    Islamic N-fold star rosette, star-and-cross patch, and
                    "Metatron rings": the Metatron's-cube circles (middle circle, 6 touching,
                    continuing outward) as many layers as you like (default 6 arms x 6), a linking ring
                    for every layer, optional spokes; circles, rings and spokes are separate
                    sub-groups (Layer 1..n, Ring 1..n) so each layer can be recoloured. Tick "Spiral lines" for
                    spirals through the circle centres: from each outermost circle one layer in and
                    one arm round (clockwise, counter-clockwise or both), to the middle; straight or
                    smooth, any number of arms to turn per layer, own colour and width, one path per
                    spiral inside a "Spirals" group.
  Pattern Grids...   Triangular lines or dots, square dots, honeycomb, isometric cube grid (hidden
                    edges dashed), polar grid, one- and two-point perspective grids.
  Page Canon and Villard...   Van de Graaf / Tschichold page canon (spread, diagonals, 9 x 9 grid,
                    text block, margins) and the Villard division into N equal parts.
  Marks...          Right-angle, equal-length ticks, parallel chevrons, centre point and line,
                    construction line, bracket, brace, leader with label, dimension line, dot,
                    ring, plus, cross, focus, golden-section line.

Extensions > Manuscript > Cells and Teaching
  Cell Grid...      Plain cells, "writing" cells (template look), "tracing" cells (dashed), Hebrew
                    vowel cells, wide Arabic vowel cells (plain or tracing) and the fine quarter-cell
                    drawing grid. Rows, columns, squares per cell, tall rows, padding guides, size.
  Cell Text...      Type or paste text, one character per cell. "Type with Latin keys": shalom ->
                    Hebrew, alpha -> Greek, salAm -> Arabic. Layouts: one letter per cell, one word
                    per box (Arabic stays joined) or Arabic letter forms (isolated, final, medial,
                    initial in four cells). Cell styles plain / writing / tracing, 1-12 squares per
                    cell (numerals), tall cells, padding, faint tracing letters, a romanisation label
                    under each letter, right to left, font ("auto" picks Noto, then David / Times
                    New Roman / Arial / Segoe UI). Every character is an editable text object.
  Teaching Piece... Stroke marker, letter model, checkbox, 3 stars, 3 smileys, 1-5 scale, teacher
                    note box, lesson header, dictation lines, matching column, direction marker,
                    rubric cell or row, stamp circle.
  Ornaments...      Initial box, illuminated frame, corner flourish (flip H / V), fleuron, divider,
                    margin vine, any size.
  Letter Keyboard...   An on-screen keyboard window: tabs for Hebrew (letters, finals, nikud),
                    Greek (lower, upper, accents), Arabic (letters, hamza forms, Persian, harakat,
                    digits), Cyrillic, Latin diacritics and numeral signs. Click keys to fill the
                    text box (Space, new row, Backspace, Clear; or type with Latin keys), set the
                    cell options, press "Insert into drawing". The window has its own live
                    preview under the text box: it draws the cells and letters as they will be
                    inserted (same cell size, rows, tall guides, right-to-left order and font) and
                    updates with every key or option. If the preview cannot start (it needs the
                    PangoCairo / pycairo parts of Inkscape's GTK), a note says so and the keyboard
                    still works. If the window cannot start at all, an error message says why and
                    points to Cell Text.

Latin-key typing (Cell Text and the keyboard)
  Hebrew (SBL-style): sh = shin, ts / tz = tsadi, ch = chet, kh = kaf, th = tav, ph = pe, ' = alef,
  ` = ayin; capital H T S E A K C give chet, tet, tsadi, ayin, alef, qof, kaf exactly. Inside a word
  a e are left out, o u become vav, i becomes yod; a vowel that starts a word becomes alef (yod for
  i). Final forms (kaf mem nun pe tsadi) are chosen automatically at the end of a word.
  Greek: a b g d e z h(eta) th i k l m n x o p r s t u ph ch ps w(omega); capitals give capital
  letters; a final s becomes sigma-final.
  Arabic (Buckwalter-style, case matters): A alif, b t v(th) j H x(kh) d *(dh) r z s $(sh) S D T Z
  E(ain) g(ghain) f q k l m n h w y ' (hamza) | > < & } Y p(ta marbuta); a i u are fatha, kasra,
  damma; F N K tanwin; ~ shadda; o sukun; aa = alif; sh kh th dh gh also work in lower case.
  The Arabic result is not shaped into joined words unless you choose the "one word per box" layout.

If nothing appears after Apply: press 5 (fit page) - the shape is in the middle of the
PAGE (or centred on the selected object). Every run is also logged in
%TEMP%\manuscript_extensions.log (Win+R, type %TEMP%), with any error text; Inkscape's own
log is Edit > Preferences > System > "Open extension errors log".

Recommended workflow
--------------------

1. Plan: fill in the Unit / Weekly Planner for the unit, then a Lesson Plan for
   each session (pick the focus letters).
2. Teach a letter: the stroke-order sheet for the script, then a Letter of the Day
   page, or make_worksheet.py --stroke-guides for a set of letters.
3. Arabic: after the isolated forms, move to the joined-forms pages (09), then
   the harakat pages (11). Hebrew: the letters, then the nikud pages (10).
4. Words: put the unit's words in a CSV and run make_vocab.py.
   Numbers: the 13_numerals reference pages, then the 14_numerals practice pages for the
   system you teach, or make_numbers.py for your own numbers (add --key for the answers).
5. Print (see below), track progress on a Progress Tracker, assess with the
   Assessment sheet, and finish with the Certificate.


Printing
--------

Always print at 100% / "Actual size", not "Fit to page", so the squares stay
11/36 in. For a page that must look identical everywhere, export with
"Convert text to paths" (the PDFs in pdf/ already are).

Booklets (saddle stitch):
  1. Combine the pages you want into one PDF, in reading order.
  2. python3 make_booklet.py yourpages.pdf -o booklet.pdf
     The page count is rounded up to a multiple of 4 with blank pages at the end,
     and the pages are placed two per landscape sheet in signature order
     (8 pages: sheet 1 = 8|1 front, 2|7 back; sheet 2 = 6|3 front, 4|5 back).
     The sheet-by-sheet plan is written to booklet_plan.txt.
  3. Print double-sided with "Flip on short edge" (Windows print dialog:
     Print on both sides › Flip on short edge), at actual size.
     No duplex? Print the odd sheets (fronts), put the stack back in the tray
     turned around the short edge, then print the even sheets (backs);
     try with 2 sheets first.
  4. Keep the sheets in order, fold the stack in half, staple twice on the fold
     (a long-reach stapler, or open a normal stapler over a folded towel).
  On Letter paper, landscape practice pages are turned and printed at about 65%
  (the booklet opens top to bottom, like a calendar), so squares are about
  0.2 in. For full-size squares use --sheet tabloid (11 x 17 in paper), or keep
  using single sheets. Hebrew/Arabic booklets: add --rtl.


Tips
----

Clones (Alt+D)
  Pieces dropped from the Symbols panel are clones of the library symbol.
  To repeat a piece, select it and press Alt+D (Edit > Clone > Create Clone)
  instead of Ctrl+D. Clones stay linked: edit the original and every copy
  updates. Shift+D selects the original; Shift+Alt+D (Unlink Clone) turns one
  copy into normal editable shapes when it should differ.
  Text inside a symbol (numeral cells, stroke markers, the lesson header,
  angle and dimension labels) cannot be edited on a dropped piece: drop it,
  press Shift+Alt+D to unlink, then edit the text with the Text tool.
  For a whole row of clones: Edit > Clone > Create Tiled Clones.

Rotate and flip instead of keeping copies
  The libraries keep one straight arrow, one curved arrow and one dimension
  line. Rotate by an exact angle with Object > Transform (Shift+Ctrl+M) >
  Rotate, 90 degrees with Ctrl+[ and Ctrl+], and flip with H and V.

Making your own symbols (Inkscape 1.4)
  Group the drawing (Ctrl+G), set an ID and Title in Object Properties
  (Ctrl+Shift+O), click the + button at the bottom of the Symbols dialog,
  set the document title (File > Document Properties > Metadata in 1.2;
  File > Document Resources > Metadata in 1.3 and 1.4), and save it into
  %APPDATA%\inkscape\symbols\. Restart Inkscape. (Older versions use
  Object > Objects to Symbol, Shift+Alt+M; Inkscape 1.4 has no such menu
  entry.) inkscape_tutorial.pdf has the full step-by-step guide, including
  how to scan calligraphy letters, trace them and keep them as symbols.

Align & Distribute (Ctrl+Shift+A)
  Select pieces, choose "Relative to: Page" or "First/Last selected", then
  align edges or centres. "Distribute" with equal gaps spaces word cells or
  stroke markers evenly. "Treat selection as group" moves a block as one.

Grid and snapping
  Every template has a document grid matching the unit: 29.333 px across
  and 14.667 px (half a square) down, so pieces snap to squares and padding
  bands. Show it with # (View › Page Grid); toggle snapping with % or the
  magnet in the snap bar. Snap to bounding-box corners for clean alignment.
  When you scale a piece, hold Ctrl to keep its proportions, and keep stroke
  scaling off (the four toggles at the right of the Select tool bar) so lines
  stay the same weight.

Layers (Ctrl+Shift+L)
  Templates use layers such as "Frame & header", "Writing cells", "Markers",
  "Tracing guides", "Stroke guides". Lock the frame layer while you work; hide
  guide layers to print a blank version (e.g. hide "Letters & tracing guides"
  on a forms page for a test).

Guide letters
  Type a letter into a tracing cell and set fill #E9EDF2, stroke #9AA8B8
  (0.45 pt). Arabic contextual forms: type a zero-width joiner (U+200D) after
  the letter for the initial form, on both sides for medial, before it for
  final (Inkscape: Text tool, Ctrl+U, 200d, Enter).

Save as Template
  When a page you built is worth reusing, use File › Save as Template…,
  give it a name and keywords (e.g. "manuscript lesson hebrew"). It will
  appear in File › New from Template next time.
