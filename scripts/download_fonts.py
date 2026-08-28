"""PDF export için Noto fontlarını indirir.

Kullanım:
    python scripts/download_fonts.py
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "assets" / "fonts"

# Google Fonts GitHub — sabit sürüm, güvenilir kaynak
FONT_URLS = {
    "NotoSans-Regular.ttf": (
        "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/"
        "NotoSans/NotoSans-Regular.ttf"
    ),
    "NotoNaskhArabic-Regular.ttf": (
        "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/"
        "NotoNaskhArabic/NotoNaskhArabic-Regular.ttf"
    ),
}


def download_fonts() -> int:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    ok = True

    for filename, url in FONT_URLS.items():
        dest = FONTS_DIR / filename
        if dest.exists() and dest.stat().st_size > 1000:
            print(f"  [atlandi] {filename} zaten mevcut")
            continue
        print(f"  [indiriliyor] {filename}...")
        try:
            urllib.request.urlretrieve(url, dest)
            print(f"  [tamam] {dest}")
        except Exception as e:
            print(f"  [HATA] {filename}: {e}")
            ok = False

    return 0 if ok else 1


if __name__ == "__main__":
    print("Derin Okuyucu — Font Indirme")
    print("=" * 40)
    sys.exit(download_fonts())
