#!/usr/bin/env python3
"""Extensions > Manuscript > Cells and Teaching > Letter Keyboard...

Opens a small on-screen keyboard window (GTK 3, the toolkit Inkscape itself
uses): tabs for Hebrew (letters, final forms, nikud points), Greek (lower,
upper, accents), Arabic (letters, harakat, digits), Cyrillic, Latin
diacritics and numeral signs.  Click keys to build your text, set the cell
options, then press "Insert into drawing": the text is placed in practice
cells exactly as the Cell Text extension does it.

Inkscape's own live preview is not available to windows like this one, so the
window draws its own: a preview pane (cairo + Pango) shows the cell grid and
letters exactly as "Insert" will place them.  Preview and Insert call the same
layout function (manuscript_cell_text.compute_layout), so positions agree; the
preview uses your installed fonts through Pango, the same text engine Inkscape
uses.  If PangoCairo / pycairo are missing the preview is replaced by a note.

If GTK cannot be loaded, an error message explains what to use instead (Cell Text).
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

import inkex

import manuscript_common as mc
import manuscript_keys as keys
import manuscript_pieces as pc
from manuscript_cell_text import CellText, LayoutError, TRACE_GREY, compute_layout, grid_markup

TAB_DEFAULTS = {       # tab name -> (right-to-left, transliteration script)
    "Hebrew": (True, "hebrew"), "Arabic": (True, "arabic"), "Greek": (False, "greek"),
    "Cyrillic": (False, "none"), "Latin": (False, "none"), "Numerals": (False, "none"),
}
LAYOUT_CHOICES = [("letters", "One letter per cell"), ("words", "One word per box"),
                  ("forms", "Arabic forms (4 cells per letter)")]
STYLE_CHOICES = [("writing", "Writing cells"), ("tracing", "Tracing cells (dashed)"), ("plain", "Plain lines"),
                 ("none", "No grid")]


def load_gtk():
    """Import GTK 3 or raise ImportError with a readable reason."""
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gtk, Gdk, GLib, Pango    # noqa: F401
    return Gtk, Gdk, GLib, Pango


def load_preview_support():
    """Return (cairo, PangoCairo) if drawing with Pango works here, else raise."""
    import gi
    gi.require_version("PangoCairo", "1.0")
    from gi.repository import PangoCairo
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8)         # probe: does Pango draw at all?
    cr = cairo.Context(surf)
    lay = PangoCairo.create_layout(cr)
    lay.set_text("x", -1)
    PangoCairo.show_layout(cr, lay)
    return cairo, PangoCairo


def layout_args(res):
    """Keyword arguments for compute_layout() from the window's options (see KeyboardWindow.collect)."""
    return dict(layout=res["layout"], script="none", cols=res["cols"], cell_width=res["cell_width"],
                rtl=res["rtl"], tall=res["tall"], style=res["style"], padded=res["padded"],
                labels=res["labels"], font_size=res["font_size"], font=res["font"])


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def pango_family(css):
    """'Noto Serif Hebrew', David, serif  ->  Noto Serif Hebrew,David,serif (a Pango family list)."""
    return ",".join(f.strip().strip("'\"") for f in css.split(",") if f.strip())


_NUM = re.compile(r"[MLHVZmlhvz]|-?\d*\.?\d+(?:[eE]-?\d+)?")


def _style(el):
    d = {}
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip()] = v.strip()
    return d


