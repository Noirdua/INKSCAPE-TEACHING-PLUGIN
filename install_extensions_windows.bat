@echo off
rem Installs the Manuscript extensions into the standard Inkscape user folder.
rem Close Inkscape first.  Run this from the unzipped toolkit folder.
setlocal
title Manuscript toolkit - install extensions
set "SRC=%~dp0extensions"
set "DEST=%APPDATA%\inkscape\extensions"

if not exist "%SRC%\manuscript_common.py" goto nosrc
tasklist /fi "imagename eq inkscape.exe" 2>nul | find /i "inkscape.exe" >nul
if not errorlevel 1 goto running

if not exist "%DEST%" mkdir "%DEST%"
echo Removing old manuscript_* files from %DEST%
del /q "%DEST%\manuscript_*" 2>nul
del /q "%DEST%\__pycache__\manuscript_*" 2>nul
echo Copying the new files
copy /y "%SRC%\manuscript_*" "%DEST%\" >nul

set /a NINX=0
set /a NPY=0
for %%F in ("%DEST%\manuscript_*.inx") do set /a NINX+=1
for %%F in ("%DEST%\manuscript_*.py") do set /a NPY+=1
echo Installed: %NINX% .inx files and %NPY% .py files (expected 15 and 19)

findstr /c:"tabs-2026-11-28" "%DEST%\manuscript_common.py" >nul
if errorlevel 1 goto badcopy
if not "%NINX%"=="15" goto badcopy
if not "%NPY%"=="19" goto badcopy

echo.
echo OK. Start Inkscape and look under Extensions - Manuscript.
echo If a Manuscript extension still draws nothing, send the files
echo   %TEMP%\manuscript_extensions.log
echo   %APPDATA%\inkscape\extension-errors.log
pause
exit /b 0

:nosrc
echo This file must stay next to the "extensions" folder of the unzipped toolkit.
echo Unzip the whole zip first, then run it from there.
pause
exit /b 1

:running
echo Inkscape is running. Close it completely, then run this again.
pause
exit /b 1

:badcopy
echo.
echo SOMETHING IS WRONG: the copy is incomplete or an old manuscript_common.py is still there.
echo Check that %DEST% is your "User extensions" folder
echo in Inkscape: Edit - Preferences - System - User extensions.
echo If it is a different folder, copy every file from the toolkit "extensions" folder there by hand.
pause
exit /b 1
