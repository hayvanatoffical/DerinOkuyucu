@echo off
REM =====================================================================
REM  Derin Okuyucu - Kurulum EXE Derleme (Launcher for PowerShell)
REM  TUM MANTIK KurulumuDerle.ps1 icindedir (Batch'in & karakteri, Turkce
REM  karakter, bosluk gibi sorunlari cozmek icin PowerShell kullanilir).
REM =====================================================================
chcp 65001 >nul

set "SCRIPT_FULL=%~dp0KurulumuDerle.ps1"
if NOT EXIST "%SCRIPT_FULL%" (
    echo [HATA] KurulumuDerle.ps1 bulunamadi: %SCRIPT_FULL%
    echo Lutfen dosyanin setup klasoru icinde oldugundan emin olun.
    pause
    exit /b 1
)

REM PowerShell ExecutionPolicy Bypass ile (kullanici imza zorunlulugunu kaldir)
REM -NoProfile kullanicinin kendi profile scriptlerinin calismasini engeller
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_FULL%"

set "EXIT_CODE=%ERRORLEVEL%"
exit /b %EXIT_CODE%
