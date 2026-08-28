"""Katman B: ElevenLabs Scribe entegrasyonu.

En yüksek kalite transkripsiyon + dahili diarization.
~$0.40/saat maliyet, en düşük WER (Word Error Rate).
"""
from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

SCRIBE_API_URL = "https://api.elevenlabs.io/v1/speech-to-text"


class ScribeClient:
    """ElevenLabs Scribe API istemcisi."""
    
    def __init__(self, api_key: str):
        """
        Args:
            api_key: ElevenLabs API anahtarı
        """
        self.api_key = api_key
        self.headers = {
            "xi-api-key": api_key,
        }
        
    def _post_with_retry(self, files, data, retries: int = 3):
        """Scribe'a POST atar; geçici ağ/sunucu hatalarında yeniden dener.

        Kalıcı hatalarda (geçersiz anahtar, kota) API'nin döndürdüğü açıklamayı
        yüzeye çıkarır — böylece bağlantı sorunu ile anahtar sorunu ayırt edilir.
        """
        last_err = None
        for attempt in range(retries + 1):
            try:
                with httpx.Client(timeout=600.0) as client:
                    resp = client.post(
                        SCRIBE_API_URL, headers=self.headers, files=files, data=data
                    )
                # 4xx: kalıcı (yeniden denemenin anlamı yok) — net mesaj ver
                if resp.status_code in (401, 403):
                    raise RuntimeError(
                        "ElevenLabs API anahtarı geçersiz veya yetkisiz. "
                        "Ayarlar'dan anahtarınızı kontrol edin."
                    )
                if resp.status_code == 422:
                    raise RuntimeError(f"ElevenLabs istek hatası (422): {resp.text[:500]}")
                # 5xx / 429: geçici → yeniden dene
                if resp.status_code >= 500 or resp.status_code == 429:
                    raise httpx.HTTPStatusError(
                        f"Geçici sunucu hatası {resp.status_code}",
                        request=resp.request, response=resp,
                    )
                resp.raise_for_status()
                return resp
            except (httpx.TransportError, httpx.HTTPStatusError) as e:
                last_err = e
                if attempt < retries:
                    wait = 2 ** attempt
                    logger.warning(
                        f"Scribe geçici hata ({e}); {wait}s sonra yeniden ({attempt + 1}/{retries})"
                    )
                    # dosya akışını başa sar (yeniden gönderim için)
                    try:
                        files["file"][1].seek(0)
                    except Exception:
                        pass
                    time.sleep(wait)
                    continue
                logger.error(f"Scribe API hatası (kalıcı): {e}")
                raise RuntimeError(f"ElevenLabs Scribe bağlantı hatası: {e}") from e
        raise RuntimeError(f"ElevenLabs Scribe başarısız: {last_err}")

    def transcribe_with_diarization(
        self,
        audio_path: str | Path,
        language: Optional[str] = None,
        num_speakers: Optional[int] = None,
    ) -> dict:
        """
        ElevenLabs Scribe ile transkripsiyon + diarization.
        
        Args:
            audio_path: Ses dosyası yolu
            language: Dil kodu (ör. "tr", "ar") - None ise otomatik
            num_speakers: Beklenen konuşmacı sayısı (opsiyonel)
            
        Returns:
            {
                "language": str,
                "segments": [
                    {
                        "start": float,
                        "end": float,
                        "text": str,
                        "speaker": str,
                        "words": [...],
                    },
                    ...
                ]
            }
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Ses dosyası bulunamadı: {audio_path}")
        
        logger.info(f"ElevenLabs Scribe ile işleniyor: {audio_path.name}")
        
        # Dosyayı yükle
        with open(audio_path, "rb") as f:
            files = {"file": (audio_path.name, f, "audio/wav")}
            
            data = {"model_id": "scribe_v2", "diarize": "true"}
            if language:
                data["language_code"] = language
            if num_speakers:
                data["num_speakers"] = str(num_speakers)
                
            response = self._post_with_retry(files, data)

        result = response.json()
        
        # WhisperX formatına dönüştür (ElevenLabs 'words' listesinden segment üretir;
        # kelime seviyesinde speaker_id ve type="word"/"spacing" bilgisi döner)
        words = result.get("words", [])
        segments = []
        cur_speaker = None
        cur_words: list[dict] = []
        cur_text: list[str] = []

        def _flush():
            if not cur_words:
                return
            segments.append({
                "start": cur_words[0].get("start", 0.0),
                "end": cur_words[-1].get("end", 0.0),
                "text": "".join(cur_text).strip(),
                "speaker": cur_speaker or "UNKNOWN",
                "words": list(cur_words),
            })

        for w in words:
            if w.get("type") == "spacing":
                if cur_text:
                    cur_text.append(w.get("text", " "))
                continue
            spk = w.get("speaker_id", "UNKNOWN")
            if cur_speaker is not None and spk != cur_speaker:
                _flush()
                cur_words, cur_text = [], []
            cur_speaker = spk
            cur_words.append(w)
            cur_text.append(w.get("text", ""))
        _flush()

        # Bazı yanıtlar zaten segment/paragraph listesi döndürebilir (API sürümüne göre);
        # words boşsa düz metni tek segment olarak kullan.
        if not segments and result.get("text"):
            segments.append({
                "start": 0.0,
                "end": 0.0,
                "text": result["text"],
                "speaker": "UNKNOWN",
                "words": [],
            })

        return {
            "language": result.get("language_code", language or "tr"),
            "segments": segments,
        }


def transcribe_with_scribe(
    audio_path: str | Path,
    api_key: str,
    language: Optional[str] = None,
    num_speakers: Optional[int] = None,
) -> dict:
    """
    ElevenLabs Scribe ile transkripsiyon (kolay kullanım).
    
    Args:
        audio_path: Ses dosyası
        api_key: ElevenLabs API anahtarı
        language: Dil kodu (opsiyonel)
        num_speakers: Konuşmacı sayısı (opsiyonel)
        
    Returns:
        WhisperX formatında result dict
    """
    client = ScribeClient(api_key)
    return client.transcribe_with_diarization(
        audio_path,
        language=language,
        num_speakers=num_speakers,
    )
