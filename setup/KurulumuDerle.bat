@echo off
REM =====================================================================
REM  Derin Okuyucu - Kurulum EXE Derleme (Launcher for PowerShell)
REM =====================================================================
chcp 65001 >nul

REM Uzun yol (MAX_PATH) sorununu cozmek icin gecici bir surucu (X:) olustur.
set "PROJ_DIR=%~dp0.."
pushd "%PROJ_DIR%"
set "PROJ_DIR=%CD%"
popd

REM Bosta bir surucu harfi bul
set "DRIVE_LETTER="
for %%D in (X Y Z W V U T S R Q P O N M L K J I H G F E) do (
    if not exist %%D:\ (
        set "DRIVE_LETTER=%%D"
        goto :found_drive
    )
)
:found_drive

if defined DRIVE_LETTER (
    echo [INFO] Uzun yol sorunu icin %DRIVE_LETTER%: surucusu olusturuluyor...
    subst %DRIVE_LETTER%: "%PROJ_DIR%"
    set "SCRIPT_FULL=%DRIVE_LETTER%:\setup\KurulumuDerle.ps1"
    
    REM PowerShell'i gecici surucuden baslat
    powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& '%DRIVE_LETTER%:\setup\KurulumuDerle.ps1'"
    set "EXIT_CODE=%ERRORLEVEL%"
    
    REM Isimiz bitince surucuyu sil
    subst %DRIVE_LETTER%: /D
) else (
    set "SCRIPT_FULL=%~dp0KurulumuDerle.ps1"
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_FULL%"
    set "EXIT_CODE=%ERRORLEVEL%"
)

if %EXIT_CODE% NEQ 0 (
    echo.
    echo [HATA] Derleme islemi basarisiz oldu. Exit Code: %EXIT_CODE%
    pause
) else (
    echo.
    echo [BILGI] Derleme basariyla tamalandi! EXE dosyasi _dagitim klasorundedir.
    pause
)

exit /b %EXIT_CODE%
