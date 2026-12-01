#!/usr/bin/env python3
"""Manuscript toolkit: update from GitHub and install into Inkscape (Windows, macOS, Linux).

    python update.py                  git pull --ff-only, then install
    python update.py --install-only   install from this folder, no git (alias --no-pull)
    python update.py --dry-run        show what would change, change nothing
    python update.py --yes            no questions, no pause at the end
    python update.py --config-dir D   use D as Inkscape's user config folder

On Windows run it as  py update.py ; on macOS and Linux as  python3 update.py .
Python 3.6+ and the standard library only.  Close Inkscape first.
"""
import argparse
import filecmp
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
PREFIX = "manuscript_"          # every file this toolkit installs starts with this


for _stream in (sys.stdout, sys.stderr):      # never crash on a console that cannot show a character
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass


# --------------------------------------------------------------- locations ---
def detect_config_dir(system, env, home, exists=os.path.isdir):
    """Return (config_dir, note) for Inkscape's user folder.  Pure: pass system name
    ('Windows', 'Darwin', 'Linux'), an environment dict, the home folder and an
    is-directory test, so it can be checked for every OS from any OS."""
    home = str(home)
    if system == "Windows":
        appdata = env.get("APPDATA") or os.path.join(home, "AppData", "Roaming")
        return os.path.join(appdata, "inkscape"), "Windows %APPDATA%"
    if system == "Darwin":
        lib = os.path.join(home, "Library", "Application Support",
                           "org.inkscape.Inkscape", "config", "inkscape")
        xdg = os.path.join(home, ".config", "inkscape")
        if not exists(lib) and exists(xdg):
            return xdg, "macOS: ~/.config/inkscape (the Library folder does not exist)"
        return lib, "macOS Library folder"
    # Linux and everything else
    base = env.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    std = os.path.join(base, "inkscape")
    flatpak = os.path.join(home, ".var", "app", "org.inkscape.Inkscape", "config", "inkscape")
    snap = os.path.join(home, "snap", "inkscape", "current", ".config", "inkscape")
    if exists(std):
        others = [p for p in (flatpak, snap) if exists(p)]
        note = "Linux standard folder"
        if others:
            note += " (also found: %s; use --config-dir to pick one of those)" % ", ".join(others)
        return std, note
    if exists(flatpak):
        return flatpak, "Flatpak Inkscape (the standard folder does not exist)"
    if exists(snap):
        return snap, "Snap Inkscape (the standard folder does not exist)"
    return std, "Linux standard folder (will be created)"


# ---------------------------------------------------------------- helpers ----
def say(msg=""):
    print(msg)
    sys.stdout.flush()


def inkscape_running():
    """True if an Inkscape process is running, False if not, None if we cannot tell."""
    try:
        if platform.system() == "Windows":
            out = subprocess.run(["tasklist", "/fi", "imagename eq inkscape.exe"],
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 universal_newlines=True).stdout
            return "inkscape.exe" in out.lower()
        if shutil.which("pgrep"):
            return subprocess.run(["pgrep", "-x", "inkscape"], stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL).returncode == 0
        out = subprocess.run(["ps", "-A", "-o", "comm="], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, universal_newlines=True).stdout
        return any(os.path.basename(l.strip()).lower() == "inkscape" for l in out.splitlines())
    except (OSError, ValueError):
        return None


def ask(prompt):
    try:
        return input(prompt)
    except EOFError:
        return "q"


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=str(REPO))


def git_short_hash():
    if not (REPO / ".git").exists() or not shutil.which("git"):
        return None
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%h  %ad  %s", "--date=short"],
                             cwd=str(REPO), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             encoding="utf-8", errors="replace").stdout.strip()
        return out or None
    except OSError:
        return None


def files_in(folder, suffixes=None):
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.iterdir()
                  if p.is_file() and p.suffix != ".pyc"
                  and (suffixes is None or p.suffix.lower() in suffixes))


def stale(folder):
    """manuscript_* files in an installed folder (and their .pyc in __pycache__)."""
    found = []
    if folder.is_dir():
        found += [p for p in folder.glob(PREFIX + "*") if p.is_file()]
        found += [p for p in (folder / "__pycache__").glob(PREFIX + "*") if p.is_file()]
    return sorted(found)


def remove(paths, dry):
    for p in paths:
        say("  %s %s" % ("would remove" if dry else "remove", p))
        if not dry:
            p.unlink()


def copy(files, dest, dry):
    for f in files:
        say("  %s %s" % ("would copy  " if dry else "copy       ", dest / f.name))
        if not dry:
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy(str(f), str(dest / f.name))     # new mtime, so no stale .pyc


