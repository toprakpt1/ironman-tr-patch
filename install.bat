@echo off
rem Iron Man (2008) Turkish text patch - Windows installer
rem   install.bat          full patch
rem   install.bat --safe   skip Turkish text longer than the English original
setlocal
cd /d "%~dp0"

set "PY=python"
where python >nul 2>nul
if errorlevel 1 set "PY=py -3"
%PY% -c "import sys" >nul 2>nul
if errorlevel 1 (
  echo Python 3 bulunamadi.
  echo https://www.python.org/downloads/ adresinden kurun ve kurulumda
  echo "Add python.exe to PATH" kutusunu isaretleyin.
  pause
  exit /b 1
)

set "TR=translations.json"
set "SKIP="
if /I "%~1"=="--safe" (
  set "TR=translations_safe.json"
  set "SKIP=--skip-longer"
)

echo == Turkce yama uygulaniyor ==
%PY% apply.py --target en --backup %SKIP% --translations "%TR%"
if errorlevel 1 (
  echo.
  echo Yama uygulanamadi. TR_Patch klasorunun oyunun kurulu oldugu klasorde
  echo oldugundan emin olun ^(ironman\ klasoru bir ust dizinde olmali^).
  pause
  exit /b 1
)

echo.
echo Bitti. Oyunu normal sekilde baslatin (GameLauncher.exe veya IronMan.exe).
echo Geri almak icin: uninstall.bat
pause
