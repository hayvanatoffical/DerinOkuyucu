import sys
print("python:", sys.version)

def check(name, fn):
    try:
        r = fn()
        print(f"OK   {name}: {r}")
    except Exception as e:
        print(f"FAIL {name}: {type(e).__name__}: {e}")

def c_torch():
    import torch
    return f"{torch.__version__} cuda={torch.cuda.is_available()}"

def c_torchaudio():
    import torchaudio
    return torchaudio.__version__

def c_whisperx():
    import whisperx
    return getattr(whisperx, "__version__", "unknown")

def c_pyannote():
    import pyannote.audio
    return pyannote.audio.__version__

def c_diarize_import():
    from whisperx.diarize import DiarizationPipeline, assign_word_speakers
    return "whisperx.diarize import OK"

def c_gradio():
    import gradio
    return gradio.__version__

def c_genai():
    from google import genai
    return getattr(genai, "__version__", "google-genai import OK")

def c_reportlab():
    import reportlab
    return reportlab.Version

def c_weasyprint():
    try:
        import weasyprint
        return weasyprint.__version__
    except Exception as e:
        return f"opsiyonel, kurulu degil: {e}"

def c_httpx():
    import httpx
    return httpx.__version__

def c_elevenlabs():
    import elevenlabs
    return getattr(elevenlabs, "__version__", "unknown")

def c_dotenv():
    import dotenv
    return "python-dotenv OK"

def c_numpy():
    import numpy
    return numpy.__version__

def c_av():
    import av
    return av.__version__

def c_ffmpeg():
    import subprocess
    p = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
    return p.stdout.splitlines()[0] if p.returncode == 0 else f"returncode={p.returncode} {p.stderr[:200]}"

for name, fn in [
    ("torch", c_torch),
    ("torchaudio", c_torchaudio),
    ("whisperx", c_whisperx),
    ("pyannote.audio", c_pyannote),
    ("whisperx.diarize (DiarizationPipeline/assign_word_speakers)", c_diarize_import),
    ("gradio", c_gradio),
    ("google.genai", c_genai),
    ("reportlab", c_reportlab),
    ("weasyprint", c_weasyprint),
    ("httpx", c_httpx),
    ("elevenlabs", c_elevenlabs),
    ("python-dotenv", c_dotenv),
    ("numpy", c_numpy),
    ("av (PyAV)", c_av),
    ("ffmpeg (binary on PATH)", c_ffmpeg),
]:
    check(name, fn)
