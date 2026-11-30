#!/usr/bin/env python3
"""Shared helpers for the "Manuscript" Inkscape extensions.

Every extension in this folder (Angle Line, Divide Shape, Cell Grid, Cell
Text) imports this one small module.  Keep the files together in the same
folder (Inkscape's user "extensions" folder) and they work as a set.

Conventions used everywhere
---------------------------
* One "cell" is 11/36 inch -- the square used by the manuscript templates.
* Lengths typed into a dialog are converted to the document's *user units*
  with ``svg.unittouu`` so results are the right physical size no matter how
  the document's viewBox is scaled (px, mm or inches).
* Angles typed into a dialog are *counter-clockwise from horizontal* as you
  see them on screen (the maths convention).  SVG's y axis points DOWN, so
  every function that turns an angle into a direction flips the sign of y.
* New objects go into the current layer, at the middle of the selection if
  there is one, otherwise at the middle of the PAGE.
"""
import math
import os
import tempfile
import time
import traceback

import inkex
from inkex import Color, Style, Transform
from inkex.transforms import Vector2d

CELL_IN = 11.0 / 36.0          # one manuscript cell, in inches
UNIT_CHOICES = ("in", "mm", "px", "cells")


# ---------------------------------------------------------------- units ----
def to_user(svg, value, unit):
    """Convert ``value`` given in ``unit`` (in / mm / px / cells) to the
    document's user units."""
    value = float(value)
    if unit == "cells":
        value, unit = value * CELL_IN, "in"
    return svg.unittouu("%.9f%s" % (value, unit))


# ------------------------------------------------------------- geometry ----
def direction(angle_deg):
    """Unit vector for an on-screen counter-clockwise angle (y axis down)."""
    a = math.radians(angle_deg)
    return Vector2d(math.cos(a), -math.sin(a))


def polygon_vertices(n, radius, centre=(0.0, 0.0)):
    """Vertices of a regular n-gon with a FLAT BOTTOM side (triangles point
    up, squares sit axis-aligned, hexagons have flat top and bottom).
    Returned in on-screen counter-clockwise order, y down."""
    pts = []
    for i in range(n):
        ang = -90.0 + 180.0 / n + 360.0 * i / n          # maths angle
        d = direction(ang)
        pts.append(Vector2d(centre[0] + radius * d.x, centre[1] + radius * d.y))
    return pts


# ---------------------------------------------------------------- style ----
def parse_colour(text):
    """argparse ``type=`` for colour parameters.  Inkscape 1.x passes a
    colour as an unsigned RGBA integer ("607207679" = #243140, opaque); be
    tolerant of a signed value or a CSS colour string too."""
    text = str(text).strip()
    try:
        return Color(int(text) & 0xFFFFFFFF)
    except ValueError:
        return Color(text)


def colour_parts(c):
    """Split an inkex Color (with alpha) into ('#rrggbb', opacity)."""
    c = Color(c)
    return str(Color(c.to_rgb())), float(getattr(c, "alpha", 1.0))


def stroke_style(colour, width, fill="none", dash=None):
    """Style for an outline-only object."""
    hexcol, opacity = colour_parts(colour)
    st = {"fill": fill, "stroke": hexcol, "stroke-width": "%.4f" % width,
          "stroke-linecap": "round", "stroke-linejoin": "round",
          "stroke-opacity": "%.3f" % opacity}
    if dash:
        st["stroke-dasharray"] = dash
    return Style(st)


def fill_style(colour):
    """Style for a solid filled object with no outline."""
    hexcol, opacity = colour_parts(colour)
    return Style({"fill": hexcol, "fill-opacity": "%.3f" % opacity,
                  "stroke": "none"})


# ------------------------------------------------------ where to draw -----
def page_centre(svg):
    """Centre of the PAGE in user units (the units path data is written in).

    Uses the viewBox when there is one, otherwise width/height converted to
    user units.  Works for px, mm and inch documents alike."""
    try:
        vb = svg.get_viewbox()
        if vb and len(vb) == 4 and vb[2] > 0 and vb[3] > 0:
            return Vector2d(vb[0] + vb[2] / 2.0, vb[1] + vb[3] / 2.0)
    except Exception:
        pass
    try:
        w = svg.unittouu(svg.get("width") or "816px")
        h = svg.unittouu(svg.get("height") or "1056px")
        if w > 0 and h > 0:
            return Vector2d(w / 2.0, h / 2.0)
    except Exception:
        pass
    return Vector2d(408.0, 528.0)


