@echo off
echo Windows'ta Uzun Dosya Yollarini (Long Paths) Aktiflestiriyor...
reg add "HKLM\SYSTEM\CurrentControlSet\Control\FileSystem" /v LongPathsEnabled /t REG_DWORD /d 1 /f
if %errorlevel% neq 0 (
    echo.
    echo HATA: Bu scripti Yonetici Olarak Calistirmalisiniz!
    echo Lutfen dosyaya sag tiklayip "Yonetici olarak calistir" secenegini secin.
    pause
    exit /b 1
)
echo.
echo Islem basarili! Uzun dosya yollari aktiflestirildi.
pause
