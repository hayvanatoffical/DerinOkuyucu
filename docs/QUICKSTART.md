# 🚀 Hızlı Başlangıç

5 dakikada Derin Okuyucu'yu çalıştırın!

## 1. Kurulum (İlk Kez)

```cmd
setup.bat
```

Bu script:
- Virtual environment oluşturur
- PyTorch CUDA kurar
- Tüm paketleri kurar
- CUDA'yı test eder

## 2. Sistem Testi

```cmd
venv\Scripts\python.exe quick_test.py
```

Tüm bileşenlerin çalıştığını doğrulayın.

## 3. API Anahtarları

### HuggingFace Token

1. [huggingface.co](https://huggingface.co) → Kayıt ol
2. [pyannote model](https://huggingface.co/pyannote/speaker-diarization-3.1) → "Agree"
3. Settings → Access Tokens → New Token (read)
4. Token'ı kopyala

### Gemini API

1. [ai.google.dev](https://ai.google.dev) → "Get API Key"
2. API Key oluştur (ücretsiz)
3. Key'i kopyala

## 4. Uygulamayı Başlat

```cmd
run.bat
```

veya:

```cmd
venv\Scripts\python.exe src\app.py
```

Tarayıcı otomatik açılır: `http://127.0.0.1:7860`

## 5. Anahtarları Gir

1. ⚙️ **Ayarlar** sekmesine git
2. HuggingFace Token'ı yapıştır
3. Gemini API Key'i yapıştır
4. 💾 **Kaydet** tıkla

## 6. İlk Transkripsiyon

1. 📝 **Transkripsiyon** sekmesine dön
2. Ses/video dosyanızı sürükle-bırak
3. 🚀 **İşle** tıkla
4. Bekle (ilk kez modeller indirilir)
5. Sonucu görüntüle!

## Sorun mu yaşıyorsunuz?

### CUDA False

```cmd
pip uninstall torch torchaudio
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu124
```

### ffmpeg Yok

```cmd
winget install Gyan.FFmpeg
```

Terminali yeniden başlatın.

### Daha Fazla Yardım

- [INSTALL.md](INSTALL.md) - Detaylı kurulum
- [README.md](README.md) - Tam dokümantasyon
- GitHub Issues - Destek

## İpuçları

### Hızlı Test

Kısa bir ses kaydı (30-60 saniye) ile test edin.

### İlk Kullanım

İlk çalıştırmada modeller indirilir (~3GB). İnternet gerekli.

### Performans

RTX 3060 12GB ile:
- 1 saat kayıt ≈ 10-15 dakika işlem süresi
- CPU'da çok daha yavaş (10-20x)

### Maliyet

- Transkripsiyon: Ücretsiz (lokal)
- Diarization: Ücretsiz (lokal)
- Parser: ~$0.02/saat (Gemini)

## Sonraki Adımlar

- [x] Kurulum ✅
- [x] İlk transkripsiyon ✅
- [ ] PDF export dene
- [ ] Batch işleme (birden fazla dosya)
- [ ] Ayarları optimize et (model, compute_type)

---

**Başarılar!** 🎉

Sorularınız için: GitHub Issues
