"""BYOK (Bring Your Own Key) config yönetimi.

Anahtarlar koda gömülmez; kullanıcının %APPDATA%\\DerinOkuyucu\\config.json
dosyasında saklanır. Arayüzdeki 'Ayarlar' bölümünden girilir/güncellenir.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv

APP_NAME = "DerinOkuyucu"

DEFAULTS = {
    "hf_token": "",           # HuggingFace token (pyannote diarization)
    "gemini_api_key": "",     # Gemini API anahtarı (akıllı parser)
    "elevenlabs_api_key": "", # ElevenLabs API (Katman B)
    "llm_provider": "gemini", # gemini | claude
    "llm_model": "gemini-2.0-flash-lite",  # en iyi fiyat/kalite
    "tier": "A",              # A = Standart (ücretsiz), B = Pro (maksimum)
    "whisper_model": "large-v3",  # en yüksek doğruluk; "auto" da olabilir
    # "auto": hardware.py donanıma göre seçer (GPU+bol bellek→float16, aksi→int8).
    # Böylece hedef makineye göre kendini ayarlar; sabit kodlanmaz.
    "compute_type": "auto",
    "language": None,          # None = otomatik algıla
    "diarization_model": "pyannote/speaker-diarization-3.1",
}


def _load_dotenv() -> None:
    """Proje kökündeki .env dosyasını yükle (varsa)."""
    root = Path(__file__).resolve().parent.parent
    env_path = root / ".env"
    if env_path.exists():
        load_dotenv(env_path)


def config_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    d = Path(base) / APP_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def config_path() -> Path:
    return config_dir() / "config.json"


def load_config() -> dict:
    _load_dotenv()
    path = config_path()
    cfg = dict(DEFAULTS)
    if path.exists():
        try:
            cfg.update(json.loads(path.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError):
            pass
    # .env değerleri config.json'daki boş alanları doldurur
    env_map = {
        "HF_TOKEN": "hf_token",
        "GEMINI_API_KEY": "gemini_api_key",
        "ELEVENLABS_API_KEY": "elevenlabs_api_key",
    }
    for env_key, cfg_key in env_map.items():
        if not cfg.get(cfg_key) and os.environ.get(env_key):
            cfg[cfg_key] = os.environ[env_key]
    return cfg


def save_config(cfg: dict) -> None:
    merged = load_config()
    merged.update(cfg)
    config_path().write_text(
        json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def get(key: str):
    return load_config().get(key, DEFAULTS.get(key))