def draw_markup(cr, el, min_w):
    """Draw the <g>/<rect>/<path> markup that Cell Text inserts (pieces.py) with cairo.
    The cairo matrix must already map the markup's units to device pixels; ``min_w`` is
    the narrowest line (in markup units) that is still visible."""
    tag = el.tag.split("}")[-1]
    if tag in ("svg", "g"):
        cr.save()
        m = re.match(r"translate\(([-\d.eE]+)[ ,]+([-\d.eE]+)\)", el.get("transform") or "")
        if m:
            cr.translate(float(m.group(1)), float(m.group(2)))
        for ch in el:
            draw_markup(cr, ch, min_w)
        cr.restore()
        return
    st = _style(el)
    cr.new_path()
    if tag == "rect":
        cr.rectangle(float(el.get("x", 0)), float(el.get("y", 0)), float(el.get("width")), float(el.get("height")))
    elif tag == "path":
        toks = _NUM.findall(el.get("d") or "")
        i, x, y, cmd, sx, sy = 0, 0.0, 0.0, "M", 0.0, 0.0
        while i < len(toks):
            if toks[i].isalpha():
                cmd = toks[i]
                i += 1
                if cmd in "Zz":
                    cr.close_path()
                    x, y = sx, sy
                continue
            if cmd in "ML":
                x, y = float(toks[i]), float(toks[i + 1])
                i += 2
                (cr.move_to if cmd == "M" else cr.line_to)(x, y)
                if cmd == "M":
                    sx, sy, cmd = x, y, "L"
            elif cmd == "H":
                x = float(toks[i])
                i += 1
                cr.line_to(x, y)
            elif cmd == "V":
                y = float(toks[i])
                i += 1
                cr.line_to(x, y)
            else:
                i += 1
    else:
        return
    fill = st.get("fill", "none")
    if fill.startswith("#"):
        cr.set_source_rgba(*hex_rgb(fill), float(st.get("opacity", 1)))
        cr.fill_preserve()
    stroke = st.get("stroke", "none")
    if stroke.startswith("#"):
        cr.set_source_rgb(*hex_rgb(stroke))
        cr.set_line_width(max(float(st.get("stroke-width", 1)), min_w))
        dash = st.get("stroke-dasharray")
        cr.set_dash([float(v) for v in dash.replace(",", " ").split()] if dash else [])
        cr.stroke()
    cr.new_path()


