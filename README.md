# INKSCAPE-TEACHING-PLUGIN

Custom Inkscape tools for making pamphlets, worksheets and booklets centred on esoteric
alphabet decoding (Hebrew, Greek, Arabic, Cyrillic and more): 15 **Extensions > Manuscript**
dialogs that draw geometry, grids, letters and ornaments from numbers you type, a glyph symbol
library, 67 page templates and a 25-page Inkscape tutorial (`inkscape_tutorial.pdf`).

Tested with Inkscape 1.4 (Windows instructions below; 1.2 and later should work).

## Install and update (Windows, macOS, Linux)

One Python 3 script, `update.py`, does everything: it finds Inkscape's user folder, pulls the
newest version from GitHub, removes every old `manuscript_*` file (so old and new files are never
mixed), copies the new extensions, symbols and templates, and checks that they all arrived.

**One time:** install [Git](https://git-scm.com/downloads) and [Python 3](https://www.python.org/downloads/)
(on Windows tick "Add python.exe to PATH", or use the `py` launcher), and install Inkscape 1.2 or later.
Then clone the repository and run the script **with Inkscape closed**:

| System | First time | Later updates (from the cloned folder) |
|---|---|---|
| Windows (Command Prompt) | `git clone https://github.com/Noirdua/INKSCAPE-TEACHING-PLUGIN.git`<br>`cd INKSCAPE-TEACHING-PLUGIN`<br>`py update.py` | `py update.py` |
| macOS (Terminal) | `git clone https://github.com/Noirdua/INKSCAPE-TEACHING-PLUGIN.git`<br>`cd INKSCAPE-TEACHING-PLUGIN`<br>`python3 update.py` | `python3 update.py` |
| Linux (terminal) | same as macOS | `python3 update.py` |

Then start Inkscape. The extensions are under **Extensions > Manuscript**, symbols under
**Object > Symbols** (pick a "Manuscript" library; the dropdown starts on "Current document"),
and templates under **File > New from Template**. On Windows you can also double-click `update.py`.

### Options

| Flag | What it does |
|---|---|
| *(none)* | check that Inkscape is closed, `git pull --ff-only`, then install |
| `--install-only` (or `--no-pull`) | skip `git pull`; install the files in this folder as they are (no Git needed, so it also works from a downloaded zip, and after a pull you did yourself, for example in VS Code) |
| `--dry-run` | list what would be removed and copied; change nothing |
| `--yes`, `-y` | no questions and no pause at the end (for scripts and VS Code tasks) |
| `--config-dir PATH` | install into this Inkscape user folder instead of the detected one |

The user folder it installs into (it prints the one it chose):

- **Windows:** `%APPDATA%\inkscape`
- **macOS:** `~/Library/Application Support/org.inkscape.Inkscape/config/inkscape` (or `~/.config/inkscape` if only that exists)
- **Linux:** `$XDG_CONFIG_HOME/inkscape` or `~/.config/inkscape`; if that does not exist, the Flatpak
  (`~/.var/app/org.inkscape.Inkscape/config/inkscape`) or Snap (`~/snap/inkscape/current/.config/inkscape`) folder

Templates with the same name are overwritten; your own other files in those folders are never touched.
If you ever see `unrecognized arguments: --tab` when pressing Apply, some files are old: run `update.py` again.

## Using the extensions

Choose the extension, fill in the dialog, tick **Live preview** to watch, then **Apply** and
**Close**. Inkscape's extension dialogs cannot scroll or be resized, so the options are split
into **tabs** (for example Shape, Metatron, Rings, Spirals, Look). If a dialog is ever taller
than your screen, press `Tab` until **Apply** is highlighted and press `Space`.

If an extension draws nothing, send these two files:

- `%TEMP%\manuscript_extensions.log`
- `%APPDATA%\inkscape\extension-errors.log`

A current install writes a log line containing `start (tabs-2026-11-28)` for every run.

## What is in this repository

| Path | Contents |
|---|---|
| `extensions/` | 15 `.inx` dialogs and 19 `.py` scripts (the Manuscript extensions) |
| `symbols/` | `manuscript_glyphs.svg`, the glyph outline symbol library |
| `templates/` | 67 page templates (grids, lesson plans, worksheets, progress trackers, booklet pages) |
| `tools/` | Python scripts that generate the templates and tutorial, plus vocabulary CSVs |
| `inkscape_tutorial.pdf` | 25-page practical Inkscape guide and extension manual |
| `update.py` | cross-platform updater and installer (Python 3, standard library only) |
| `README_toolkit.txt` | the full original toolkit readme (every extension, option and template) |

## Manual install

If you prefer not to run a script: delete the old `manuscript_*` files, then copy `extensions/*` into
Inkscape's *User extensions* folder (Edit > Preferences > System), `symbols/*` into the *User symbols* folder and
`templates/*` into the *User templates* folder. Copy **every** extension file together.
