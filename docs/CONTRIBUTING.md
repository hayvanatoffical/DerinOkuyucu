# Katkıda Bulunma Kılavuzu

Derin Okuyucu projesine katkıda bulunmak istediğiniz için teşekkürler! 🎉

## Başlamadan Önce

1. Projeyi fork edin
2. Bir feature branch oluşturun
3. Değişikliklerinizi yapın
4. Test edin
5. Pull Request açın

## Geliştirme Ortamı

### Kurulum

```cmd
git clone https://github.com/yourusername/mp3-mp4-derinokuyucu
cd mp3-mp4-derinokuyucu
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Test araçları
```

### Test Çalıştırma

```cmd
pytest tests/ -v
```

## Kod Stili

- **Python:** PEP 8 standardı
- **Tip ipuçları:** Type hints kullanın
- **Dokümantasyon:** Docstring'ler Türkçe
- **Değişken isimleri:** Anlaşılır ve açıklayıcı

### Örnek

```python
def process_audio(
    input_path: str | Path,
    output_path: Optional[str | Path] = None,
) -> dict:
    """
    Ses dosyasını işle ve transkript üret.
    
    Args:
        input_path: Girdi dosya yolu
        output_path: Çıktı yolu (opsiyonel)
        
    Returns:
        İşlem sonuç dict'i
    """
    pass
```

## Commit Mesajları

Conventional Commits formatı kullanın:

```
feat: yeni özellik ekle
fix: hata düzelt
docs: dokümantasyon güncelle
style: kod formatı düzelt
refactor: kod yapısı iyileştir
test: test ekle
chore: genel bakım
```

### Örnekler

```
feat: PDF export Arapça font desteği
fix: CUDA bellek sızıntısı düzelt
docs: INSTALL.md güncelle
```

## Pull Request Süreci

1. **Branch oluştur:**
   ```cmd
   git checkout -b feature/amazing-feature
   ```

2. **Değişiklik yap ve commit et:**
   ```cmd
   git add .
   git commit -m "feat: amazing feature ekle"
   ```

3. **Push et:**
   ```cmd
   git push origin feature/amazing-feature
   ```

4. **Pull Request aç:**
   - Detaylı açıklama yazın
   - İlgili issue'ları bağlayın
   - Screenshot ekleyin (UI değişiklikleri için)

## PR Kontrol Listesi

- [ ] Kod PEP 8 uyumlu
- [ ] Testler yazıldı ve geçiyor
- [ ] Dokümantasyon güncellendi
- [ ] CHANGELOG.md güncellendi
- [ ] Commit mesajları anlamlı
- [ ] Geriye uyumluluk korundu

## Özellik İstekleri

Yeni özellik önermek için:

1. Issue açın
2. Detaylı açıklama yapın
3. Kullanım senaryoları ekleyin
4. Topluluk feedback'i bekleyin

## Hata Bildirimi

Hata bulduysanız:

1. Aynı hata bildirilmiş mi kontrol edin
2. Issue açın ve şunları ekleyin:
   - Hata açıklaması
   - Yeniden üretme adımları
   - Beklenen davranış
   - Gerçek davranış
   - Sistem bilgileri (GPU, CUDA, Python sürümü)
   - Log çıktısı

## Geliştirme Öncelikleri

### Yüksek Öncelik

- [ ] ElevenLabs Scribe (Katman B) test ve iyileştirme
- [ ] Performans optimizasyonu
- [ ] Bellek yönetimi iyileştirme
- [ ] Daha fazla dil desteği

### Orta Öncelik

- [ ] CLI arayüzü
- [ ] Batch işleme
- [ ] Real-time transkripsiyon
- [ ] SRT/VTT subtitle export

### Düşük Öncelik

- [ ] Docker image
- [ ] MacOS/Linux desteği
- [ ] Web API
- [ ] Cloud deployment

## İletişim

- GitHub Issues
- Discussions

## Lisans

Katkıda bulunarak kodunuzun MIT lisansı altında dağıtılmasını kabul etmiş olursunuz.

---

**Teşekkürler!** 🙏
