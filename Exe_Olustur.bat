@echo off
REM Bu dosyaya cift tiklayinca oyunun .exe dosyasi olusturulur.
REM Olusan exe: dist\ZindaninDerinlikleri.exe
title EXE Olusturuluyor...
cd /d "%~dp0"

set PY=python
where py >nul 2>nul
if %errorlevel%==0 set PY=py

echo [1/2] Gerekli kutuphaneler kuruluyor (pygame-ce, pyinstaller)...
%PY% -m pip install --upgrade -r requirements.txt pyinstaller
if errorlevel 1 (
    echo.
    echo HATA: Kutuphaneler kurulamadi. Python kurulu mu ve internet var mi kontrol et.
    pause
    exit /b 1
)

echo.
echo [2/2] EXE olusturuluyor, bu islem 1-2 dakika surebilir...
REM Gecici dosyalar OneDrive disinda (TEMP klasorunde) tutulur; OneDrive kilitlemesin diye.
set GECICI=%TEMP%\zindan_exe_build
if exist "%GECICI%" rmdir /s /q "%GECICI%"
%PY% -m PyInstaller --onefile --windowed --noconfirm --name ZindaninDerinlikleri --workpath "%GECICI%" --specpath "%GECICI%" --distpath "%~dp0dist" "%~dp0main.py"
if errorlevel 1 (
    echo.
    echo HATA: EXE olusturulamadi. Yukaridaki mesajlari kontrol et.
    pause
    exit /b 1
)

echo.
echo ==============================================
echo  TAMAM! EXE dosyan hazir:
echo  %~dp0dist\ZindaninDerinlikleri.exe
echo ==============================================
explorer "%~dp0dist"
pause
