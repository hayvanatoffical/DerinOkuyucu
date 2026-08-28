# 🎙️ Derin Okuyucu

**Akıllı Transkripsiyon & Konuşmacı Ayrıştırma Sistemi**

Video/ses kayıtlarını çok konuşmacılı, Türkçe-Arapça-Farsça kod-değişimli konuşmayı profesyonel şekilde metne çevirir.

## ✨ Özellikler

- ✅ **Çok konuşmacılı transkripsiyon** - Konuşmacıları karıştırmadan ayırır
- ✅ **Çoklu dil desteği** - Türkçe, Arapça, Farsça (Osmanlıca ders üslubu)
- ✅ **Akıllı LLM düzeltme** - Gemini ile hata minimizasyonu
- ✅ **Otomatik isimlendirme** - Konuşmacıları akıllıca isimlendirir
- ✅ **PDF export** - Profesyonel PDF çıktısı
- ✅ **GPU hızlandırma** - NVIDIA CUDA desteği
- ✅ **BYOK güvenliği** - Anahtarlarınız sizde kalır

## 🖥️ Sistem Gereksinimleri

- **GPU:** NVIDIA RTX 3060 12GB (veya benzer)
- **CPU:** AMD Ryzen 5 5600 veya üstü
- **RAM:** 16GB
- **OS:** Windows 11
- **CUDA:** 12.x sürücüleri

## 🚀 Kurulum

### 1. Python Ortamı

```cmd
cd "D:\All_Projects\mp3&mp4_Derinokuyucu"
python -m venv venv
venv\Scripts\activate
```

### 2. PyTorch CUDA Kurulumu

```cmd
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
```

### 3. Diğer Paketler

```cmd
pip install -r requirements.txt
```

### 4. CUDA Kontrolü

```cmd
python -c "import torch; print('CUDA:', torch.cuda.is_available())"
```

`True` görmelisiniz!

## 🔑 API Anahtarları

### HuggingFace Token (Ücretsiz)

1. [huggingface.co](https://huggingface.co) hesap oluşturun
2. [pyannote/speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1) modeline "Agree" deyin
3. Settings > Access Tokens > New Token

### Gemini API (Ücretsiz Kotalı)

1. [ai.google.dev](https://ai.google.dev) 'e gidin
2. "Get API Key" tıklayın
3. Ücretsiz kota: 1500 istek/gün

## 📖 Kullanım

### Web Arayüzü (Önerilen)

En kolayı: **`Baslat.bat`** dosyasına çift tıklayın. Alternatif olarak komut satırından:

```cmd
venv\Scripts\python.exe -m src
```

> Not: `python src\app.py` şeklinde ÇALIŞMAZ (göreli importlar nedeniyle). Her zaman
> `-m src` veya `Baslat.bat` kullanın.

Tarayıcınızda otomatik açılır: `http://127.0.0.1:7860`

### CLI Kullanımı

```python
from src import pipeline

result = pipeline.process_file(
    "input/recording.mp4",
    output_path="output/transcript.txt"
)

print(result["transcript"])
```

## 📂 Proje Yapısı

```
mp3&mp4_Derinokuyucu/
├── src/
│   ├── app.py           # Gradio web arayüzü
│   ├── pipeline.py      # Ana orkestrasyon
│   ├── audio.py         # Ses ayıklama (ffmpeg)
│   ├── transcribe.py    # WhisperX transkripsiyon
│   ├── diarize.py       # pyannote konuşmacı ayrıştırma
│   ├── parser.py        # Gemini akıllı düzeltme
│   ├── pdf_export.py    # PDF çıktı
│   ├── scribe.py        # ElevenLabs Scribe (Katman B)
│   └── config.py        # BYOK config yönetimi
├── input/               # Girdi dosyaları
├── output/              # Çıktı dosyaları
├── models/              # İndirilmiş modeller
├── config/              # Kullanıcı ayarları
├── PLAN.md              # Mimari & kararlar
├── HANDOFF.md           # Devir promptu
└── requirements.txt     # Python bağımlılıkları
```

## 🎯 İki Katman

### Katman A: Standart (Ücretsiz/Lokal)

- **Transkripsiyon:** WhisperX large-v3 (lokal)
- **Diarization:** pyannote.audio 3.1 (lokal)
- **Parser:** Gemini 2.0 Flash-Lite (Ayarlar'dan değiştirilebilir)
- **Maliyet:** ~$0.02/saat (sadece LLM)

### Katman B: Pro (Yüksek Kalite)

- **Transkripsiyon:** ElevenLabs Scribe (en düşük WER)
- **Diarization:** Dahili
- **Parser:** Gemini 2.0 Flash-Lite (Ayarlar'dan değiştirilebilir)
- **Maliyet:** ~$0.42/saat

## 🔧 Sorun Giderme

### PyTorch CPU Sorunu

Eğer `torch.cuda.is_available()` False dönüyorsa:

```cmd
pip uninstall torch torchaudio
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
```

### ffmpeg Bulunamadı

```cmd
winget install Gyan.FFmpeg
```

### PyAV Derleme Hatası

Her zaman pinli versiyonu kullanın:

```cmd
pip install av==13.1.0 --only-binary=av
```

## 🧪 Test

Kurulumu ve tüm zinciri (importlar, CUDA, WhisperX, PDF, diarization imzası) doğrular:

```cmd
venv\Scripts\python.exe scripts\smoke_test.py
```
`TÜM TESTLER GEÇTİ ✅` görmelisiniz.

## 📝 Lisans

MIT License - Detaylar için LICENSE dosyasına bakın.

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/amazing`)
3. Commit edin (`git commit -m 'feat: add amazing feature'`)
4. Push edin (`git push origin feature/amazing`)
5. Pull Request açın

## 📧 İletişim

Sorularınız için issue açın!

---

**Made with ❤️ for Osmanlıca ders transkripsiyon**