def selection_centre(svg):
    """Centre of the selection's bounding box in DOCUMENT coordinates, or
    None if nothing usable is selected.  The parent's transform is applied so
    objects inside moved/scaled layers or groups are located correctly."""
    box = None
    for el in svg.selection.values():
        try:
            b = el.bounding_box(el.getparent().composed_transform())
        except Exception:
            b = None
        if b is not None:
            box = b if box is None else box + b
    if box is None:
        return None
    return Vector2d(box.center_x, box.center_y)


def anchor_point(ext):
    """Where new geometry is anchored (document user units): the middle of
    the selection if something is selected, otherwise the middle of the PAGE.

    (An earlier version used the view centre from the document's
    inkscape:cx / inkscape:cy.  Those are in CSS pixels, not user units, so
    in an A4 (mm) or inch document the shape landed far off the page.  The
    page centre is always on the page and in the right units.)"""
    svg = ext.svg
    if svg.selection:
        c = selection_centre(svg)
        if c is not None:
            return c
    return page_centre(svg)


def _hidden_or_locked(el):
    """True if ``el`` or an ancestor is hidden (display:none) or locked."""
    while el is not None and hasattr(el, "get"):
        style = el.get("style") or ""
        if "display:none" in style.replace(" ", ""):
            return True
        if el.get("display") == "none":
            return True
        if el.get("sodipodi:insensitive") in ("true", "1"):
            return True
        el = el.getparent()
    return False


def target_layer(ext):
    """Group that receives the new objects: the current layer, unless there
    is none or it is hidden or locked (then the drawing root, so the result
    is always visible and selectable)."""
    layer = ext.svg.get_current_layer()
    if layer is None or _hidden_or_locked(layer):
        return ext.svg
    return layer


def place(ext, elem, label=None):
    """Add ``elem`` to the target layer.  ``elem`` is built in DOCUMENT
    coordinates; if the layer carries its own transform, the inverse is put
    on ``elem`` so it still lands exactly where intended."""
    layer = target_layer(ext)
    try:
        inv = -layer.composed_transform()
        if inv:                      # Transform.__bool__: False when identity
            elem.transform = inv @ elem.transform
    except Exception:
        pass
    if label:
        elem.set("inkscape:label", label)
    layer.append(elem)
    log("placed %r in %s" % (label, layer.get("id") or "root"))
    return elem


# -------------------------------------------------- errors and debug log ---
LOG_NAME = "manuscript_extensions.log"
BUILD = "tabs-2026-11-28"   # shown in the log so a mixed old/new install is easy to spot


def log_path():
    return os.path.join(tempfile.gettempdir(), LOG_NAME)


