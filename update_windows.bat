@echo off
rem Manuscript toolkit - one-click updater for Windows.
rem Double-click this file. It downloads the newest version from GitHub (git pull)
rem and installs the extensions, symbols and templates into Inkscape's user folder.
setlocal
title Manuscript toolkit - update
cd /d "%~dp0"

set "EXT_DEST=%APPDATA%\inkscape\extensions"
set "SYM_DEST=%APPDATA%\inkscape\symbols"
set "TPL_DEST=%APPDATA%\inkscape\templates"

echo ==============================================
echo  Manuscript toolkit - update
echo ==============================================
echo.

rem ---- 1. Inkscape must be closed ----------------------------------------
:checkink
tasklist /fi "imagename eq inkscape.exe" 2>nul | find /i "inkscape.exe" >nul
if errorlevel 1 goto inkclosed
echo WARNING: Inkscape is running.
echo Save your work and close ALL Inkscape windows, then
pause
goto checkink
:inkclosed

rem ---- 2. git must exist and this must be a git clone --------------------
where git >nul 2>nul
if errorlevel 1 goto nogit
if not exist "%~dp0.git" goto norepo

rem ---- 3. fetch the newest version ---------------------------------------
echo Downloading the newest version from GitHub ...
git pull --ff-only
if errorlevel 1 goto pullfail
echo.

rem ---- 4. install extensions (old manuscript_* files are removed first) --
if not exist "%~dp0extensions\manuscript_common.py" goto badrepo
if not exist "%EXT_DEST%" mkdir "%EXT_DEST%"
echo Removing old manuscript_* extension files ...
del /q "%EXT_DEST%\manuscript_*" 2>nul
del /q "%EXT_DEST%\__pycache__\manuscript_*" 2>nul
echo Copying extensions ...
copy /y "%~dp0extensions\manuscript_*" "%EXT_DEST%\" >nul
if errorlevel 1 goto copyfail

set /a SRC_INX=0
set /a SRC_PY=0
set /a DST_INX=0
set /a DST_PY=0
for %%F in ("%~dp0extensions\manuscript_*.inx") do set /a SRC_INX+=1
for %%F in ("%~dp0extensions\manuscript_*.py") do set /a SRC_PY+=1
for %%F in ("%EXT_DEST%\manuscript_*.inx") do set /a DST_INX+=1
for %%F in ("%EXT_DEST%\manuscript_*.py") do set /a DST_PY+=1

rem ---- 5. symbols ---------------------------------------------------------
if not exist "%SYM_DEST%" mkdir "%SYM_DEST%"
rem older versions installed these libraries; their pieces are extensions now
for %%N in (grids teaching ornaments arabic_forms numerals geometry esoteric symbols) do del /q "%SYM_DEST%\manuscript_%%N.svg" 2>nul
echo Copying symbols ...
copy /y "%~dp0symbols\*.svg" "%SYM_DEST%\" >nul
if errorlevel 1 goto copyfail

rem ---- 6. templates -------------------------------------------------------
if not exist "%TPL_DEST%" mkdir "%TPL_DEST%"
echo Copying templates ...
copy /y "%~dp0templates\*.svg" "%TPL_DEST%\" >nul
if errorlevel 1 goto copyfail
set /a TPL_N=0
for %%F in ("%~dp0templates\*.svg") do set /a TPL_N+=1

rem ---- 7. check and summarise --------------------------------------------
if not "%SRC_INX%"=="%DST_INX%" goto badcount
if not "%SRC_PY%"=="%DST_PY%" goto badcount

echo.
echo ==============================================
echo  Update finished
echo ==============================================
echo  Extensions : %DST_INX% .inx and %DST_PY% .py   in %EXT_DEST%
echo  Symbols    : manuscript_glyphs.svg           in %SYM_DEST%
echo  Templates  : %TPL_N% files                   in %TPL_DEST%
echo.
echo Latest change:
git log -1 --format="  %%h  %%ad  %%s" --date=short
echo.
echo Start Inkscape. The extensions are under Extensions - Manuscript.
echo If one draws nothing, send these files:
echo   %TEMP%\manuscript_extensions.log
echo   %APPDATA%\inkscape\extension-errors.log
echo.
pause
exit /b 0

:nogit
echo ERROR: git was not found.
echo Install "Git for Windows" from https://git-scm.com/download/win
echo (the default options are fine), then run this file again.
echo.
pause
exit /b 1

:norepo
echo ERROR: this folder is not a git clone, so it cannot update itself.
echo Get it once with:
echo   git clone https://github.com/Noirdua/INKSCAPE-TEACHING-PLUGIN.git
echo and run update_windows.bat from the new folder.
echo.
pause
exit /b 1

:pullfail
echo.
echo ERROR: "git pull --ff-only" failed. Nothing was installed.
echo Common causes: no internet, or files in this folder were edited here.
echo To throw away local edits and take the GitHub version, run in this folder:
echo   git reset --hard @{u}
echo and then run this file again.
echo.
pause
exit /b 1

:badrepo
echo ERROR: the extensions folder is missing from this clone. Nothing was installed.
echo.
pause
exit /b 1

:copyfail
echo.
echo ERROR: copying failed. Check that Inkscape is closed and that
echo %APPDATA%\inkscape is writable, then run this file again.
echo.
pause
exit /b 1

:badcount
echo.
echo ERROR: the installed file counts do not match the toolkit:
echo   .inx  toolkit %SRC_INX%  installed %DST_INX%
echo   .py   toolkit %SRC_PY%  installed %DST_PY%
echo Is %EXT_DEST% really your "User extensions" folder?
echo In Inkscape: Edit - Preferences - System - User extensions.
echo If it is another folder, copy every manuscript_* file from the
echo extensions folder there by hand.
echo.
pause
exit /b 1
