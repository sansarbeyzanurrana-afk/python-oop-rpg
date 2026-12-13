@echo off
REM Bu dosyaya cift tiklayinca oyun penceresi acilir.
REM Ilk calistirmada gerekli kutuphane (pygame-ce) otomatik kurulur.
title Zindanin Derinlikleri
cd /d "%~dp0"

set PY=python
where py >nul 2>nul
if %errorlevel%==0 set PY=py

%PY% -c "import pygame" >nul 2>nul
if errorlevel 1 (
    echo Ilk calistirma: pygame-ce kuruluyor, lutfen bekle...
    %PY% -m pip install -r requirements.txt
)

%PY% main.py
if errorlevel 1 pause
