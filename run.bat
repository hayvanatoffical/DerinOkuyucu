@echo off
REM Derin Okuyucu hızlı başlatma scripti

echo Derin Okuyucu baslatiliyor...
echo.

cd /d "%~dp0"

REM Uygulamayı başlat (modül olarak — relative import için gerekli)
"%~dp0venv\Scripts\python.exe" -m src.app

pause
