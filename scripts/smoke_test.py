"""Uçtan uca duman testi (API/kurulum doğrulama).

Anahtar gerektirmeyen kısımları gerçekten çalıştırır:
  - Tüm modüllerin import edilmesi
  - torch CUDA durumu
  - WhisperX API'sinin sentetik sesle çalışması (tiny model)
  - DiarizationPipeline & assign_word_speakers imza/erişim kontrolü
  - parser._chunk / pdf_export font kaydı gibi saf fonksiyonlar

Çalıştır:  venv\\Scripts\\python.exe scripts\\smoke_test.py
"""
from __future__ import annotations

import inspect
import subprocess
import sys
import tempfile
from pathlib import Path

# Windows konsolu (cp1254) emoji/Unicode basabilsin diye UTF-8'e geç
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OK = "✅"
NO = "❌"


def line(msg):
    print(msg, flush=True)


def make_test_wav() -> str:
    """ffmpeg ile 3 sn'lik konuşma-benzeri sesli WAV üret."""
    out = Path(tempfile.gettempdir()) / "derinokuyucu_smoke.wav"
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi", "-i",
        "sine=frequency=200:duration=3", "-ac", "1", "-ar", "16000",
        str(out),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return str(out)


def main():
    fails = 0

    # 1) importlar
    try:
        from src import audio, config, diarize, parser, pdf_export, pipeline, scribe, transcribe
        line(f"{OK} Tüm modüller import edildi")
    except Exception as e:
        line(f"{NO} import hatası: {e}")
        return 1

    # 2) torch CUDA
    import torch
    cuda = torch.cuda.is_available()
    line(f"{OK if cuda else NO} torch {torch.__version__} | CUDA: {cuda}")
    if not cuda:
        fails += 1

    # 3) DiarizationPipeline imza kontrolü
    try:
        sig = inspect.signature(diarize.DiarizationPipeline.__init__)
        params = list(sig.parameters)
        line(f"{OK} DiarizationPipeline bulundu, parametreler: {params}")
        assert callable(diarize.assign_word_speakers)
    except Exception as e:
        line(f"{NO} DiarizationPipeline sorunu: {e}")
        fails += 1

    # 4) parser saf fonksiyon
    try:
        segs = [{"text": "a" * 100, "speaker": "S1"} for _ in range(200)]
        chunks = parser._chunk(segs, max_chars=6000)
        assert len(chunks) > 1
        line(f"{OK} parser._chunk çalışıyor ({len(chunks)} pencere)")
    except Exception as e:
        line(f"{NO} parser._chunk hatası: {e}")
        fails += 1

    # 5) pdf_export font kaydı + küçük PDF
    try:
        latin, arabic = pdf_export._register_fonts()
        out_pdf = Path(tempfile.gettempdir()) / "derinokuyucu_smoke.pdf"
        pdf_export.export_to_pdf(
            "Hoca: Bismillah. Elhamdülillah.\nالسلام عليكم\nSoru Soran: Teşekkürler.",
            out_pdf, title="Test",
        )
        line(f"{OK} PDF üretildi (latin={latin}, arabic={arabic}) → {out_pdf}")
    except Exception as e:
        line(f"{NO} pdf_export hatası: {e}")
        fails += 1

    # 6) WhisperX gerçek API (tiny model, sentetik ses)
    try:
        wav = make_test_wav()
        line("… WhisperX tiny modeli indiriliyor/çalıştırılıyor (ilk sefer yavaş)")
        res = transcribe.transcribe(wav, model_name="tiny", language="tr")
        line(f"{OK} WhisperX çalıştı: {len(res['segments'])} segment, dil={res['language']}")
    except Exception as e:
        line(f"{NO} WhisperX API hatası: {e}")
        fails += 1

    line("")
    line(f"{'TÜM TESTLER GEÇTİ ' + OK if fails == 0 else str(fails) + ' TEST BAŞARISIZ ' + NO}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
