@echo off
REM Bu dosyaya cift tiklayinca oyun penceresi acilir; arkada komut penceresi kalmaz.
REM Ilk calistirmada gerekli kutuphane (pygame-ce) otomatik kurulur.
cd /d "%~dp0"

set PY=python
set PYW=pythonw
where py >nul 2>nul
if %errorlevel%==0 (
    set PY=py
    set PYW=pyw
)

%PY% -c "import pygame" >nul 2>nul
if errorlevel 1 (
    echo Ilk calistirma: pygame-ce kuruluyor, lutfen bekle...
    %PY% -m pip install -r requirements.txt
)

start "" %PYW% main.py
exit
