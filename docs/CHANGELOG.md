# Changelog

Tüm önemli değişiklikler bu dosyada dokümante edilir.

## [1.0.0] - 2026-07-03

### Eklenen Özellikler
- ✨ İlk stabil sürüm
- 🎙️ WhisperX large-v3 transkripsiyon
- 👥 pyannote.audio 3.1 konuşmacı ayrıştırma
- 🤖 Gemini akıllı parser (hata düzeltme)
- 📝 Otomatik konuşmacı isimlendirme
- 🌐 Türkçe-Arapça-Farsça çoklu dil desteği
- 📄 PDF export
- 🎨 Gradio web arayüzü
- 🔑 BYOK (Bring Your Own Key) güvenliği
- ⚡ CUDA GPU hızlandırma
- 📦 Windows batch scriptleri (setup.bat, run.bat)

### Teknik Detaylar
- Python 3.11+ desteği
- PyTorch 2.8.0 CUDA 12.4/12.6/12.8
- RTX 3060 12GB optimize
- Modüler mimari
- Komple dokümantasyon

### Bilinen Sorunlar
- ElevenLabs Scribe (Katman B) henüz test edilmedi
- PDF export bazı özel karakterlerde font hatası verebilir
- İlk model indirme internet gerektiriyor

---

Format: [Semantic Versioning](https://semver.org/)
