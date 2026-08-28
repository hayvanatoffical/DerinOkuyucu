@echo off
REM Derin Okuyucu - cift tiklamayla baslatir
REM NOT: Klasor adinda '&' oldugu icin TUM %~dp0 kullanimlari tirnakli olmali,
REM aksi halde cmd '&' isaretini komut ayirici sanip yolu boler.
chcp 65001 >nul
pushd "%~dp0"
set PYTHONUTF8=1
REM PYTHONPATH gerekmez: pushd cwd'yi ayarladi, 'python -m src' paketi cwd'den bulur.
echo.
echo   Derin Okuyucu baslatiliyor... (tarayici otomatik acilacak)
echo   Ilk acilis birkac saniye surebilir, lutfen bekleyin.
echo   Kapatmak icin bu pencereyi kapatin.
echo.
"%~dp0venv\Scripts\python.exe" -m src
popd
pause
