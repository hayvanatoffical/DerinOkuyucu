"""Gradio arayüzü: Kullanıcı dostu, modern web arayüzü.

Temiz ve anlaşılır UI/UX tasarımıyla tüm işlemlerin kolayca yapılmasını sağlar.
"""
from __future__ import annotations

import logging
import os
import sys
import traceback
from pathlib import Path

import gradio as gr

from . import config
from . import pipeline
from . import pdf_export

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class App:
    """Gradio uygulama sınıfı."""
    
    def __init__(self):
        self.cfg = config.load_config()
        
    def _cfg_for_mode(self, mode: str) -> dict:
        """Seçilen işlem moduna göre yapılandırmayı (config) ayarlar."""
        cfg = dict(self.cfg)
        if "Temel" in mode:
            cfg["tier"] = "A"
            cfg["hf_token"] = ""       # Konuşmacı ayrıştırmayı atla
            cfg["gemini_api_key"] = "" # Yapay zeka düzeltmesini atla
        elif "Gelişmiş" in mode:
            cfg["tier"] = "A"
        else:  # Profesyonel
            cfg["tier"] = "B"
        return cfg

    def process_audio(
        self,
        audio_file,
        mode,
        min_speakers,
        max_speakers,
        progress=gr.Progress(),
    ):
        """Ses dosyasını işler ve sonucu döndürür."""
        if audio_file is None:
            return gr.update(value="❌ Lütfen önce bir dosya yükleyin.", visible=True), "", None, gr.update(visible=False)

        # Dosya yolunu al
        file_path = getattr(audio_file, "name", audio_file)
        if isinstance(file_path, list):
            file_path = file_path[0] if file_path else None
            
        if not file_path:
            return gr.update(value="❌ Dosya okunamadı, lütfen tekrar deneyin.", visible=True), "", None, gr.update(visible=False)

        try:
            # İlerleme çubuğu güncelleyici
            def progress_cb(msg: str, prog: float):
                progress(prog, desc=msg)

            # Seçilen moda göre pipeline'ı çalıştır
            run_cfg = self._cfg_for_mode(mode)
            pl = pipeline.Pipeline(cfg=run_cfg, progress_callback=progress_cb)
            
            result = pl.process(
                file_path,
                min_speakers=int(min_speakers) if min_speakers else None,
                max_speakers=int(max_speakers) if max_speakers else None,
            )
            
            transcript = result["transcript"]
            output_path = result["output_path"]
            language = result["language"]

            # Başarı mesajı (Markdown formatında)
            msg = f"""### ✅ İşlem Başarıyla Tamamlandı!
- **Kayıt Edilen Dosya:** `{output_path}`
- **Tespit Edilen Dil:** {language.upper()}
- **Toplam Karakter:** {len(transcript)}
"""

            # PDF için meta verileri sakla
            meta = {
                "output_path": output_path,
                "language": language,
                "duration": result.get("duration", 0),
            }
            
            return gr.update(value=msg, visible=True), transcript, meta, gr.update(visible=True)

        except Exception as e:
            error_msg = f"### ❌ İşlem Sırasında Bir Hata Oluştu\n**Hata Detayı:** {str(e)}\n\nLütfen ayarlarınızı (özellikle API anahtarlarınızı) kontrol edip tekrar deneyin."
            logger.error(f"Hata: {str(e)}\n{traceback.format_exc()}")
            return gr.update(value=error_msg, visible=True), "", None, gr.update(visible=False)
    
    def export_pdf(self, transcript, meta):
        """PDF oluşturur ve indirme linki sağlar."""
        if not transcript or not transcript.strip():
            return gr.update(value="❌ İndirilecek metin bulunamadı. Lütfen önce ses dosyasını işleyin.", visible=True), None

        meta = meta or {}
        output_txt_path = meta.get("output_path") if isinstance(meta, dict) else None

        try:
            if output_txt_path:
                pdf_path = Path(output_txt_path).with_suffix(".pdf")
            else:
                pdf_path = Path("output") / "Metin_Dokumu.pdf"

            pdf_meta = None
            if isinstance(meta, dict) and (meta.get("language") or meta.get("duration")):
                pdf_meta = {
                    "language": meta.get("language", ""),
                    "duration": meta.get("duration", 0),
                }

            pdf_export.export_to_pdf(
                transcript,
                pdf_path,
                title="Derin Okuyucu - Metin Dökümü",
                metadata=pdf_meta,
            )

            return gr.update(value=f"✅ PDF başarıyla oluşturuldu!", visible=True), gr.update(value=str(pdf_path), visible=True)

        except Exception as e:
            return gr.update(value=f"❌ PDF oluşturulurken hata meydana geldi: {e}", visible=True), None
    
    def save_settings(self, hf_token, gemini_key, elevenlabs_key, llm_model):
        """Ayarları yapılandırma dosyasına kaydeder."""
        try:
            cfg_update = {
                "hf_token": hf_token.strip(),
                "gemini_api_key": gemini_key.strip(),
                "elevenlabs_api_key": elevenlabs_key.strip(),
                "llm_model": llm_model,
            }
            config.save_config(cfg_update)
            self.cfg = config.load_config()
            
            return gr.update(value="✅ Ayarlar başarıyla kaydedildi!", visible=True)
            
        except Exception as e:
            return gr.update(value=f"❌ Kayıt hatası: {e}", visible=True)
    
    def build_ui(self):
        """Gradio arayüzünü oluşturur."""
        
        # Tema ayarları: Yumuşak renkler ve modern görünüm
        theme = gr.themes.Soft(
            primary_hue="blue",
            secondary_hue="indigo",
            font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui", "sans-serif"]
        )
        
        with gr.Blocks(title="Derin Okuyucu", theme=theme) as demo:
            gr.Markdown("""
            <div style="text-align: center; max-width: 800px; margin: 0 auto; padding: 20px;">
                <h1 style="font-weight: 800; font-size: 2.5rem; margin-bottom: 0.5rem;">🎙️ Derin Okuyucu</h1>
                <p style="font-size: 1.1rem; color: #555;">Video ve ses kayıtlarınızı profesyonel bir şekilde, konuşmacıları ayırt ederek metne dönüştürün.</p>
            </div>
            """)
            
            with gr.Tabs():
                # --- 1. SEKME: METNE DÖNÜŞTÜRME (TRANSKRİPSİYON) ---
                with gr.Tab("📝 Metne Dönüştür"):
                    with gr.Row():
                        # Sol Panel: Yükleme ve Ayarlar
                        with gr.Column(scale=4):
                            gr.Markdown("### 1. Dosyanızı Yükleyin")
                            audio_input = gr.File(
                                label="Video veya Ses Dosyası Sürükleyin",
                                file_types=["audio", "video"],
                                height=150
                            )

                            gr.Markdown("### 2. İşlem Kalitesini Seçin")
                            mode_input = gr.Radio(
                                label="",
                                choices=[
                                    "🟢 Temel (Ücretsiz & Hızlı)", 
                                    "🔵 Gelişmiş (Tavsiye Edilen)", 
                                    "🟣 Profesyonel (En Yüksek Kalite)"
                                ],
                                value="🟢 Temel (Ücretsiz & Hızlı)",
                                info="Gelişmiş ve Profesyonel modlar için Ayarlar sekmesinden API anahtarı girmelisiniz."
                            )

                            with gr.Accordion("⚙️ İsteğe Bağlı Gelişmiş Ayarlar (Konuşmacı Sayısı)", open=False):
                                gr.Markdown("Eğer kayıttaki kişi sayısını biliyorsanız, buraya yazarak ayrıştırma kalitesini artırabilirsiniz. (Boş bırakırsanız sistem otomatik bulur.)")
                                with gr.Row():
                                    min_speakers = gr.Number(label="En Az Konuşmacı", value=None, precision=0, minimum=1)
                                    max_speakers = gr.Number(label="En Çok Konuşmacı", value=None, precision=0, minimum=1)
                            
                            process_btn = gr.Button("🚀 İşlemi Başlat", variant="primary", size="lg")
                            status_output = gr.Markdown(visible=False)
                        
                        # Sağ Panel: Sonuçlar ve PDF
                        with gr.Column(scale=5):
                            gr.Markdown("### 3. Çıktı Metni")
                            transcript_output = gr.Textbox(
                                label="",
                                show_label=False,
                                placeholder="İşlem tamamlandığında metin burada görünecektir...",
                                lines=22,
                                interactive=True,
                            )
                            
                            with gr.Group(visible=False) as pdf_group:
                                gr.Markdown("Metni dilerseniz düzenleyebilir ve ardından PDF olarak bilgisayarınıza kaydedebilirsiniz.")
                                with gr.Row():
                                    pdf_btn = gr.Button("📄 PDF Olarak Hazırla", variant="secondary")
                                    pdf_file = gr.DownloadButton("⬇️ PDF'i İndir", visible=False, variant="primary")
                                
                                pdf_status = gr.Markdown(visible=False)
                                output_path_state = gr.State()
                    
                    # Buton Olayları (Events)
                    process_btn.click(
                        fn=self.process_audio,
                        inputs=[audio_input, mode_input, min_speakers, max_speakers],
                        outputs=[status_output, transcript_output, output_path_state, pdf_group],
                    )
                    
                    pdf_btn.click(
                        fn=self.export_pdf,
                        inputs=[transcript_output, output_path_state],
                        outputs=[pdf_status, pdf_file],
                    )
                
                # --- 2. SEKME: AYARLAR ---
                with gr.Tab("⚙️ API Ayarları"):
                    with gr.Row():
                        with gr.Column(scale=1):
                            gr.Markdown("""
                            ### 🔑 API Anahtarları (İsteğe Bağlı)
                            
                            Bu anahtarlar **yalnızca kendi bilgisayarınızda** güvenle saklanır, dışarıya sızdırılmaz.
                            
                            > **Hiçbir anahtar girmeden de "Temel" modda sınırsız ve ücretsiz çeviri yapabilirsiniz.**
                            """)

                            hf_token_input = gr.Textbox(
                                label="HuggingFace Token (Gelişmiş Mod İçin)",
                                value=self.cfg.get("hf_token", ""),
                                type="password",
                                placeholder="hf_ ile başlayan anahtarınız...",
                                info="Konuşmacıların 'Konuşmacı 1', 'Konuşmacı 2' şeklinde ayrıştırılmasını sağlar. (Tamamen Ücretsiz)"
                            )

                            gemini_key_input = gr.Textbox(
                                label="Google Gemini Anahtarı (Gelişmiş Mod İçin)",
                                value=self.cfg.get("gemini_api_key", ""),
                                type="password",
                                placeholder="AIza ile başlayan anahtarınız...",
                                info="Metindeki imla hatalarını düzeltir ve karmaşık dilleri toparlar. (Devasa ücretsiz kullanım kotası vardır)"
                            )

                            elevenlabs_key_input = gr.Textbox(
                                label="ElevenLabs Anahtarı (Profesyonel Mod İçin)",
                                value=self.cfg.get("elevenlabs_api_key", ""),
                                type="password",
                                placeholder="sk_ ile başlayan anahtarınız...",
                                info="Sesi doğrudan çok yüksek doğrulukla metne döker. (Ücretli bir servistir)"
                            )

                            llm_model_input = gr.Dropdown(
                                label="Kullanılacak Yapay Zeka Modeli (Gemini)",
                                choices=[
                                    "gemini-2.0-flash-lite",
                                    "gemini-2.0-flash",
                                    "gemini-1.5-flash",
                                ],
                                value=self.cfg.get("llm_model", "gemini-2.0-flash-lite"),
                                info="2.0-flash-lite çok hızlıdır. 2.0-flash ise biraz daha kaliteli sonuç verir."
                            )

                            save_btn = gr.Button("💾 Ayarları Kaydet", variant="primary")
                            settings_status = gr.Markdown(visible=False)

                            save_btn.click(
                                fn=self.save_settings,
                                inputs=[hf_token_input, gemini_key_input, elevenlabs_key_input, llm_model_input],
                                outputs=[settings_status],
                            )

                        with gr.Column(scale=1):
                            gr.Markdown("""
                            ### 📚 Anahtarları Nasıl Alırım?

                            **HuggingFace Token (Konuşmacıları Ayırmak İçin)**
                            1. [huggingface.co](https://huggingface.co) adresinden ücretsiz hesap oluşturun.
                            2. [pyannote/speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1) sayfasına gidip şartları kabul edin.
                            3. Sağ üstten Profil > Settings > Access Tokens menüsünden yeni bir token oluşturun (Read yetkisi yeterlidir).

                            **Google Gemini (İmla ve Akıllı Düzeltme İçin)**
                            1. [aistudio.google.com](https://aistudio.google.com/app/apikey) adresine gidin.
                            2. **"Create API key"** butonuna basarak yeni bir anahtar edinin.
                            3. Bu anahtarı hiçbir ücret ödemeden günlük binlerce istek için kullanabilirsiniz.
                            """)
                
                # --- 3. SEKME: HAKKINDA ---
                with gr.Tab("ℹ️ Hakkında & Sistem Bilgisi"):
                    with gr.Row():
                        with gr.Column():
                            gr.Markdown("""
                            ### 🎯 Derin Okuyucu Hakkında
        
                            Bu sistem, yapay zeka teknolojilerini kullanarak ses ve video kayıtlarınızı metne dökmek için geliştirilmiştir. 
                            Özellikle toplantılar, röportajlar ve ders kayıtları için idealdir.
        
                            **Neler Yapabilir?**
                            - **Yüksek Doğruluk:** Gelişmiş fısıltı modelleri (WhisperX) ile kelime kelime hatasız çeviri.
                            - **Konuşmacı Ayrıştırma:** Kimin ne zaman konuştuğunu tespit edebilme.
                            - **Çoklu Dil Desteği:** Türkçe, Arapça, İngilizce vb. dillerde kusursuz çalışma.
                            - **Yapay Zeka Destekli Düzeltme:** Kelime hatalarını cümlenin gelişinden anlayan Gemini entegrasyonu.
                            """)
                        with gr.Column():
                            gr.Markdown("### 🖥️ Sisteminizin Durumu")
                            
                            def get_system_info():
                                import torch
                                info = []
                                info.append(f"**Python Sürümü:** {sys.version.split()[0]}")
                                info.append(f"**PyTorch Sürümü:** {torch.__version__}")
                                if torch.cuda.is_available():
                                    info.append("**İşlemci Gücü:** ✅ Ekran Kartı (GPU) Aktif - İşlemleriniz çok hızlı tamamlanacak.")
                                    info.append(f"**Ekran Kartı Modeli:** {torch.cuda.get_device_name(0)}")
                                    info.append(f"**Ekran Kartı Hafızası (VRAM):** {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
                                else:
                                    info.append("**İşlemci Gücü:** ⚠️ Sadece İşlemci (CPU) Aktif - İşlemleriniz biraz daha uzun sürebilir.")
                                return "\n\n".join(info)
        
                            gr.Markdown(get_system_info())

        return demo


def _find_free_port(preferred: int = 7860, tries: int = 20) -> int:
    """Boş bir bağlantı noktası (port) bulur."""
    import socket

    for port in range(preferred, preferred + tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    """Uygulamayı başlatır."""
    host = os.environ.get("DERINOKUYUCU_HOST", "127.0.0.1")
    env_port = os.environ.get("DERINOKUYUCU_PORT")
    port = int(env_port) if env_port and env_port.isdigit() else _find_free_port(7860)

    app = App()
    demo = app.build_ui()

    logger.info(f"Arayüz başlatılıyor: http://{host}:{port}")
    demo.launch(
        server_name=host,
        server_port=port,
        share=False,
        inbrowser=True,
    )


if __name__ == "__main__":
    main()

