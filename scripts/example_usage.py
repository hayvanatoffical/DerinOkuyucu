"""Örnek kullanım - CLI modunda transkripsiyon.

Bu script web arayüzü olmadan doğrudan Python ile transkripsiyon yapar.
"""
from pathlib import Path

from src import pipeline, config


def main():
    """Örnek transkripsiyon işlemi."""
    # Girdi dosyası
    input_file = Path("input/ornek.mp4")
    
    if not input_file.exists():
        print(f"❌ Dosya bulunamadı: {input_file}")
        print("\nLütfen 'input/' klasörüne bir ses/video dosyası ekleyin.")
        return
    
    print("🎙️ Derin Okuyucu - CLI Modu")
    print("=" * 60)
    print(f"📂 Dosya: {input_file}")
    print()
    
    # Config kontrol
    cfg = config.load_config()
    if not cfg.get("hf_token"):
        print("⚠️  HuggingFace token bulunamadı!")
        print("Ayarlar için: python src/app.py")
        return
    
    if not cfg.get("gemini_api_key"):
        print("⚠️  Gemini API anahtarı bulunamadı!")
        print("Ayarlar için: python src/app.py")
        return
    
    # İlerleme callback
    def progress_cb(msg: str, prog: float):
        bar_length = 40
        filled = int(bar_length * prog)
        bar = "█" * filled + "░" * (bar_length - filled)
        print(f"\r{bar} {prog:.0%} - {msg}", end="", flush=True)
    
    try:
        # Pipeline çalıştır
        result = pipeline.process_file(
            input_file,
            progress_callback=progress_cb,
        )
        
        print("\n\n✅ İşlem tamamlandı!")
        print("=" * 60)
        print(f"📄 Çıktı: {result['output_path']}")
        print(f"🌐 Dil: {result['language'].upper()}")
        print(f"📝 {len(result['transcript'])} karakter")
        print()
        
        # İlk 500 karakteri göster
        preview = result['transcript'][:500]
        print("📖 Önizleme:")
        print("-" * 60)
        print(preview)
        if len(result['transcript']) > 500:
            print("...")
        print("-" * 60)
        
    except Exception as e:
        print(f"\n\n❌ Hata: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
