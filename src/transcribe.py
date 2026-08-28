"""WhisperX ile transkripsiyon + kelime-zaman hizalama.

Katman A: tek motor (large-v3).
Katman B: çift motor (large-v3 + large-v3-turbo) — parser.py'de uzlaştırılır.
"""
from __future__ import annotations

import gc
import logging
from typing import Optional

import torch
import whisperx

logger = logging.getLogger(__name__)


def _device() -> str:
    return "cuda" if torch.cuda.is_available() else "cpu"


def transcribe(
    wav_path: str,
    model_name: str = "large-v3",
    compute_type: str = "int8",
    language: Optional[str] = None,
    batch_size: int = 8,
) -> dict:
    """
    Tek motorla transkript + hizalama. Segment listesi döner (kelime zamanlı).
    
    Args:
        wav_path: WAV ses dosyası yolu
        model_name: Whisper model adı (large-v3, medium, vb.)
        compute_type: Hesaplama tipi (int8_float16, int8)
        language: Dil kodu (None = otomatik algıla)
        batch_size: Batch boyutu
        
    Returns:
        {
            "language": str,
            "segments": [{"start": float, "end": float, "text": str, "words": [...]}]
        }
    """
    device = _device()
    if device == "cpu":
        compute_type = "int8"
        logger.info("CPU modunda çalışılıyor (int8)")
    else:
        logger.info(f"GPU modunda çalışılıyor ({compute_type})")

    logger.info(f"WhisperX model yükleniyor: {model_name} ({compute_type})")
    model = _load_with_fallback(model_name, device, compute_type, language)
    
    logger.info("Ses dosyası yükleniyor...")
    audio = whisperx.load_audio(wav_path)
    
    logger.info("Transkripsiyon başlıyor...")
    result = model.transcribe(audio, batch_size=batch_size)
    detected_lang = result.get("language", language)
    logger.info(f"Algılanan dil: {detected_lang}")

    # Kelime seviyesi hizalama (konuşmacı ataması için gerekli)
    try:
        logger.info("Kelime hizalama modeli yükleniyor...")
        align_model, metadata = whisperx.load_align_model(
            language_code=detected_lang, device=device
        )
        logger.info("Kelime hizalama yapılıyor...")
        result = whisperx.align(
            result["segments"], align_model, metadata, audio, device,
            return_char_alignments=False,
        )
        del align_model
        logger.info("Hizalama tamamlandı")
    except Exception as e:
        # Bazı diller için hizalama modeli olmayabilir; segment zamanıyla devam
        logger.warning(f"Hizalama yapılamadı: {e}")
        logger.warning("Segment zamanlarıyla devam ediliyor")

    _free(model)
    logger.info("Transkripsiyon tamamlandı")
    return {"language": detected_lang, "segments": result["segments"]}


def _load_with_fallback(model_name: str, device: str, compute_type: str, language):
    """Modeli yükler; bellek/tip hatası olursa giderek hafifleyen ayarlara düşer.

    Düşük RAM'de "mkl_malloc: failed to allocate memory" gibi hatalar olabilir.
    Bu durumda daha hafif compute_type ile yeniden denenir; kullanıcı hata almaz.
    """
    if device == "cuda":
        # En kaliteliden en hafife: seçilen ayar → int8 → (son çare) CPU int8
        attempts = [(device, compute_type)]
        if compute_type != "int8":
            attempts.append((device, "int8"))
        attempts.append(("cpu", "int8"))
    else:
        attempts = [("cpu", "int8")]

    last_err = None
    for dev, ct in attempts:
        try:
            model = whisperx.load_model(
                model_name, dev, compute_type=ct, language=language
            )
            if (dev, ct) != (device, compute_type):
                logger.warning(
                    f"'{compute_type}' yüklenemedi; '{ct}' ({dev}) ile devam ediliyor "
                    "(bellek yetersizliği güvenlik düşüşü)."
                )
            return model
        except RuntimeError as e:
            last_err = e
            msg = str(e).lower()
            if "malloc" in msg or "alloc" in msg or "memory" in msg or "cuda" in msg:
                logger.warning(f"Model yükleme hatası ({dev}/{ct}): {e} — hafif ayara düşülüyor")
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                continue
            raise
    raise RuntimeError(
        f"WhisperX modeli hiçbir ayarla yüklenemedi. Son hata: {last_err}\n"
        "Öneri: Diğer programları kapatıp RAM boşaltın veya sanal bellek (pagefile) artırın."
    )


def _free(model) -> None:
    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
