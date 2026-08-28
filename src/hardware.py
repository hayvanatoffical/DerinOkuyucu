"""Donanımı çalışma anında algılar ve en uygun ayarları seçer.

Hiçbir donanım değeri sabit kodlanmaz: sistem, üzerinde çalıştığı makinenin
GPU/VRAM/RAM durumuna bakarak cihaz (cuda/cpu) ve hesaplama tipini (compute_type)
kendisi belirler. Böylece başka bir bilgisayarda da uyum sağlar.
"""
from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)


def total_ram_gb() -> float | None:
    """Toplam fiziksel RAM (GB). Platformdan bağımsız; bilinemezse None."""
    # Linux/macOS
    try:
        if hasattr(os, "sysconf"):
            names = getattr(os, "sysconf_names", {})
            if "SC_PAGE_SIZE" in names and "SC_PHYS_PAGES" in names:
                return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    except (ValueError, OSError):
        pass
    # Windows
    try:
        import ctypes

        class _MS(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        m = _MS()
        m.dwLength = ctypes.sizeof(_MS)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return m.ullTotalPhys / 1e9
    except (OSError, AttributeError):
        pass
    return None


def available_ram_gb() -> float | None:
    """Şu an boş olan fiziksel RAM (GB); bilinemezse None."""
    try:
        import ctypes

        class _MS(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        m = _MS()
        m.dwLength = ctypes.sizeof(_MS)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return m.ullAvailPhys / 1e9
    except (OSError, AttributeError):
        pass
    return None


def detect() -> dict:
    """Mevcut donanımı algılar. torch import edilir (ağır olabilir)."""
    info = {"cuda": False, "gpu": None, "vram_gb": None,
            "ram_gb": total_ram_gb(), "ram_avail_gb": available_ram_gb()}
    try:
        import torch

        if torch.cuda.is_available():
            info["cuda"] = True
            info["gpu"] = torch.cuda.get_device_name(0)
            info["vram_gb"] = torch.cuda.get_device_properties(0).total_memory / 1e9
    except Exception as e:  # torch yoksa/bozuksa CPU'ya düş
        logger.warning(f"GPU algılanamadı, CPU varsayılıyor: {e}")
    return info


def recommend_compute(device: str, hw: dict | None = None) -> str:
    """Cihaza ve belleğe göre güvenli/uygun compute_type seçer.

    - CPU: int8 (tek desteklenen hızlı seçenek).
    - GPU: bol VRAM + bol RAM varsa float16 (en yüksek kalite),
      aksi halde int8 (hafif, "mkl_malloc" bellek hatasından kaçınır).
    """
    if device != "cuda":
        return "int8"
    hw = hw or detect()
    vram = hw.get("vram_gb") or 0
    ram = hw.get("ram_gb") or 0
    # float16 modeli host RAM'e sığdırıp GPU'ya kopyalar; güçlü sistemde tercih edilir
    if vram >= 10 and ram >= 24:
        return "float16"
    return "int8"


def resolve(whisper_model: str, compute_type: str) -> tuple[str, str, str]:
    """Config değerlerini ('auto' olabilir) gerçek donanıma göre çözer.

    Returns: (device, whisper_model, compute_type)
    """
    hw = detect()
    device = "cuda" if hw["cuda"] else "cpu"

    if compute_type in (None, "", "auto"):
        compute_type = recommend_compute(device, hw)

    # CPU float16/int8_float16 desteklemez → int8'e zorla
    if device == "cpu" and compute_type != "int8":
        compute_type = "int8"

    if not whisper_model or whisper_model == "auto":
        whisper_model = "large-v3"  # en yüksek doğruluk (kullanıcı değiştirebilir)

    _log_summary(hw, device, whisper_model, compute_type)
    return device, whisper_model, compute_type


def _log_summary(hw: dict, device: str, model: str, compute_type: str) -> None:
    gpu = hw.get("gpu")
    vram = hw.get("vram_gb")
    ram = hw.get("ram_gb")
    parts = [f"cihaz={device}", f"model={model}", f"compute={compute_type}"]
    if gpu:
        parts.append(f"GPU={gpu} ({vram:.1f}GB)" if vram else f"GPU={gpu}")
    if ram:
        parts.append(f"RAM={ram:.1f}GB")
    logger.info("Donanım seçimi → " + ", ".join(parts))
    if ram and ram < 12:
        logger.warning(
            f"Düşük RAM ({ram:.1f}GB): büyük model yüklerken bellek hatası olabilir. "
            "Sistem otomatik hafif ayara düşecektir."
        )