def log(msg):
    """Append a line to manuscript_extensions.log in the temp folder
    (Windows: %TEMP%\\manuscript_extensions.log).  Never raises."""
    try:
        with open(log_path(), "a", encoding="utf-8") as f:
            f.write("%s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass


class ManuscriptEffect(inkex.EffectExtension):
    """Base class for all Manuscript extensions.

    Subclasses implement ``draw()``.  Any error is written to the log file
    and shown with ``inkex.errormsg`` (Inkscape displays it in a dialog)
    before being re-raised, so a failure can never be silent."""

    def __init__(self):
        super().__init__()
        # The dialogs use tabs (<param type="notebook" name="tab">): Inkscape passes the chosen tab as --tab.
        self.arg_parser.add_argument("--tab", default="")

    def parse_arguments(self, args):
        """Like inkex's, but an argument this script does not know (for example from a
        newer .inx) is logged and ignored instead of ending the run with a usage error."""
        self.options, extra = self.arg_parser.parse_known_args(args)
        if extra:
            log("ignored unknown arguments: %s" % " ".join(extra))
        # Under a non-UTF-8 locale (LANG=C) Python can hand over non-ASCII text as lone
        # surrogates; turn those back into the real characters.
        for key, val in list(vars(self.options).items()):
            if isinstance(val, str) and any("\udc80" <= ch <= "\udcff" for ch in val):
                try:
                    setattr(self.options, key, val.encode("utf-8", "surrogateescape").decode("utf-8", "replace"))
                except Exception:
                    pass

    def effect(self):
        name = type(self).__name__
        try:
            svg = self.svg
            log("%s start (%s): args=%s selection=%d viewBox=%s width=%s height=%s" % (
                name, BUILD, {k: str(v) for k, v in vars(self.options).items()},
                len(svg.selection), svg.get("viewBox"), svg.get("width"),
                svg.get("height")))
            self.draw()
            log("%s done" % name)
        except inkex.AbortExtension:
            raise
        except Exception:
            tb = traceback.format_exc()
            log("%s FAILED\n%s" % (name, tb))
            inkex.errormsg("Manuscript extension '%s' failed:\n\n%s\n"
                           "(details are also in %s)" % (name, tb, log_path()))
            raise

    def draw(self):
        raise NotImplementedError


def path_d(points, close=False):
    """Build an SVG path string from points (list of (x, y))."""
    d = "M " + " L ".join("%.4f,%.4f" % (p[0], p[1]) for p in points)
    return d + (" Z" if close else "")


def build_grid(x0, y0, cols, rows, cw, rh, tall, lw, bw, colour, guide_colour):
    """Return a group holding a cols x rows cell grid whose top-left corner is
    (x0, y0).  ``cw`` = cell width, ``rh`` = row height, both in user units.
    With ``tall`` the thin 1/3 guides and the 2/3 baselines are added."""
    W, H = cols * cw, rows * rh
    grp = inkex.Group()

    # Interior grid lines (the outer border is drawn separately on top).
    parts = []
    for c in range(1, cols):
        x = x0 + c * cw
        parts.append("M %.4f,%.4f L %.4f,%.4f" % (x, y0, x, y0 + H))
    for r in range(1, rows):
        y = y0 + r * rh
        parts.append("M %.4f,%.4f L %.4f,%.4f" % (x0, y, x0 + W, y))
    if parts:
        cells = inkex.PathElement()
        cells.set("d", " ".join(parts))
        cells.style = stroke_style(colour, lw)
        cells.set("inkscape:label", "Cells")
        grp.append(cells)

    if tall:
        thin, base = [], []
        for r in range(rows):
            top = y0 + r * rh
            for frac, bucket in ((1.0 / 3.0, thin), (2.0 / 3.0, base)):
                y = top + rh * frac
                bucket.append("M %.4f,%.4f L %.4f,%.4f" % (x0, y, x0 + W, y))
        guides = inkex.PathElement()
        guides.set("d", " ".join(thin))
        guides.style = stroke_style(guide_colour, lw)
        guides.set("inkscape:label", "Guides")
        grp.append(guides)
        baselines = inkex.PathElement()
        baselines.set("d", " ".join(base))
        baselines.style = stroke_style(guide_colour, lw * 1.6)
        baselines.set("inkscape:label", "Baselines")
        grp.append(baselines)

    border = inkex.Rectangle()
    border.set("x", "%.4f" % x0)
    border.set("y", "%.4f" % y0)
    border.set("width", "%.4f" % W)
    border.set("height", "%.4f" % H)
    border.style = stroke_style(colour, bw)
    border.set("inkscape:label", "Border")
    grp.append(border)

    return grp


def markup_group(bits, x=0.0, y=0.0, scale=1.0):
    """Turn SVG markup strings (from manuscript_pieces) into one inkex Group,
    moved to (x, y) and scaled by ``scale``."""
    from lxml import etree
    from inkex.elements._parser import SVG_PARSER
    xml = '<g xmlns="http://www.w3.org/2000/svg">' + "".join(bits) + "</g>"
    grp = etree.fromstring(xml.encode("utf-8"), SVG_PARSER)
    if scale != 1.0:
        grp.transform = inkex.Transform("translate(%.5f,%.5f) scale(%.6f)" % (x, y, scale))
    else:
        grp.transform = inkex.Transform("translate(%.5f,%.5f)" % (x, y))
    return grp
