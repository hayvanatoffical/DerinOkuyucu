# Derin Okuyucu — Akıllı Transkripsiyon & Konuşmacı Ayrıştırma Sistemi

## Amaç
Kullanıcının attığı video/ses kaydını, **çok konuşmacılı** ve **Türkçe + Arapça + Farsça
(Osmanlıca ders üslubu) kod-değişimli** konuşmayı, konuşmacıları karıştırmadan, hataya en
yakın doğrulukta metne çeviren profesyonel bir "akıllı parser" hattı.

## Hedef donanım
- GPU: NVIDIA RTX 3060 12GB
- CPU: AMD Ryzen 5 5600 (6c/12t)
- RAM: 16GB
- OS: Windows 11

## Tasarım ilkeleri
- **Hatasıza en yakın**: çift STT motoru + LLM hakem (ensemble reconciliation)
- **Minimum maliyet**: ağır iş lokal ve ücretsiz; sadece LLM düzeltme kuruşluk
- **Dosya seç → işle** arayüzü (Gradio, sürükle-bırak)
- Çıktı: düz metin varsayılan; talep üzerine PDF export

## Mimari (pipeline)
```
[0] Girdi: mp4/mkv/mp3/wav/m4a...
[1] ffmpeg     → 16kHz mono wav
[2] STT çift motor (lokal, bedava):
      Motor 1: faster-whisper large-v3  (int8_float16)
      Motor 2: Whisper large-v3-turbo
[3] pyannote 3.1 → konuşmacı ayrıştırma (diarization)
[4] Hizalama    → her kelimeye konuşmacı ata (word-level)
[5] LLM hakem/parser (Gemini 2.5 Flash-Lite):
      - iki hipotezi uzlaştır, hataları düzelt
      - Arapça/Farsça ibare & ayetleri doğru yaz
      - konuşmacı adı: söylüyorsa gerçek ad, yoksa rol (Hoca / Soru Soran)
      - soru/cevap ve dil etiketleme, temizleme
[6] Çıktı: düz metin (.txt); istenirse PDF export
```

## İki katman
| | Katman A — Ücretsiz/Lokal | Katman B — Yüksek Kalite |
|---|---|---|
| Transkript+Diarization | WhisperX large-v3 + pyannote 3.1 (lokal) | ElevenLabs Scribe (tek çağrı, en düşük WER) |
| LLM parser | Gemini 3.1 Flash-Lite | Gemini 3.1 Flash-Lite (kaliteli iş: 3.5 Flash) |
| Maliyet | ~0 | Scribe ~$0.40/saat + parser ~$0.02/saat |

## LLM parser model kararı (2026 fiyat/kalite)
- Varsayılan: gemini-3.1-flash-lite ($0.25/$1.50 per 1M) → 1 saat kayıt parser ≈ $0.02
- Maksimum kalite seçeneği: gemini-3.5-flash ($1.50/$9.00) ≈ $0.14/saat
- Parser METİN üzerinde çalışır (ham ses tekrar LLM'e verilmez) → ucuz ve bağlam dostu
- Saatlerce kayıt: transkript ~10-15 dk örtüşmeli pencerelere bölünerek işlenir

## Teknoloji yığını
- Python 3.11, PyTorch (CUDA 12.x)
- WhisperX (faster-whisper / CTranslate2 tabanlı, VAD + kelime hizalama)
- pyannote.audio 3.1 (HuggingFace token gerekir — ücretsiz)
- ffmpeg
- google-generativeai (Gemini) — parser LLM
- Gradio — arayüz
- reportlab / weasyprint — PDF export

## Yol haritası (fazlar)
1. Ortam kurulumu: Python venv, CUDA'lı PyTorch, ffmpeg, model indirme
2. Çekirdek: ses ayıklama + WhisperX transkripsiyon (tek motor) çalışsın
3. Diarization entegrasyonu + kelime-konuşmacı hizalama
4. Çift motor + LLM hakem/parser katmanı
5. Konuşmacı adlandırma + soru/cevap + dil etiketleme
6. Gradio arayüzü (dosya seç, ilerleme, sonuç)
7. PDF export
8. Test, kalibrasyon, kalite ayarı

## Anahtar yönetimi: BYOK (Bring Your Own Key)
- Anahtarlar KODA GÖMÜLMEZ. Kullanıcı arayüzdeki "Ayarlar" bölümüne kendi
  anahtarlarını yapıştırır; lokalde config dosyasında saklanır (ör. %APPDATA%).
- Gerekli anahtarlar:
  - HuggingFace token (pyannote diarization — ücretsiz)
  - Gemini API anahtarı (akıllı parser — ücretsiz kotalı)
- Fayda: anahtar kullanıcıda kalır, sızmaz; her kullanıcı kendi kotasını kullanır;
  .exe olarak dağıtılsa bile herkes kendi anahtarıyla çalışır.

## Dil/platform kararı
- Çekirdek: PYTHON (WhisperX, pyannote, PyTorch — ML ekosistemi burada; RTX 3060
  CUDA hızlanması tam çalışır). Rust ML/diarization tarafında olgun değil.
- Dağıtım: Windows'ta PyInstaller ile tek .exe → native uygulama hissi, Python
  kurulumu gerektirmeden çift tıkla çalışır. (Rust'a gerek yok.)