class Preview(object):
    """Live preview pane: draws the Layout that Insert will use."""
    MARGIN = 0.35                                   # squares of paper around the grid
    PAPER = (1.0, 1.0, 1.0)
    TEXT_RGB = hex_rgb("#243140")
    PLAIN = ("#6E7F94", "#B9C3D0")                  # grid colour, guide colour (the extension's defaults)

    def __init__(self, kb, modules):
        Gtk = kb.Gtk
        self.kb = kb
        self.cairo, self.PangoCairo = modules
        self.Pango = kb.Pango
        self.L = None
        self.q = 40.0
        self.last_draw = []                         # (text, x, baseline) in squares of the last paint (for tests)
        self.failed = False
        self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        self.sw = Gtk.ScrolledWindow()
        self.sw.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.sw.set_shadow_type(Gtk.ShadowType.IN)
        self.sw.set_min_content_height(130)
        self.area = Gtk.DrawingArea()
        self.area.connect("draw", self.on_draw)
        self.sw.add(self.area)
        self.sw.connect("size-allocate", self.on_size)
        self.caption = Gtk.Label(label="")
        self.caption.set_xalign(0)
        self.caption.get_style_context().add_class("caption")
        self.box.pack_start(self.sw, True, True, 0)
        self.box.pack_start(self.caption, False, False, 0)
        self._w = self._h = -1

    # ---- geometry --------------------------------------------------------
    def refresh(self, *_a):
        kb = self.kb
        if self.failed or not getattr(kb, "ready", False):
            return
        res = kb.collect()
        try:
            self.L = compute_layout(res["text"], **layout_args(res))
        except LayoutError:
            self.L = None
        self.res = res
        if self.L is None:
            self.caption.set_text("Type or click letters to see the preview.")
            self.area.set_size_request(-1, 60)
        else:
            L = self.L
            avail = max(100, self.sw.get_allocated_width() - 20)
            avail_h = max(60, self.sw.get_allocated_height() - 6)
            q_w = avail / (L.width + 2 * self.MARGIN)
            q_h = avail_h / (L.height + 2 * self.MARGIN)
            # fit the pane if the squares stay readable (>= 28 px), otherwise keep them readable and scroll
            self.q = max(16.0, min(q_w, 96.0, max(q_h, 28.0)))
            self.area.set_size_request(int((L.width + 2 * self.MARGIN) * self.q),
                                       int((L.height + 2 * self.MARGIN) * self.q))
            self.caption.set_text("%s \u00b7 %d across \u00b7 %.4g \u00d7 %.4g squares" % (
                L.summary(), L.ncols, L.width, L.height))
        self.area.queue_draw()

    def on_size(self, _w, alloc):
        if abs(alloc.width - self._w) > 1 or abs(alloc.height - self._h) > 1:
            self._w, self._h = alloc.width, alloc.height
            self.refresh()

    # ---- painting --------------------------------------------------------
    def on_draw(self, widget, cr):
        try:
            self.paint(widget, cr)
        except Exception as exc:                    # never let a drawing problem break the keyboard
            mc.log("Letter Keyboard: preview failed: %r" % (exc,))
            self.failed = True
            self.kb.GLib.idle_add(self.kb.preview_failed, "%s" % exc)
        return False

    def text_layout(self, cr, text, family, size_px, rtl=False):
        Pango = self.Pango
        lay = self.PangoCairo.create_layout(cr)
        if rtl:
            lay.get_context().set_base_dir(Pango.Direction.RTL)
            lay.context_changed()
        fd = Pango.FontDescription()
        fd.set_family(family)
        fd.set_absolute_size(max(1.0, size_px) * Pango.SCALE)
        lay.set_font_description(fd)
        lay.set_text(text, -1)
        return lay

    def paint(self, widget, cr):
        cr.set_source_rgb(0.97, 0.97, 0.98)
        cr.paint()
        L = self.L
        self.last_draw = []
        if L is None:
            return
        q = self.q
        aw, ah = widget.get_allocated_width(), widget.get_allocated_height()
        pw, ph = (L.width + 2 * self.MARGIN) * q, (L.height + 2 * self.MARGIN) * q
        ox, oy = max(0.0, (aw - pw) / 2.0), max(0.0, (ah - ph) / 2.0)
        cr.set_source_rgb(*self.PAPER)                   # the "page"
        cr.rectangle(ox, oy, pw, ph)
        cr.fill()
        gx, gy = ox + self.MARGIN * q, oy + self.MARGIN * q   # grid origin in device pixels
        res = self.res
        cr.save()
        cr.translate(gx, gy)
        if L.style == "plain":
            self.paint_plain(cr, L, res)
        elif L.style in ("writing", "tracing"):
            cr.scale(q / pc.U, q / pc.U)                 # markup is in px at the template unit U
            root = ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg">%s</svg>' % "".join(grid_markup(L)))
            draw_markup(cr, root, 0.8 * pc.U / q)
        cr.restore()
        # letters: Pango at device size, positions from the shared layout
        rgb = hex_rgb(TRACE_GREY) if res["trace_letters"] else self.TEXT_RGB
        fam = pango_family(L.fam)
        Pango = self.Pango
        for it in L.items:
            if it.text.strip():
                lay = self.text_layout(cr, it.text, fam, L.size * q, rtl=(L.rtl and L.words))
                _ink, logical = lay.get_extents()
                lx, lw = logical.x / Pango.SCALE, logical.width / Pango.SCALE
                x = gx + it.cx * q - (lx + lw / 2.0)
                y = gy + it.base * q - lay.get_baseline() / Pango.SCALE
                cr.set_source_rgb(*rgb)
                cr.move_to(x, y)
                self.PangoCairo.show_layout(cr, lay)
                self.last_draw.append((it.text, (x + lx + lw / 2.0 - gx) / q, (y + lay.get_baseline() / Pango.SCALE - gy) / q))
            if it.label:
                lay = self.text_layout(cr, it.label, "Noto Sans,sans-serif", 0.26 * q)
                _ink, logical = lay.get_extents()
                lw = logical.width / Pango.SCALE
                cr.set_source_rgb(*hex_rgb("#5B6C82"))
                cr.move_to(gx + it.cx * q - lw / 2.0, gy + it.label_y * q - lay.get_baseline() / Pango.SCALE)
                self.PangoCairo.show_layout(cr, lay)

    def paint_plain(self, cr, L, res):
        """The 'plain lines' grid, mirroring manuscript_common.build_grid (units: squares -> pixels)."""
        q = self.q
        cell_px = max(0.01, res["cell"]) * pc.U           # one square in px (unit 'cells')
        lw, bw = max(0.8, q * 0.75 / cell_px), max(1.2, q * 1.5 / cell_px)
        grid, guide = hex_rgb(self.PLAIN[0]), hex_rgb(self.PLAIN[1])
        n, cols, rh = L.n, L.ncols, L.body_h

        def hline(y, x0, x1):
            cr.move_to(x0 * q, y * q)
            cr.line_to(x1 * q, y * q)

        for by, brows in L.plain_blocks:
            w, h = cols * n, brows * rh
            cr.set_dash([])
            cr.set_source_rgb(*grid)
            cr.set_line_width(lw)
            for c in range(1, cols):
                cr.move_to(c * n * q, by * q)
                cr.line_to(c * n * q, (by + h) * q)
            for r in range(1, brows):
                hline(by + r * rh, 0, w)
            cr.stroke()
            if L.tall:
                for frac, width in ((1.0 / 3.0, lw), (2.0 / 3.0, lw * 1.6)):
                    cr.set_source_rgb(*guide)
                    cr.set_line_width(width)
                    for r in range(brows):
                        hline(by + r * rh + rh * frac, 0, w)
                    cr.stroke()
            cr.set_source_rgb(*grid)
            cr.set_line_width(bw)
            cr.rectangle(0, by * q, w * q, h * q)
            cr.stroke()


