# 📦 Derin Okuyucu - Detaylı Kurulum Kılavuzu

## Ön Gereksinimler

### 1. NVIDIA GPU Sürücüleri

CUDA 12.x sürücülerini yükleyin:
- [NVIDIA Sürücüleri İndir](https://www.nvidia.com/Download/index.aspx)
- Sürücü versiyonunuzu kontrol: `nvidia-smi`

### 2. Python 3.11+

```cmd
python --version
```

Eğer yüklü değilse:
- [Python İndir](https://www.python.org/downloads/)
- Kurulumda "Add Python to PATH" seçeneğini işaretleyin

### 3. ffmpeg

```cmd
winget install Gyan.FFmpeg
```

veya manuel:
- [ffmpeg İndir](https://www.gyan.dev/ffmpeg/builds/)
- PATH'e ekleyin

## Adım Adım Kurulum

### Yöntem 1: Otomatik Kurulum (Önerilen)

1. Projeyi indirin/klonlayın
2. `setup.bat` dosyasını çift tıklayın
3. Kurulum tamamlanınca `run.bat` ile başlatın

### Yöntem 2: Manuel Kurulum

#### 1. Virtual Environment

```cmd
cd "D:\All_Projects\mp3&mp4_Derinokuyucu"
python -m venv venv
venv\Scripts\activate
```

#### 2. PyTorch CUDA

**ÖNEMLİ:** Önce CUDA versiyonunu kurmalısınız!

**CUDA 12.4:**
```cmd
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu124
```

**CUDA 12.6:**
```cmd
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu126
```

**CUDA 12.8:**
```cmd
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
```

**CUDA Kontrolü:**
```cmd
python -c "import torch; print('CUDA:', torch.cuda.is_available())"
```

#### 3. Diğer Paketler

```cmd
pip install -r requirements.txt
```

**NOT:** Eğer `av` paketi derleme hatası verirse:
```cmd
pip install av==13.1.0 --only-binary=av
```

#### 4. API Anahtarları

`.env.example` dosyasını `.env` olarak kopyalayın ve anahtarlarınızı girin:

```cmd
copy .env.example .env
notepad .env
```

veya arayüzden Ayarlar sekmesinden girin.

## Yaygın Sorunlar

### 🔴 CUDA False Dönüyor

**Çözüm:**
```cmd
pip uninstall torch torchaudio
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu124
```

### 🔴 PyAV Derleme Hatası

**Çözüm:**
```cmd
pip install av==13.1.0 --only-binary=av
```

MSVC kurmayın - wheel binary kullanın!

### 🔴 pyannote Model Erişim Hatası

1. [HuggingFace](https://huggingface.co) hesap oluşturun
2. [pyannote/speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1) modeline gidin
3. "Agree and access repository" tıklayın
4. Token oluşturun: Settings > Access Tokens > New Token (read)
5. Ayarlar sekmesinden token'ı girin

### 🔴 ffmpeg Bulunamadı

**Çözüm:**
```cmd
winget install Gyan.FFmpeg
```

Sonra terminali yeniden başlatın.

### 🔴 Out of Memory (OOM)

GPU'nuz 12GB'dan azsa:

`src/config.py` içinde:
```python
"compute_type": "int8"  # int8_float16 yerine
"whisper_model": "large-v2"  # large-v3 yerine
```

## İlk Çalıştırma

```cmd
venv\Scripts\python.exe src\app.py
```

Tarayıcıda açılacak: `http://127.0.0.1:7860`

## Model İndirme

İlk kullanımda modeller otomatik indirilir:
- WhisperX large-v3: ~3 GB
- pyannote diarization: ~50 MB

İnternet bağlantınızın iyi olduğundan emin olun.

## Performans İyileştirme

### RTX 3060 12GB İçin

```python
# src/config.py DEFAULTS
"whisper_model": "large-v3",
"compute_type": "int8_float16",  # En iyi
```

### Daha Az VRAM (8GB)

```python
"whisper_model": "medium",
"compute_type": "int8",
```

### CPU Only (Yavaş)

```python
"compute_type": "int8",
```

GPU olmadan da çalışır ama 10-20x daha yavaş.

## Sonraki Adımlar

1. ✅ Kurulum tamamlandı
2. 📝 Ayarlar sekmesinden API anahtarlarınızı girin
3. 🎙️ Bir test dosyası yükleyin
4. 🚀 İşle butonuna basın!

## Destek

Sorun yaşıyorsanız:
- GitHub Issues açın
- Hata mesajlarını ekleyin
- `nvidia-smi` çıktısını paylaşın

---

**Başarılı kurulum için!** 🎉
