# INKSCAPE-TEACHING-PLUGIN

Custom Inkscape tools for making pamphlets, worksheets and booklets centred on esoteric
alphabet decoding (Hebrew, Greek, Arabic, Cyrillic and more): 15 **Extensions > Manuscript**
dialogs that draw geometry, grids, letters and ornaments from numbers you type, a glyph symbol
library, 67 page templates and a 25-page Inkscape tutorial (`inkscape_tutorial.pdf`).

Tested with Inkscape 1.4 (Windows instructions below; 1.2 and later should work).

## Quick setup on Windows (one time)

1. Install [Git for Windows](https://git-scm.com/download/win) (default options are fine).
2. Install [Inkscape](https://inkscape.org/release/) 1.2 or later. Close it.
3. Open **Command Prompt** (Win+R, type `cmd`, Enter) and run:

   ```
   git clone https://github.com/Noirdua/INKSCAPE-TEACHING-PLUGIN.git
   ```

4. Open the new `INKSCAPE-TEACHING-PLUGIN` folder and double-click **`update_windows.bat`**.
5. Start Inkscape. Look under **Extensions > Manuscript**. Symbols are under
   **Object > Symbols** (pick a "Manuscript" library; the dropdown starts on
   "Current document"). Templates are under **File > New from Template**.

## Updating

Close Inkscape, then double-click **`update_windows.bat`** in the cloned folder. It:

1. warns you if `inkscape.exe` is still running and waits until you close it;
2. checks that `git` is installed and runs `git pull --ff-only` to fetch the newest version;
3. deletes every old `manuscript_*` file from `%APPDATA%\inkscape\extensions`, then copies the
   new ones, so old and new files are never mixed;
4. copies `symbols\` to `%APPDATA%\inkscape\symbols` and `templates\` to
   `%APPDATA%\inkscape\templates`;
5. checks the installed file counts match, prints a summary and waits for a key press.

If you ever see `unrecognized arguments: --tab` when pressing Apply, some files are old:
run `update_windows.bat` again.

`install_extensions_windows.bat` is the older install-only script (no git needed, for a
downloaded zip): it only copies the extensions.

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
| `update_windows.bat` | one-click updater (git pull, then install) |
| `install_extensions_windows.bat` | install-only script for the extensions |
| `README_toolkit.txt` | the full original toolkit readme (every extension, option and template) |

## Other systems

Copy the folders by hand: `extensions/*` into Inkscape's *User extensions* folder
(Edit > Preferences > System), `symbols/*` into the *User symbols* folder and `templates/*`
into the *User templates* folder. On Linux these are under `~/.config/inkscape/`. Delete old
`manuscript_*` extension files first.
