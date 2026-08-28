"""Video/ses girdisini WhisperX/pyannote'un beklediği 16kHz mono WAV'a çevirir."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


def extract_wav(input_path: str | Path, out_path: str | Path | None = None) -> str:
    """ffmpeg ile 16kHz mono PCM WAV üretir. out_path verilmezse geçici dosya."""
    input_path = str(input_path)
    if out_path is None:
        fd = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        fd.close()
        out_path = fd.name
    out_path = str(out_path)

    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vn", "-ac", "1", "-ar", "16000",
        "-acodec", "pcm_s16le", "-f", "wav",
        out_path,
    ]
    # text=True varsayılan locale (Windows'ta cp1254) ile çözümler; ffmpeg
    # stderr'i çözülemeyen bayt içerebilir. utf-8 + errors="replace" ile güvenli.
    proc = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg hata:\n{(proc.stderr or '')[-2000:]}")
    return out_path
