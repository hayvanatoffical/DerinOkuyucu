"""audio.py modülü testleri."""
import tempfile
from pathlib import Path

import pytest

from src import audio


def test_extract_wav_basic():
    """Basit WAV çıkarma testi (mock - gerçek dosya gerekli)."""
    # Bu test gerçek bir mp4/mp3 dosyası ile çalıştırılmalı
    # Mock test için skip
    pytest.skip("Gerçek dosya gerekli")


def test_extract_wav_custom_output():
    """Özel çıktı yolu testi."""
    pytest.skip("Gerçek dosya gerekli")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
