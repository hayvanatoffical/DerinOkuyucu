"""ffmpeg'i otomatik bulup PATH'e ekler.

Windows'ta winget ile kurulan ffmpeg bazen mevcut sürecin PATH'inde görünmez
(shell yeniden başlatılması gerekir). Bu modül paket import edilirken çalışır:
ffmpeg.exe'yi olası konumlarda arar ve bulursa dizinini PATH'in başına ekler.
Böylece hem bizim subprocess çağrılarımız hem de whisperx.load_audio çalışır.
"""
from __future__ import annotations

import logging
import os
import shutil
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def _app_root() -> Path:
    """Uygulama kök dizini (PyInstaller .exe veya normal çalıştırma)."""
    if getattr(sys, "frozen", False):
        # PyInstaller: exe'nin bulunduğu klasör
        return Path(sys.executable).resolve().parent
    # Normal: proje kökü (src'nin bir üstü)
    return Path(__file__).resolve().parent.parent


def _candidate_dirs() -> list[Path]:
    dirs: list[Path] = []

    # 1) Uygulamayla BİRLİKTE gelen ffmpeg (dağıtım senaryosu) — en taşınabilir
    root = _app_root()
    for sub in ("", "ffmpeg", "ffmpeg/bin", "bin"):
        dirs.append(root / sub if sub else root)

    # 2) Windows: winget shim linkleri ve paket binleri
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        dirs.append(Path(local) / "Microsoft" / "WinGet" / "Links")
        pkgs = Path(local) / "Microsoft" / "WinGet" / "Packages"
        if pkgs.exists():
            dirs.extend(p.parent for p in pkgs.glob("Gyan.FFmpeg*/**/ffmpeg.exe"))

    # 3) Yaygın manuel kurulum yerleri (ortamdan sürücü harfi alınır, sabit değil)
    sysdrive = os.environ.get("SystemDrive", "C:")
    dirs += [
        Path(f"{sysdrive}\\ffmpeg\\bin"),
        Path(os.environ.get("ProgramFiles", f"{sysdrive}\\Program Files")) / "ffmpeg" / "bin",
    ]
    return dirs


def ensure_ffmpeg() -> str | None:
    """ffmpeg PATH'te değilse bulup ekler. ffmpeg.exe yolunu döner (veya None)."""
    found = shutil.which("ffmpeg")
    if found:
        return found

    for d in _candidate_dirs():
        exe = d / "ffmpeg.exe"
        if exe.exists():
            os.environ["PATH"] = str(d) + os.pathsep + os.environ.get("PATH", "")
            logger.info(f"ffmpeg PATH'e eklendi: {d}")
            return str(exe)

    logger.warning(
        "ffmpeg bulunamadı. Kurulum: winget install Gyan.FFmpeg "
        "veya ffmpeg.exe'yi C:\\ffmpeg\\bin altına koyun."
    )
    return None


# Import anında çalıştır
FFMPEG_PATH = ensure_ffmpeg()
