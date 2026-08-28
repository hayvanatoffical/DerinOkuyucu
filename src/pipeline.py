"""Ana orkestrasyon modülü: tüm pipeline adımlarını birleştirir.

Girdi dosyası → ses ayıklama → transkripsiyon → diarization → akıllı parser → çıktı
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional, Callable

from . import audio
from . import config
from . import parser

# NOT: transcribe/diarize/scribe modülleri ağır ML yığınını (whisperx → pyannote →
# lightning → torchvision) çeker. Bunları modül tepesinde DEĞİL, process() içinde
# gerçekten kullanılacakları anda import ediyoruz. Böylece pipeline'ı import etmek
# (uygulama açılışı) hızlı kalır; ağır yükleme işlem başlayınca yapılır.

logger = logging.getLogger(__name__)


class Pipeline:
    """Ana transkripsiyon pipeline'ı."""
    
    def __init__(
        self,
        cfg: Optional[dict] = None,
        progress_callback: Optional[Callable[[str, float], None]] = None,
    ):
        """
        Args:
            cfg: Config dict (yoksa config.py'den yükler)
            progress_callback: (mesaj, ilerleme_0_1) -> None callback
        """
        self.cfg = cfg or config.load_config()
        self.progress_callback = progress_callback or (lambda msg, prog: None)
        
    def _progress(self, msg: str, progress: float) -> None:
        """İlerleme bildirir."""
        logger.info(f"[{progress:.0%}] {msg}")
        self.progress_callback(msg, progress)
        
    def process(
        self,
        input_file: str | Path,
        output_path: Optional[str | Path] = None,
        min_speakers: Optional[int] = None,
        max_speakers: Optional[int] = None,
    ) -> dict:
        """
        Tam pipeline'ı çalıştırır.
        
        Args:
            input_file: Video/ses dosyası
            output_path: Çıktı .txt yolu (yoksa otomatik)
            min_speakers: Minimum konuşmacı sayısı (diarization)
            max_speakers: Maximum konuşmacı sayısı (diarization)
            
        Returns:
            {
                "transcript": str,  # Düzeltilmiş son metin
                "output_path": str,  # Kaydedilen dosya yolu
                "language": str,     # Algılanan dil
                "duration": float,   # Saniye
            }
        """
        input_file = Path(input_file)
        if not input_file.exists():
            raise FileNotFoundError(f"Girdi dosyası bulunamadı: {input_file}")

        # Otomatik çıktı yolu
        if output_path is None:
            output_path = input_file.with_suffix(".txt")
        output_path = Path(output_path)

        # pyannote/scribe int bekler; Gradio Number float döndürebilir
        min_speakers = int(min_speakers) if min_speakers else None
        max_speakers = int(max_speakers) if max_speakers else None

        wav_path = None
        try:
            # Adım 1: Ses ayıklama (16kHz mono WAV)
            self._progress("Ses ayıklanıyor...", 0.1)
            wav_path = audio.extract_wav(input_file)
            
            # Adım 2: Transkripsiyon
            tier = self.cfg.get("tier", "A")
            if tier == "B":
                from . import scribe  # ağır import: sadece gerektiğinde
                self._progress("Transkripsiyon yapılıyor (ElevenLabs Scribe)...", 0.2)
                elevenlabs_key = self.cfg.get("elevenlabs_api_key", "")
                if not elevenlabs_key:
                    raise ValueError(
                        "ElevenLabs API anahtarı bulunamadı. "
                        "Katman B için ayarlardan anahtarınızı girin."
                    )
                num_speakers = max_speakers or min_speakers
                result = scribe.transcribe_with_scribe(
                    wav_path,
                    api_key=elevenlabs_key,
                    language=self.cfg.get("language"),
                    num_speakers=num_speakers,
                )
                detected_lang = result["language"]
                segments = result["segments"]
            else:
                from . import transcribe  # ağır import: sadece gerektiğinde
                from . import hardware
                # Donanıma göre cihaz/model/compute'u çöz (sabit kod yok)
                device, model_name, compute_type = hardware.resolve(
                    self.cfg.get("whisper_model", "auto"),
                    self.cfg.get("compute_type", "auto"),
                )
                self._progress(
                    f"Transkripsiyon yapılıyor (WhisperX, {device}/{compute_type})...", 0.2
                )
                result = transcribe.transcribe(
                    wav_path,
                    model_name=model_name,
                    compute_type=compute_type,
                    language=self.cfg.get("language"),
                )
                detected_lang = result["language"]
                segments = result["segments"]

                # Adım 3: Konuşmacı ayrıştırma (pyannote) — opsiyonel.
                # HF token yoksa (anahtarsız/ücretsiz mod) atlanır; transkript
                # tek konuşmacı gibi çıkar. Token varsa konuşmacılar ayrılır.
                hf_token = self.cfg.get("hf_token", "")
                if hf_token:
                    from . import diarize  # ağır import: sadece gerektiğinde
                    self._progress("Konuşmacı ayrıştırma yapılıyor...", 0.5)
                    try:
                        result = diarize.diarize(
                            wav_path,
                            result,
                            hf_token,
                            min_speakers=min_speakers,
                            max_speakers=max_speakers,
                            model_name=self.cfg.get(
                                "diarization_model", "pyannote/speaker-diarization-3.1"
                            ),
                        )
                        segments = result["segments"]
                    except Exception as e:
                        logger.warning(
                            f"Diarization atlandı (hata: {e}). "
                            "Transkript konuşmacı ayrımı olmadan devam ediyor."
                        )
                else:
                    logger.info(
                        "HF token yok — konuşmacı ayrıştırma atlandı (ücretsiz mod)."
                    )
            
            # Adım 4: Akıllı parser (Gemini) — opsiyonel.
            # Gemini anahtarı yoksa (anahtarsız/ücretsiz mod) LLM düzeltmesi
            # atlanır; ham transkript okunur düz metne çevrilir.
            gemini_key = self.cfg.get("gemini_api_key", "")
            if gemini_key:
                self._progress("Akıllı düzeltme yapılıyor (LLM)...", 0.7)
                llm_model = self.cfg.get("llm_model", "gemini-2.0-flash-lite")
                try:
                    final_text = parser.parse(
                        segments,
                        api_key=gemini_key,
                        model=llm_model,
                    )
                except Exception as e:
                    logger.warning(
                        f"LLM düzeltmesi atlandı (hata: {e}). Ham transkript veriliyor."
                    )
                    final_text = parser.format_plain(segments)
            else:
                self._progress("Ham transkript hazırlanıyor (ücretsiz mod)...", 0.7)
                logger.info("Gemini anahtarı yok — LLM düzeltmesi atlandı (ücretsiz mod).")
                final_text = parser.format_plain(segments)
            
            # Adım 5: Çıktıyı kaydet
            self._progress("Sonuçlar kaydediliyor...", 0.9)
            output_path.write_text(final_text, encoding="utf-8")

            self._progress("Tamamlandı!", 1.0)

            # Süre: segmentlerin en büyük 'end' değeri (ffprobe gerektirmez)
            duration = 0.0
            for s in segments:
                end = s.get("end")
                if isinstance(end, (int, float)) and end > duration:
                    duration = float(end)

            return {
                "transcript": final_text,
                "output_path": str(output_path),
                "language": detected_lang,
                "duration": duration,
            }

        except Exception as e:
            logger.error(f"Pipeline hatası: {e}", exc_info=True)
            raise
        finally:
            # Geçici WAV'ı her durumda temizle (hata olsa da sızmasın)
            if wav_path:
                Path(wav_path).unlink(missing_ok=True)


def process_file(
    input_file: str | Path,
    output_path: Optional[str | Path] = None,
    progress_callback: Optional[Callable[[str, float], None]] = None,
    **kwargs,
) -> dict:
    """
    Kolay kullanım için tek fonksiyon.
    
    Args:
        input_file: Video/ses dosyası
        output_path: Çıktı .txt yolu
        progress_callback: İlerleme callback fonksiyonu
        **kwargs: Pipeline ek parametreleri
        
    Returns:
        Pipeline sonuç dict'i
    """
    pipeline = Pipeline(progress_callback=progress_callback)
    return pipeline.process(input_file, output_path, **kwargs)
