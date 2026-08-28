"""pdf_export.py modülü testleri."""
import tempfile
from pathlib import Path

import pytest

from src import pdf_export


def test_export_to_pdf_basic():
    """Temel PDF oluşturma testi."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "test.pdf"
        result = pdf_export.export_to_pdf(
            "Hoca: Merhaba dünya\nKatılımcı: السلام عليكم",
            out,
            title="Test",
        )
        assert Path(result).exists()
        assert Path(result).stat().st_size > 500


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
