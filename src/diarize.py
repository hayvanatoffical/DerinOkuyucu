"""Konuşmacı ayrıştırma (pyannote 3.1) + kelime-konuşmacı hizalama.

WhisperX transkript sonucuna her segmente 'speaker' etiketi ekler.
HuggingFace token gerekir (BYOK).
"""
from __future__ import annotations

import logging
from typing import Optional

import torch
import whisperx

logger = logging.getLogger(__name__)

# whisperx 3.1.1 ve pyannote 3.1.1 ile uyumlu import
try:
    from whisperx.diarize import DiarizationPipeline, assign_word_speakers
except ImportError:
    try:
        # Alternatif import yolu
        from whisperx import DiarizationPipeline, assign_word_speakers  # type: ignore
    except ImportError:
        logger.warning("WhisperX diarization modülü bulunamadı")
        DiarizationPipeline = None
        assign_word_speakers = None


def diarize(
    wav_path: str,
    transcript_result: dict,
    hf_token: str,
    min_speakers: Optional[int] = None,
    max_speakers: Optional[int] = None,
    model_name: str = "pyannote/speaker-diarization-3.1",
) -> dict:
    """
    transcript_result['segments'] her birine 'speaker' atar.
    
    Args:
        wav_path: WAV ses dosyası yolu
        transcript_result: WhisperX transkript sonucu
        hf_token: HuggingFace access token
        min_speakers: Minimum konuşmacı sayısı
        max_speakers: Maximum konuşmacı sayısı
        
    Returns:
        Konuşmacı etiketli segments içeren dict
    """
    if DiarizationPipeline is None or assign_word_speakers is None:
        raise ImportError(
            "WhisperX diarization modülü yüklenemedi. "
            "whisperx ve pyannote.audio doğru kurulu mu kontrol edin."
        )
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Diarization başlıyor (device: {device})...")
    
    # Ses dosyasını yükle
    audio = whisperx.load_audio(wav_path)
    
    # Diarization pipeline (whisperx 3.8+: token= parametresi)
    try:
        pipe = DiarizationPipeline(
            model_name=model_name,
            token=hf_token,
            device=device,
        )
    except Exception as e:
        logger.error(f"DiarizationPipeline başlatma hatası: {e}")
        raise RuntimeError(
            f"Diarization pipeline başlatılamadı: {e}\n"
            "HuggingFace token'ınızı kontrol edin ve "
            "pyannote/speaker-diarization-3.1 modeline erişim izniniz olduğundan emin olun."
        ) from e

    # Konuşmacı ayrıştırma (numpy waveform veya dosya yolu)
    diarize_df = pipe(
        audio,
        min_speakers=min_speakers,
        max_speakers=max_speakers,
    )

    # Kelimelere konuşmacı ata (diarize_df önce, transcript sonra)
    result = assign_word_speakers(diarize_df, transcript_result)
    
    logger.info("Diarization tamamlandı")
    return result
