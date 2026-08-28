@echo off
REM Derin Okuyucu kurulum scripti

cd /d "%~dp0"

echo ========================================
echo Derin Okuyucu Kurulum Scripti
echo ========================================
echo.

REM 1. Virtual environment oluştur
echo [1/4] Virtual environment olusturuluyor...
python -m venv venv
if errorlevel 1 (
    echo HATA: Virtual environment olusturulamadi!
    pause
    exit /b 1
)
echo Tamamlandi!
echo.

REM 2. Kurulum baslangici
echo [2/4] Virtual environment kullaniliyor...
echo.

REM 3. PyTorch CUDA kurulumu
echo [3/4] PyTorch CUDA kuruluyor...
echo Bu islem biraz zaman alabilir...
"%~dp0venv\Scripts\python.exe" -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
if errorlevel 1 (
    echo UYARI: PyTorch CUDA cu128 kurulumu basarisiz, cu126 deneniyor...
    "%~dp0venv\Scripts\python.exe" -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu126
    if errorlevel 1 (
        echo UYARI: PyTorch CUDA kurulumu basarisiz!
        echo CPU versiyonu kullanilacak.
    )
)
echo.

REM 4. Diğer paketleri kur
echo [4/4] Diger paketler kuruluyor...
"%~dp0venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo HATA: Paket kurulumu basarisiz!
    pause
    exit /b 1
)
echo.

REM CUDA kontrolü
echo ========================================
echo CUDA Kontrolu
echo ========================================
"%~dp0venv\Scripts\python.exe" -c "import torch; print('PyTorch:', torch.__version__); print('CUDA Mevcut:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'Yok')"
echo.

echo ========================================
echo Kurulum tamamlandi!
echo ========================================
echo.

REM PDF fontlari
echo Fontlar indiriliyor (PDF icin)...
"%~dp0venv\Scripts\python.exe" scripts\download_fonts.py
echo.

echo ========================================
echo Uygulamayi baslatmak icin: run.bat
echo.
pause
