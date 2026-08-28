"""PDF export modülü: Türkçe/Arapça/Farsça karakterleri destekler.

reportlab ile basit, temiz PDF çıktısı üretir. Arapça/Farsça metin, doğru
 görünmesi için arabic_reshaper (harf bağlama) ve python-bidi (sağdan-sola
 yön) ile önceşekillendirilir; aksi halde harfler ayrık ve ters sırada
 basılır.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

logger = logging.getLogger(__name__)

# Proje içi font klasörü (indirilmiş, sürüm kontrollü fontlar burada durur;
# sistem font arama gibi kararlı olmayan bir yola güvenmiyoruz).
_FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"

# (font_name, dosya_adı) eşleşmeleri: ilk bulunan kullanılır.
_LATIN_CANDIDATES = [("NotoSans", "NotoSans-Regular.ttf")]
_ARABIC_CANDIDATES = [("NotoNaskhArabic", "NotoNaskhArabic-Regular.ttf")]

# Proje fontları yoksa Windows sistem fontlarına düşülür (Arapça+Türkçe destekli,
# her Windows'ta mevcut). Windows dizini sabit kodlanmaz; ortamdan okunur
# (Windows her zaman C:'de olmayabilir).
import os as _os

_WIN_FONTS = Path(_os.environ.get("SystemRoot") or _os.environ.get("WINDIR") or r"C:\Windows") / "Fonts"
_WIN_LATIN_CANDIDATES = [
    ("WinArial", "arial.ttf"),
    ("WinSegoe", "segoeui.ttf"),
    ("WinTahoma", "tahoma.ttf"),
]
_WIN_ARABIC_CANDIDATES = [
    ("WinArialAr", "arial.ttf"),      # Arial'de Arapça glifleri var
    ("WinTahomaAr", "tahoma.ttf"),
    ("WinSegoeAr", "segoeui.ttf"),
]


def _register_first(candidates, base_dir: Path, current: str) -> str:
    """Aday listesinden ilk bulunan fontu kaydeder; yoksa 'current' döner."""
    for name, filename in candidates:
        path = base_dir / filename
        if path.exists():
            try:
                pdfmetrics.registerFont(TTFont(name, str(path)))
                return name
            except Exception as e:
                logger.warning(f"Font kaydedilemedi ({filename}): {e}")
    return current

_ARABIC_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    _HAS_ARABIC_SHAPING = True
except ImportError:
    _HAS_ARABIC_SHAPING = False
    logger.warning(
        "arabic_reshaper/python-bidi kurulu değil; Arapça/Farsça metin "
        "PDF'de harf bağlantısız ve ters sırada görünebilir. "
        "pip install arabic-reshaper python-bidi"
    )


def _register_fonts() -> tuple[str, str]:
    """Türkçe (Latin) ve Arapça/Farsça için ayrı fontları kaydeder.

    Returns:
        (latin_font_adi, arabic_font_adi) - fontlar bulunamazsa Helvetica'ya
        düşer (bu durumda Arapça karakterler basılamaz, sadece uyarı verilir).
    """
    # 1) Proje fontları (assets/fonts) — en iyi tipografi
    latin_font = _register_first(_LATIN_CANDIDATES, _FONTS_DIR, "Helvetica")
    arabic_font = _register_first(_ARABIC_CANDIDATES, _FONTS_DIR, latin_font)

    # 2) Proje fontları yoksa Windows sistem fontlarına düş
    if latin_font == "Helvetica":
        latin_font = _register_first(_WIN_LATIN_CANDIDATES, _WIN_FONTS, "Helvetica")
    if arabic_font == "Helvetica" or arabic_font == latin_font:
        win_ar = _register_first(_WIN_ARABIC_CANDIDATES, _WIN_FONTS, "Helvetica")
        if win_ar != "Helvetica":
            arabic_font = win_ar

    if latin_font == "Helvetica":
        logger.warning(
            "Uygun TTF font bulunamadı (ne assets/fonts ne Windows); "
            "Arapça/Farsça karakterler PDF'de eksik görünebilir."
        )
    return latin_font, arabic_font


def _shape_line(line: str) -> str:
    """Satır Arapça/Farsça karakter içeriyorsa harfleri bağlar ve BiDi uygular.

    Karışık (Türkçe+Arapça) satırlarda da python-bidi Latin parçaları doğru
    yönde bırakır; sadece Arapça parçalar RTL olarak düzenlenir.
    """
    if not _HAS_ARABIC_SHAPING or not _ARABIC_RE.search(line):
        return line
    reshaped = arabic_reshaper.reshape(line)
    return get_display(reshaped)


def export_to_pdf(
    text: str,
    output_path: str | Path,
    title: str = "Transkripsiyon",
    metadata: dict | None = None,
) -> str:
    """
    Transkripti PDF'e çevirir.
    
    Args:
        text: Düzeltilmiş transkript metni
        output_path: PDF çıktı yolu
        title: Döküman başlığı
        metadata: Ek bilgiler (language, duration vb.)
        
    Returns:
        Oluşturulan PDF dosya yolu
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Font kaydı
    latin_font, arabic_font = _register_fonts()
    
    # PDF oluştur
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
        title=title,
        author="Derin Okuyucu",
    )
    
    # Stiller
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontName=latin_font,
        fontSize=18,
        textColor="#1a1a1a",
        spaceAfter=12,
        alignment=1,  # Ortala
    )
    
    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontName=latin_font,
        fontSize=11,
        leading=16,
        textColor="#2a2a2a",
        spaceAfter=8,
    )

    arabic_body_style = ParagraphStyle(
        "ArabicBody",
        parent=body_style,
        fontName=arabic_font,
    )
    
    meta_style = ParagraphStyle(
        "MetaData",
        parent=styles["Normal"],
        fontName=latin_font,
        fontSize=9,
        textColor="#666666",
        spaceAfter=6,
    )
    
    # İçerik
    story = []
    
    # Başlık
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 0.3*cm))
    
    # Metadata
    if metadata:
        meta_lines = []
        if "language" in metadata:
            meta_lines.append(f"<b>Dil:</b> {metadata['language'].upper()}")
        if "duration" in metadata and metadata["duration"]:
            mins = int(metadata["duration"] // 60)
            secs = int(metadata["duration"] % 60)
            meta_lines.append(f"<b>Süre:</b> {mins:02d}:{secs:02d}")
        meta_lines.append(f"<b>Tarih:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}")
        
        for line in meta_lines:
            story.append(Paragraph(line, meta_style))
    
    story.append(Spacer(1, 0.5*cm))
    story.append(PageBreak())
    
    # Ana metin - her satırı paragraf olarak ekle
    lines = text.strip().split("\n")
    for line in lines:
        if line.strip():
            shaped = _shape_line(line)
            # HTML escape için basit temizlik
            shaped = shaped.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            style = arabic_body_style if _ARABIC_RE.search(line) else body_style
            story.append(Paragraph(shaped, style))
        else:
            story.append(Spacer(1, 0.2*cm))
    
    # PDF'i oluştur
    try:
        doc.build(story)
        logger.info(f"PDF oluşturuldu: {output_path}")
        return str(output_path)
    except Exception as e:
        logger.error(f"PDF oluşturma hatası: {e}", exc_info=True)
        raise RuntimeError(f"PDF oluşturulamadı: {e}")
