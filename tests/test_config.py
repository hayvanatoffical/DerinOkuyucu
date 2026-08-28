"""config.py modülü testleri."""
import json
import tempfile
from pathlib import Path

import pytest

from src import config


def test_load_config_defaults():
    """Varsayılan config yükleme testi."""
    cfg = config.load_config()
    assert "hf_token" in cfg
    assert "gemini_api_key" in cfg
    assert cfg["tier"] in ["A", "B"]


def test_save_and_load_config(tmp_path, monkeypatch):
    """Config kaydetme ve yükleme testi."""
    # Geçici config dizini
    monkeypatch.setattr(config, "config_dir", lambda: tmp_path)
    
    test_cfg = {
        "hf_token": "test_hf_token",
        "gemini_api_key": "test_gemini_key",
    }
    
    config.save_config(test_cfg)
    loaded = config.load_config()
    
    assert loaded["hf_token"] == "test_hf_token"
    assert loaded["gemini_api_key"] == "test_gemini_key"


def test_get_key():
    """Tekil key alma testi."""
    value = config.get("tier")
    assert value in ["A", "B"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