# ------------------------------------------------------------------- main ---
def main(argv=None):
    ap = argparse.ArgumentParser(description="Update and install the Manuscript Inkscape toolkit.")
    ap.add_argument("--install-only", "--no-pull", dest="install_only", action="store_true",
                    help="skip 'git pull'; install from this folder as it is")
    ap.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
    ap.add_argument("--yes", "-y", action="store_true", help="no prompts and no pause at the end")
    ap.add_argument("--config-dir", metavar="PATH", help="Inkscape user config folder to install into")
    args = ap.parse_args(argv)
    dry, interactive = args.dry_run, not args.yes

    say("Manuscript toolkit - %s" % ("dry run (nothing will be changed)" if dry else "update and install"))
    say("Python %s on %s" % (platform.python_version(), platform.system()))

    # ---- where to install ---------------------------------------------------
    if args.config_dir:
        cfg, note = Path(os.path.expanduser(args.config_dir)), "from --config-dir"
    else:
        cfg_s, note = detect_config_dir(platform.system(), os.environ, Path.home())
        cfg = Path(cfg_s)
    say("Inkscape user folder: %s" % cfg)
    say("  (%s)" % note)
    ext_dst, sym_dst, tpl_dst = cfg / "extensions", cfg / "symbols", cfg / "templates"

    ext_src = files_in(REPO / "extensions", {".inx", ".py"})
    sym_src = files_in(REPO / "symbols", {".svg"})
    tpl_src = files_in(REPO / "templates", {".svg"})
    if not any(p.name == "manuscript_common.py" for p in ext_src):
        say("ERROR: %s has no extensions/manuscript_common.py - run this from the toolkit folder." % REPO)
        return 1

    # ---- Inkscape must be closed -------------------------------------------
    while True:
        running = inkscape_running()
        if not running:
            if running is None:
                say("Note: could not check whether Inkscape is running; make sure it is closed.")
            break
        say("")
        say("WARNING: Inkscape is running. Save your work and close all Inkscape windows.")
        if dry or not interactive:
            say("  (continuing because of %s)" % ("--dry-run" if dry else "--yes"))
            break
        if ask("Press Enter after closing Inkscape to re-check, or type q to quit: ").strip().lower().startswith("q"):
            say("Stopped. Nothing was changed.")
            return 1

    # ---- git pull -------------------------------------------------------------
    if args.install_only:
        say("\nSkipping git pull (--install-only).")
    else:
        say("\nUpdating from GitHub (git pull --ff-only) ...")
        if not shutil.which("git"):
            say("ERROR: git was not found. Install it (https://git-scm.com/downloads) or run with --install-only.")
            return 1
        if not (REPO / ".git").exists():
            say("ERROR: this folder is not a git clone, so it cannot pull.")
            say("  Get it with:  git clone https://github.com/Noirdua/INKSCAPE-TEACHING-PLUGIN.git")
            say("  or run with --install-only to install the files you have.")
            return 1
        if dry:
            say("  would run: git pull --ff-only")
        elif git("pull", "--ff-only").returncode != 0:
            say("\nERROR: git pull --ff-only failed. Nothing was installed.")
            say("  Check the internet connection, or whether files here were edited.")
            say("  To discard local edits and take the GitHub version:  git reset --hard @{u}")
            return 1
        # the pull may have changed the files
        ext_src = files_in(REPO / "extensions", {".inx", ".py"})
        sym_src = files_in(REPO / "symbols", {".svg"})
        tpl_src = files_in(REPO / "templates", {".svg"})

    # ---- install --------------------------------------------------------------
    try:
        say("\nExtensions -> %s" % ext_dst)
        remove(stale(ext_dst), dry)
        copy(ext_src, ext_dst, dry)
        say("\nSymbols -> %s" % sym_dst)
        remove([p for p in stale(sym_dst) if p.suffix.lower() == ".svg"], dry)
        copy(sym_src, sym_dst, dry)
        say("\nTemplates -> %s  (existing files with the same name are overwritten)" % tpl_dst)
        copy(tpl_src, tpl_dst, dry)
    except OSError as e:
        say("\nERROR: %s\n  Is Inkscape closed, and is %s writable?" % (e, cfg))
        return 1

    # ---- verify and summarise -------------------------------------------------
    src_inx = sum(1 for p in ext_src if p.suffix == ".inx")
    src_py = sum(1 for p in ext_src if p.suffix == ".py")
    say("")
    if dry:
        say("Dry run finished: would install %d .inx + %d .py extension files, %d symbol file(s), "
            "%d templates. Nothing was changed." % (src_inx, src_py, len(sym_src), len(tpl_src)))
        return 0
    dst_inx = len(list(ext_dst.glob(PREFIX + "*.inx")))
    dst_py = len(list(ext_dst.glob(PREFIX + "*.py")))
    pairs = [(p, ext_dst) for p in ext_src] + [(p, sym_dst) for p in sym_src] + [(p, tpl_dst) for p in tpl_src]
    differ = [p.name for p, d in pairs
              if not (d / p.name).is_file() or not filecmp.cmp(str(p), str(d / p.name), shallow=False)]
    ok = (dst_inx == src_inx and dst_py == src_py and not differ)
    say("=" * 60)
    say(" Extensions : %d .inx and %d .py installed (toolkit has %d and %d)" % (dst_inx, dst_py, src_inx, src_py))
    say(" Symbols    : %d file(s) in %s" % (len(sym_src), sym_dst))
    say(" Templates  : %d file(s) in %s" % (len(tpl_src), tpl_dst))
    commit = git_short_hash()
    if commit:
        say(" Version    : %s" % commit)
    if ok:
        result = "OK"
    elif differ:
        result = "PROBLEM - these installed files do not match the toolkit: " + ", ".join(differ)
    else:
        result = "PROBLEM - the installed file counts differ from the toolkit"
    say(" Result     : %s" % result)
    say("=" * 60)
    if ok:
        say("Start Inkscape: the extensions are under Extensions > Manuscript.")
        say("If one draws nothing, send the files manuscript_extensions.log (in your temp folder)")
        say("and extension-errors.log (in %s)." % cfg)
    else:
        say("Is %s really your 'User extensions' folder? (Inkscape: Edit > Preferences > System)" % ext_dst)
        say("If not, run again with --config-dir <the folder that contains 'extensions'>.")
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        code = main()
    except KeyboardInterrupt:
        code = 130
    if code is not None and "--yes" not in sys.argv and "-y" not in sys.argv \
            and "--dry-run" not in sys.argv and sys.stdin and sys.stdin.isatty() \
            and platform.system() == "Windows":
        ask("\nPress Enter to close this window.")      # keeps a double-click window open
    sys.exit(code)
