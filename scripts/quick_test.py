"""Hızlı sistem testi scripti.

Kurulumun doğru yapıldığını ve CUDA'nın çalıştığını kontrol eder.
"""
import io
import sys

# Windows konsolunda emoji/Unicode çıktısı için
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def test_python_version():
    """Python versiyonu kontrolü."""
    print("🐍 Python Versiyonu Kontrolü...")
    version = sys.version_info
    print(f"   Python {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print("   ❌ Python 3.11+ gerekli!")
        return False
    print("   ✅ Python versiyonu uygun")
    return True


def test_torch():
    """PyTorch ve CUDA kontrolü."""
    print("\n🔥 PyTorch Kontrolü...")
    try:
        import torch
        print(f"   PyTorch: {torch.__version__}")
        
        cuda_available = torch.cuda.is_available()
        if cuda_available:
            print(f"   ✅ CUDA: Mevcut")
            print(f"   GPU: {torch.cuda.get_device_name(0)}")
            props = torch.cuda.get_device_properties(0)
            vram_gb = props.total_memory / (1024**3)
            print(f"   VRAM: {vram_gb:.1f} GB")
            return True
        else:
            print("   ⚠️  CUDA: Mevcut değil (CPU modunda çalışacak)")
            return True
    except ImportError:
        print("   ❌ PyTorch yüklü değil!")
        return False


def test_whisperx():
    """WhisperX kontrolü."""
    print("\n🎙️  WhisperX Kontrolü...")
    try:
        import whisperx
        print(f"   ✅ WhisperX yüklü")
        return True
    except ImportError:
        print("   ❌ WhisperX yüklü değil!")
        return False


def test_pyannote():
    """pyannote.audio kontrolü."""
    print("\n👥 pyannote.audio Kontrolü...")
    try:
        import pyannote.audio
        print(f"   ✅ pyannote.audio yüklü")
        return True
    except ImportError:
        print("   ❌ pyannote.audio yüklü değil!")
        return False


def test_ffmpeg():
    """ffmpeg kontrolü."""
    print("\n🎬 ffmpeg Kontrolü...")
    import subprocess
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            version_line = result.stdout.split("\n")[0]
            print(f"   ✅ {version_line}")
            return True
        else:
            print("   ❌ ffmpeg çalışmıyor!")
            return False
    except FileNotFoundError:
        print("   ❌ ffmpeg bulunamadı!")
        print("   Kurulum: winget install Gyan.FFmpeg")
        return False
    except Exception as e:
        print(f"   ❌ ffmpeg hatası: {e}")
        return False


def test_gradio():
    """Gradio kontrolü."""
    print("\n🎨 Gradio Kontrolü...")
    try:
        import gradio as gr
        print(f"   ✅ Gradio {gr.__version__} yüklü")
        return True
    except ImportError:
        print("   ❌ Gradio yüklü değil!")
        return False


def test_gemini():
    """Google GenAI (Gemini) kontrolü."""
    print("\n🤖 Gemini API Kontrolü...")
    try:
        from google import genai
        print(f"   ✅ google-genai yüklü")
        return True
    except ImportError:
        print("   ❌ google-genai yüklü değil!")
        return False


def main():
    """Ana test fonksiyonu."""
    print("=" * 60)
    print("🎯 Derin Okuyucu - Sistem Testi")
    print("=" * 60)
    
    results = []
    results.append(("Python", test_python_version()))
    results.append(("PyTorch", test_torch()))
    results.append(("WhisperX", test_whisperx()))
    results.append(("pyannote", test_pyannote()))
    results.append(("ffmpeg", test_ffmpeg()))
    results.append(("Gradio", test_gradio()))
    results.append(("Gemini", test_gemini()))
    
    print("\n" + "=" * 60)
    print("📊 Sonuçlar")
    print("=" * 60)
    
    for name, success in results:
        status = "✅" if success else "❌"
        print(f"{status} {name}")
    
    all_passed = all(success for _, success in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 Tüm testler başarılı!")
        print("\nUygulamayı başlatmak için:")
        print("  python -m src.app")
        print("\nveya:")
        print("  run.bat")
    else:
        print("⚠️  Bazı testler başarısız!")
        print("\nKurulum kılavuzuna bakın: INSTALL.md")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
