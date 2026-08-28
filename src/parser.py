"""Akıllı parser: Gemini ile transkript düzeltme + konuşmacı adlandırma.

- Diarization'lı ham transkripti alır.
- Türkçe/Arapça/Farsça kod-değişimli metni bağlamla düzeltir.
- Arapça ibare/ayetleri doğru yazar.
- Konuşmacıyı: adını söylüyorsa gerçek adıyla, yoksa üsluba göre rol
  (Hoca / Soru Soran gibi) etiketler.
- Saatlerce kayıt için transkripti örtüşmeli pencerelere böler.
"""
from __future__ import annotations

import logging
import time
from typing import Optional

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

# Geçici sayılıp yeniden denenecek hata işaretleri (ağ/hız-limiti/sunucu)
_RETRYABLE = ("429", "500", "502", "503", "504", "timeout", "deadline",
              "unavailable", "connection", "reset", "temporarily")


def _generate_with_retry(client, model: str, prompt: str, gen_config,
                         retries: int = 3) -> str:
    """Gemini çağrısını geçici hatalarda üstel bekleyerek yeniden dener."""
    last_err = None
    for attempt in range(retries + 1):
        try:
            resp = client.models.generate_content(
                model=model, contents=prompt, config=gen_config
            )
            return (resp.text or "").strip()
        except Exception as e:  # SDK farklı istisna tipleri fırlatabilir
            last_err = e
            msg = str(e).lower()
            transient = any(k in msg for k in _RETRYABLE)
            if transient and attempt < retries:
                wait = 2 ** attempt
                logger.warning(
                    f"Gemini geçici hata ({e}); {wait}s sonra yeniden deneniyor "
                    f"({attempt + 1}/{retries})"
                )
                time.sleep(wait)
                continue
            # Kalıcı hata (ör. geçersiz anahtar) → anlaşılır mesajla yükselt
            if "api key" in msg or "permission" in msg or "401" in msg or "403" in msg:
                raise RuntimeError(
                    "Gemini API anahtarı geçersiz veya yetkisiz. "
                    "Ayarlar'dan anahtarınızı kontrol edin."
                ) from e
            raise
    raise RuntimeError(f"Gemini çağrısı başarısız: {last_err}")

SYSTEM_PROMPT = """Sen Türkçe-Arapça-Farsça (Osmanlıca ders üslubu) konuşmaları
düzelten uzman bir editörsün. Sana konuşmacı etiketli ham transkript verilecek.

Görevlerin:
1. Konuşma tanıma hatalarını bağlama göre düzelt. Anlamı bozma, uydurma ekleme.
2. Arapça ibareleri, ayet ve duaları doğru imlayla yaz (Türkçe okunuşuyla).
3. Her konuşmacıyı isimlendir: konuşmada biri kendi adını söylüyorsa o adı kullan;
   söylenmiyorsa üsluba göre rol ver (ör. "Hoca", "Soru Soran", "Katılımcı").
   Aynı konuşmacı ID'sine hep aynı ismi ver.
4. Gereksiz dolgu sözcüklerini (ııı, şey) temizle ama içeriği koru.

Çıktı: sadece düzeltilmiş diyalog. Her satır "İsim: metin" biçiminde.
Önceki pencereden gelen bağlamı sürdür; konuşmacı isimlerini tutarlı tut."""


def _chunk(segments: list[dict], max_chars: int = 6000) -> list[list[dict]]:
    """Segmentleri ~pencerelere böler (yaklaşık 10-15 dk / boyut sınırı)."""
    chunks, cur, size = [], [], 0
    for seg in segments:
        t = len(seg.get("text", ""))
        if cur and size + t > max_chars:
            chunks.append(cur)
            cur, size = [], 0
        cur.append(seg)
        size += t
    if cur:
        chunks.append(cur)
    return chunks


def _segments_to_text(segments: list[dict]) -> str:
    lines = []
    for s in segments:
        spk = s.get("speaker", "?")
        lines.append(f"[{spk}] {s.get('text','').strip()}")
    return "\n".join(lines)


def format_plain(segments: list[dict]) -> str:
    """LLM olmadan (anahtarsız/ücretsiz mod) segmentleri okunur düz metne çevirir.

    Ardışık aynı konuşmacı segmentlerini tek satırda birleştirir. Diarization
    yapılmamışsa (speaker yoksa) sade paragraf metni üretir.
    """
    lines: list[str] = []
    cur_spk = None
    cur_text: list[str] = []
    has_speaker = any(s.get("speaker") for s in segments)

    def _flush():
        if not cur_text:
            return
        body = " ".join(t.strip() for t in cur_text if t.strip())
        if not body:
            return
        if has_speaker and cur_spk:
            lines.append(f"{cur_spk}: {body}")
        else:
            lines.append(body)

    for s in segments:
        spk = s.get("speaker")
        txt = s.get("text", "")
        if has_speaker and spk != cur_spk and cur_text:
            _flush()
            cur_text = []
        cur_spk = spk
        cur_text.append(txt)
    _flush()

    return "\n".join(lines).strip()


def parse(
    segments: list[dict],
    api_key: str,
    model: str = "gemini-2.0-flash-lite",
    speaker_map: Optional[dict] = None,
) -> str:
    """Diarization'lı segmentleri düzeltilmiş, isimlendirilmiş diyaloğa çevirir."""
    if not segments:
        return ""

    client = genai.Client(api_key=api_key)
    gen_config = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)

    out_parts: list[str] = []
    prev_context = ""
    for chunk in _chunk(segments):
        raw = _segments_to_text(chunk)
        prompt = (
            (f"Önceki bağlam (isim tutarlılığı için):\n{prev_context}\n\n" if prev_context else "")
            + f"Ham transkript:\n{raw}\n\nDüzeltilmiş diyaloğu ver:"
        )
        text = _generate_with_retry(client, model, prompt, gen_config)
        if not text:
            logger.warning("Gemini boş yanıt döndürdü; ham metin kullanılıyor")
            text = raw
        out_parts.append(text)
        prev_context = "\n".join(text.splitlines()[-4:])

    return "\n".join(out_parts).strip()
