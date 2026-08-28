# DEVİR PROMPTU — Derin Okuyucu Transkripsiyon Sistemi

Aşağıdaki metni yeni yapay zekaya olduğu gibi ver.

---

## ROL VE GÖREV
Sen Windows üzerinde çalışan profesyonel bir Python geliştiricisisin. Yarım kalmış
bir projeyi devralıyorsun: video/ses kayıtlarını **çok konuşmacılı** ve
**Türkçe + Arapça + Farsça (Osmanlıca ders üslubu, kod-değişimli)** konuşmayı,
konuşmacıları karıştırmadan, hataya en yakın doğrulukta metne çeviren "akıllı
parser" sistemi. Kullanıcı bir dosya seçer → sistem transkript üretir.

## PROJE KONUMU
`D:\All_Projects\mp3&mp4_Derinokuyucu`
- `venv\` — Python 3.12 sanal ortamı (python: `venv\Scripts\python.exe`)
- `src\` — kaynak kod
- `input\ output\ models\ config\` — çalışma klasörleri
- `PLAN.md` — tam mimari ve kararlar (MUTLAKA OKU)

## DONANIM
NVIDIA RTX 3060 12GB · Ryzen 5 5600 · 16GB RAM · Windows 11 · CUDA sürücü 595.97
ffmpeg kurulu (winget, Gyan.FFmpeg).

## MİMARİ (pipeline)
```
Girdi (mp4/mp3/wav...) → ffmpeg 16kHz mono wav → WhisperX large-v3 (transkript+kelime
hizalama) → pyannote diarization (konuşmacı ayır) → Gemini akıllı parser (hata düzelt,
Arapça/Farsça ibare düzelt, konuşmacı isimlendir, soru/cevap etiketle) → düz metin çıktı
(istenirse PDF export)
```

## KARARLAR (kesinleşmiş)
- Dil/platform: PYTHON çekirdek (Rust DEĞİL — ML ekosistemi Python'da). Dağıtım için
  ileride PyInstaller ile .exe.
- İki katman:
  - Katman A (ücretsiz/lokal): WhisperX large-v3 + pyannote + Gemini 3.1 Flash-Lite parser
  - Katman B (yüksek kalite): ElevenLabs Scribe (~$0.40/saat, en düşük WER, dahili
    diarization) + Gemini parser. HENÜZ KODLANMADI.
- Akıllı parser LLM: **gemini-3.1-flash-lite** (saati ~$0.02). Kaliteli iş için
  gemini-3.5-flash seçeneği.
- Parser METİN üzerinde çalışır (ham sesi tekrar LLM'e verme). Saatlerce kayıt için
  transkript ~10-15 dk örtüşmeli pencerelere bölünür (parser.py'de _chunk).
- BYOK: anahtarlar koda GÖMÜLMEZ; kullanıcı arayüzden girer, %APPDATA%\DerinOkuyucu\
  config.json'da saklanır. Gerekli anahtarlar: HuggingFace token (pyannote), Gemini API
  anahtarı, (Katman B için) ElevenLabs API anahtarı.
- Konuşmacı isimlendirme: kişi adını söylüyorsa gerçek adı, yoksa üsluba göre rol
  ("Hoca", "Soru Soran"). LLM parser bunu yapar.
- Arayüz: Gradio (dosya seç/sürükle-bırak, ilerleme, sonuç). HENÜZ KODLANMADI.
- Çıktı: düz metin varsayılan; kullanıcı isterse PDF export (reportlab). HENÜZ KODLANMADI.

## KURULU PAKETLER (venv içinde)
torch 2.8.0 (!! ŞU AN CPU — DÜZELTİLECEK), whisperx 3.8.6, faster-whisper 1.2.1,
pyannote.audio 4.0.7, ctranslate2 4.8.1, av 13.1.0 (pinned wheel), google-generativeai,
gradio, reportlab, soundfile, numpy 2.5.0.

## !!! İLK YAPILACAK: torch'u CUDA'ya geri al
Kurulum sırasında pyannote-audio 4.0.7, torch'u `2.8.0+cpu` sürümüne düşürdü → GPU
çalışmıyor. Şu komutla CUDA sürümünü geri kur (torch 2.8.0 için cu124/cu126/cu128):
```
venv\Scripts\python.exe -m pip install --force-reinstall torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu124
```
Sonra doğrula:
```
venv\Scripts\python.exe -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```
`True` görmelisin. (Not: av'ı kaynaktan derlemeye çalışırsa MSVC ister; her zaman
`--only-binary=av` veya pinli `av==13.1.0` kullan. MSVC KURMA.)

## YAZILMIŞ KOD (src/)
- `config.py` — BYOK config (load/save, %APPDATA%). TAMAM.
- `audio.py` — `extract_wav()` ffmpeg ile 16kHz mono wav. TAMAM.
- `transcribe.py` — `transcribe()` WhisperX large-v3 + hizalama. TEST EDİLMEDİ.
- `diarize.py` — `diarize()` pyannote + assign_word_speakers. NOT: pyannote 4.0.7 ve
  whisperx 3.8.6 için DiarizationPipeline API'sini DOĞRULA (import yolu değişmiş olabilir;
  whisperx.diarize veya pyannote.audio.Pipeline). TEST EDİLMEDİ.
- `parser.py` — `parse()` Gemini ile düzeltme + isimlendirme + pencere bölme. TEST EDİLMEDİ.

## KALAN İŞLER (sırayla)
1. torch CUDA düzeltmesi (yukarıda) + `import whisperx`, `import pyannote.audio` çalışıyor mu doğrula.
2. transcribe.py'yi gerçek kısa bir ses dosyasıyla test et (WhisperX API'si 3.8.6'da
   değişmiş olabilir — load_model/transcribe imzasını doğrula).
3. diarize.py'yi pyannote 4.0.7 API'siyle uyumlu hale getir ve test et (HF token gerekir;
   kullanıcının pyannote/speaker-diarization-3.1 modeline HF'de "Agree" vermesi lazım).
4. Ana orkestrasyon: `src/pipeline.py` yaz — audio→transcribe→diarize→parser→çıktı zinciri.
5. Gradio arayüzü `src/app.py`: dosya seç, Ayarlar sekmesinde BYOK anahtar girişi,
   ilerleme çubuğu, sonuç metni, "PDF indir" butonu.
6. PDF export (reportlab) — Türkçe/Arapça karakter desteğine dikkat (uygun font göm).
7. (Opsiyonel) Katman B: ElevenLabs Scribe entegrasyonu `src/scribe.py`.
8. PyInstaller ile .exe paketleme.

## ÇALIŞTIRMA
```
cd "D:\All_Projects\mp3&mp4_Derinokuyucu"
venv\Scripts\python.exe src\app.py   # (app.py yazıldığında)
```

## ÖNEMLİ NOTLAR
- Windows'ta av/PyAV kaynaktan derlenmesin — pinli wheel kullan.
- Türkçe konuş, kullanıcı Türkçe iletişim kuruyor.
- "Hatasız" mümkün değil ama çift kaynak + LLM düzeltme ile pratikte çok yükseğe çıkar;
  kullanıcıya dürüst ol.
- Kod stili: mevcut modüllerin sade, tip-ipuçlu, Türkçe yorumlu üslubunu koru.
