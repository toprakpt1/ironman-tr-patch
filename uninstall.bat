@echo off
rem Iron Man (2008) Turkish text patch - Windows uninstaller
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

%PY% restore.py
echo.
echo Oyun metinleri Ingilizceye dondu. Tekrar Turkce icin: install.bat
pause
