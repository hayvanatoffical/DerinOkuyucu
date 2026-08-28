"""Derin Okuyucu - Akıllı Transkripsiyon & Konuşmacı Ayrıştırma Sistemi."""

import importlib
import warnings

# pyannote torchcodec uyarısı: ses ffmpeg/whisperx ile önceden yüklenir (waveform
# olarak pyannote'a verilir), torchcodec kullanılmaz. Uyarı kozmetik — susturuyoruz.
# Mesaj çok satırlı (\n ile başlıyor) olduğundan modül bazlı filtre kullanıyoruz.
warnings.filterwarnings("ignore", category=UserWarning, module=r"pyannote\.audio\.core\.io")
warnings.filterwarnings("ignore", category=UserWarning, module=r"torchcodec.*")

__version__ = "1.0.0"
__author__ = "Derin Okuyucu Team"

# ffmpeg'i PATH'e ekle (diğer modüller import edilmeden ÖNCE)
from . import ffmpeg_setup  # noqa: F401

# NOT: transcribe/diarize/pipeline gibi ağır modüller (whisperx → pyannote →
# lightning → torchvision zinciri) burada EAGER import EDİLMEZ. Aksi halde sadece
# uygulamayı açmak bile onlarca saniye sürer. Bunun yerine tembel (lazy) yüklenir;
# böylece Gradio arayüzü anında açılır, ağır yığın yalnızca işlem başlayınca
# (ilerleme çubuğu arkasında) yüklenir.
_LAZY = {"audio", "config", "diarize", "parser", "pipeline", "transcribe",
         "scribe", "hardware", "pdf_export"}

__all__ = sorted(_LAZY)


def __getattr__(name: str):
    """Alt modülleri ilk erişimde yükler (PEP 562)."""
    if name in _LAZY:
        module = importlib.import_module(f"{__name__}.{name}")
        globals()[name] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