class KeyboardWindow(object):
    """The GTK window.  ``result`` is None (cancelled) or a dict of Cell Text options."""

    def __init__(self, gtk_modules, defaults):
        Gtk, Gdk, GLib, Pango = gtk_modules
        self.Gtk, self.Gdk, self.GLib, self.Pango = Gtk, Gdk, GLib, Pango
        self.result = None
        self.defaults = defaults
        self.rtl_user_set = False
        self.win = win = Gtk.Window(title="Letter Keyboard - Manuscript")
        try:
            disp = Gdk.Display.get_default()
            mon = disp.get_primary_monitor() or disp.get_monitor(0)
            screen_h = mon.get_geometry().height
        except Exception:
            screen_h = 1000
        win.set_default_size(900, max(600, min(980, screen_h - 90)))
        self.ready = False
        self.preview = None
        win.set_keep_above(True)
        win.connect("delete-event", self.on_cancel)
        css = Gtk.CssProvider()
        css.load_from_data(b"""
            .keycap { padding: 2px 4px; min-width: 38px; min-height: 40px; }
            .textbox { font-size: 26px; }
            .section { font-weight: bold; margin-top: 8px; }
            .caption { color: #5B6C82; font-size: 12px; }
        """)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        outer.set_border_width(8)
        win.add(outer)

        # --- text box ---------------------------------------------------
        self.buffer = Gtk.TextBuffer()
        self.view = Gtk.TextView(buffer=self.buffer)
        self.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.view.get_style_context().add_class("textbox")
        self.view.set_accepts_tab(False)
        sw = Gtk.ScrolledWindow()
        sw.set_min_content_height(90)
        sw.set_shadow_type(Gtk.ShadowType.IN)
        sw.add(self.view)
        outer.pack_start(sw, False, True, 0)

        # --- edit buttons -----------------------------------------------
        edit = Gtk.Box(spacing=6)
        for label, handler in (("Space", lambda b: self.put(" ")), ("New row \u23ce", lambda b: self.put("\n")),
                               ("\u232b Backspace", self.backspace), ("Clear", self.clear)):
            b = Gtk.Button(label=label)
            b.connect("clicked", handler)
            edit.pack_start(b, False, False, 0)
        outer.pack_start(edit, False, False, 0)

        # --- tabs -------------------------------------------------------
        self.nb = Gtk.Notebook()
        self.nb.set_tab_pos(Gtk.PositionType.TOP)
        for tab_name, sections in keys.LAYOUTS:
            self.nb.append_page(self.make_tab(sections), Gtk.Label(label=tab_name))
        self.nb.connect("switch-page", self.on_tab)
        self.nb.set_size_request(-1, 200)
        self.note = Gtk.Label(label="")
        self.note.set_xalign(0)
        self.note.set_line_wrap(True)
        self.note.get_style_context().add_class("caption")
        try:
            modules = load_preview_support()
            self.preview = Preview(self, modules)
        except Exception as exc:                        # no PangoCairo / pycairo: keyboard still works
            mc.log("Letter Keyboard: preview unavailable: %r" % (exc,))
            self.note.set_text("Live preview is unavailable here (PangoCairo / pycairo could not be loaded: %s). "
                               "Insert still works and gives the same result as Cell Text." % exc)
            self.note.show()
        if self.preview is not None:
            self.paned = Gtk.Paned(orientation=Gtk.Orientation.VERTICAL)
            self.paned.pack1(self.preview.box, True, False)
            self.paned.pack2(self.nb, True, False)
            outer.pack_start(self.paned, True, True, 0)
        else:
            outer.pack_start(self.note, False, False, 0)
            outer.pack_start(self.nb, True, True, 0)

        # --- type with Latin keys ---------------------------------------
        tl = Gtk.Box(spacing=6)
        tl.pack_start(Gtk.Label(label="Type with Latin keys:"), False, False, 0)
        self.latin = Gtk.Entry()
        self.latin.set_placeholder_text("e.g. shalom")
        self.latin.connect("activate", self.add_latin)
        tl.pack_start(self.latin, True, True, 0)
        self.latin_script = Gtk.ComboBoxText()
        for name in ("hebrew", "greek", "arabic"):
            self.latin_script.append(name, keys.SCRIPTS[name])
        self.latin_script.set_active(0)
        tl.pack_start(self.latin_script, False, False, 0)
        b = Gtk.Button(label="Add as letters")
        b.connect("clicked", self.add_latin)
        tl.pack_start(b, False, False, 0)
        outer.pack_start(tl, False, False, 0)

        # --- options ----------------------------------------------------
        grid = Gtk.Grid(column_spacing=10, row_spacing=4)
        self.layout_c = self.combo(LAYOUT_CHOICES, defaults.get("layout", "letters"))
        self.style_c = self.combo(STYLE_CHOICES, defaults.get("style", "writing"))
        self.cols = self.spin(defaults.get("cols", 8), 1, 40)
        self.width = self.spin(defaults.get("cell_width", 1), 1, 12)
        self.size = self.spin(defaults.get("cell", 1.0), 0.2, 20, digits=2, step=0.25)
        self.fontsize = self.spin(defaults.get("font_size", 0.85), 0.2, 3.0, digits=2, step=0.05)
        self.font = Gtk.ComboBoxText.new_with_entry()
        for f in ("auto", "Noto Serif Hebrew", "Noto Naskh Arabic", "Noto Serif", "Noto Sans", "David", "Times New Roman",
                  "Arial", "Segoe UI", "Sylfaen"):
            self.font.append_text(f)
        self.font.get_child().set_text(defaults.get("font", "auto"))
        self.rtl = Gtk.CheckButton(label="Right to left")
        self.rtl.connect("toggled", self.on_rtl_toggled)
        self.tall = Gtk.CheckButton(label="Tall cells (3 squares)")
        self.padded = Gtk.CheckButton(label="Padding guides")
        self.padded.set_active(bool(defaults.get("padded", True)))
        self.trace = Gtk.CheckButton(label="Faint tracing letters")
        self.labels = Gtk.CheckButton(label="Romanisation labels")
        rows = [("Layout", self.layout_c, "Style", self.style_c),
                ("Cells per row", self.cols, "Squares per cell", self.width),
                ("Cell size (squares)", self.size, "Letter size", self.fontsize),
                ("Font", self.font, None, None)]
        for r, (a, wa, b2, wb) in enumerate(rows):
            grid.attach(self.lbl(a), 0, r, 1, 1)
            grid.attach(wa, 1, r, 1, 1)
            if b2:
                grid.attach(self.lbl(b2), 2, r, 1, 1)
                grid.attach(wb, 3, r, 1, 1)
        grid.attach(self.rtl, 0, 4, 2, 1)
        grid.attach(self.tall, 2, 4, 2, 1)
        grid.attach(self.padded, 0, 5, 2, 1)
        grid.attach(self.trace, 2, 5, 2, 1)
        grid.attach(self.labels, 0, 6, 2, 1)
        outer.pack_start(grid, False, False, 0)

        # --- action buttons ---------------------------------------------
        act = Gtk.Box(spacing=8)
        act.set_halign(Gtk.Align.END)
        cancel = Gtk.Button(label="Cancel")
        cancel.connect("clicked", self.on_cancel)
        self.insert_btn = Gtk.Button(label="Insert into drawing")
        self.insert_btn.get_style_context().add_class("suggested-action")
        self.insert_btn.connect("clicked", self.on_insert)
        act.pack_start(cancel, False, False, 0)
        act.pack_start(self.insert_btn, False, False, 0)
        outer.pack_start(act, False, False, 0)

        self.apply_tab_defaults(0)
        self.ready = True
        if self.preview is not None:
            self.buffer.connect("changed", self.preview.refresh)
            for w in (self.layout_c, self.style_c):
                w.connect("changed", self.preview.refresh)
            for w in (self.cols, self.width, self.size, self.fontsize):
                w.connect("value-changed", self.preview.refresh)
            self.font.get_child().connect("changed", self.preview.refresh)
            for w in (self.rtl, self.tall, self.padded, self.trace, self.labels):
                w.connect("toggled", self.preview.refresh)
        win.show_all()
        if self.preview is not None:
            self.paned.set_position(270)
            self.preview.refresh()
        else:
            self.note.show()

    # ---- small widget helpers ------------------------------------------
    def lbl(self, text):
        label = self.Gtk.Label(label=text)
        label.set_xalign(0)
        return label

    def combo(self, choices, active):
        c = self.Gtk.ComboBoxText()
        for value, label in choices:
            c.append(value, label)
        c.set_active_id(active)
        if c.get_active() < 0:
            c.set_active(0)
        return c

    def spin(self, value, lo, hi, digits=0, step=1):
        adj = self.Gtk.Adjustment(value=value, lower=lo, upper=hi, step_increment=step, page_increment=step * 4)
        s = self.Gtk.SpinButton(adjustment=adj, digits=digits)
        return s

    def make_tab(self, sections):
        Gtk, Pango = self.Gtk, self.Pango
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_border_width(6)
        scroll.add(box)
        for title, chars, font, rtl in sections:
            lab = Gtk.Label(label=title)
            lab.set_xalign(0)
            lab.get_style_context().add_class("section")
            box.pack_start(lab, False, False, 0)
            flow = Gtk.FlowBox()
            flow.set_selection_mode(Gtk.SelectionMode.NONE)
            flow.set_homogeneous(True)
            flow.set_max_children_per_line(14)
            flow.set_min_children_per_line(6)
            flow.set_row_spacing(2)
            flow.set_column_spacing(2)
            if rtl:
                flow.set_direction(Gtk.TextDirection.RTL)
            for ch in chars:
                btn = Gtk.Button()
                cap = Gtk.Label()
                cap.set_markup('<span font_family="%s" size="xx-large">%s</span>' % (
                    font, self.GLib.markup_escape_text(keys.key_caption(ch))))
                btn.add(cap)
                btn.get_style_context().add_class("keycap")
                btn.set_tooltip_text("U+%04X %s" % (ord(ch[0]), self.name_of(ch)))
                btn.connect("clicked", lambda b, c=ch: self.put(c))
                flow.add(btn)
            box.pack_start(flow, False, False, 0)
        return scroll

    @staticmethod
    def name_of(ch):
        import unicodedata
        return unicodedata.name(ch[0], "")

    # ---- text editing -----------------------------------------------------
    def put(self, s):
        self.buffer.insert_at_cursor(s)
        self.view.grab_focus()

    def backspace(self, _b=None):
        self.buffer.backspace(self.buffer.get_iter_at_mark(self.buffer.get_insert()), False, True)
        self.view.grab_focus()

    def clear(self, _b=None):
        self.buffer.set_text("")
        self.view.grab_focus()

    def get_text(self):
        return self.buffer.get_text(self.buffer.get_start_iter(), self.buffer.get_end_iter(), False)

    def add_latin(self, _w=None):
        raw = self.latin.get_text()
        if raw:
            self.put(keys.transliterate(raw, self.latin_script.get_active_id()))
            self.latin.set_text("")

    # ---- tabs and options -----------------------------------------------
    def apply_tab_defaults(self, page):
        name = keys.LAYOUTS[page][0]
        rtl, script = TAB_DEFAULTS.get(name, (False, "none"))
        if not self.rtl_user_set:
            self._setting_rtl = True
            self.rtl.set_active(rtl)
            self._setting_rtl = False
        self.view.set_direction(self.Gtk.TextDirection.RTL if self.rtl.get_active() else self.Gtk.TextDirection.LTR)
        if script != "none":
            self.latin_script.set_active_id(script)

    def on_tab(self, _nb, _page, num):
        self.apply_tab_defaults(num)

    def on_rtl_toggled(self, _w):
        if not getattr(self, "_setting_rtl", False):
            self.rtl_user_set = True
        self.view.set_direction(self.Gtk.TextDirection.RTL if self.rtl.get_active() else self.Gtk.TextDirection.LTR)

    # ---- finish -----------------------------------------------------------
    def collect(self):
        return {
            "text": self.get_text(),
            "layout": self.layout_c.get_active_id(),
            "style": self.style_c.get_active_id(),
            "cols": int(self.cols.get_value()),
            "cell_width": int(self.width.get_value()),
            "cell": float(self.size.get_value()),
            "font_size": float(self.fontsize.get_value()),
            "font": self.font.get_child().get_text().strip() or "auto",
            "rtl": self.rtl.get_active(),
            "tall": self.tall.get_active(),
            "padded": self.padded.get_active(),
            "trace_letters": self.trace.get_active(),
            "labels": self.labels.get_active(),
        }

    def on_insert(self, _b=None):
        if not self.get_text().strip():
            dlg = self.Gtk.MessageDialog(transient_for=self.win, message_type=self.Gtk.MessageType.INFO,
                                         buttons=self.Gtk.ButtonsType.OK, text="Type or click some letters first.")
            dlg.run()
            dlg.destroy()
            return
        self.result = self.collect()
        self.Gtk.main_quit()

    def preview_failed(self, why):
        """Called (once) if drawing the preview raised: swap the pane for a note."""
        if self.preview is not None:
            self.preview.sw.hide()
            self.preview.caption.set_text("Live preview stopped (%s). Insert still works." % why)
            try:
                self.paned.set_position(40)
            except Exception:
                pass
        return False

    def on_cancel(self, *_a):
        self.result = None
        self.Gtk.main_quit()
        return True

    def run(self):
        self.Gtk.main()
        self.win.destroy()
        while self.Gtk.events_pending():
            self.Gtk.main_iteration()
        return self.result


class Keyboard(CellText):
    def add_arguments(self, pars):
        super().add_arguments(pars)
        pars.add_argument("--headless_text", default="")        # test hook: skip the window

    def draw(self):
        o = self.options
        if o.headless_text:
            self.build_from(o.headless_text)
            return
        try:
            gtk = load_gtk()
        except Exception as exc:                                # no PyGObject / GTK typelibs / no display
            mc.log("Letter Keyboard: GTK unavailable: %r" % (exc,))
            raise inkex.AbortExtension(
                "The Letter Keyboard window could not start because GTK 3 is not available to this Python "
                "(%s).\n\nUse Extensions > Manuscript > Cells and Teaching > Cell Text instead: it has the "
                "'Type with Latin keys' option (e.g. shalom for Hebrew) and takes pasted text.\n"
                "Details are in %s" % (exc, mc.log_path()))
        defaults = {"layout": o.layout, "style": "writing", "cols": 8, "cell_width": o.cell_width, "cell": o.cell,
                    "font_size": o.font_size, "font": o.font, "padded": True}
        try:
            win = KeyboardWindow(gtk, defaults)
        except Exception as exc:                                # e.g. no display
            mc.log("Letter Keyboard: window failed: %r" % (exc,))
            raise inkex.AbortExtension("The Letter Keyboard window could not be opened (%s)." % exc)
        res = win.run()
        if not res:
            mc.log("Letter Keyboard: cancelled")
            return                                              # leave the drawing untouched
        text = res.pop("text")
        for k, v in res.items():
            setattr(o, k, v)
        o.script = "none"
        o.draw_cells = True
        self.build_from(text)


if __name__ == "__main__":
    Keyboard().run()
