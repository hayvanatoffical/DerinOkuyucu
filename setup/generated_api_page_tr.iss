; ============================================
; AUTO-GENERATED API key page Pascal for tr
; Injected into [Code] section
; ============================================

// ===== API Page Builders (tr) =====
var
  API_TR_Page: TInputQueryWizardPage;
  API_TR_Skip: TCheckbox;
  // hf_token: HuggingFace Token (pyannote diarization icin)
  // gemini_api_key: Gemini API Anahtari (Akilli parser icin)
  // elevenlabs_api_key: ElevenLabs API Anahtari (Opsiyonel - Katman B icin)

procedure CreateAPIPage_TR;
var
  i: Integer;
  helpText: String;
begin
  API_TR_Page := CreateInputQueryPage(wpSelectDir,
    "API Anahtarlarini Yapilandir",
    "API anahtarlarinizi girin (daha sonra .env dosyasindan degistirebilirsiniz).",
    "");

  API_TR_Page.Add("HuggingFace Token (pyannote diarization icin)", False);
  API_TR_Page.Add("Gemini API Anahtari (Akilli parser icin)", False);
  API_TR_Page.Add("ElevenLabs API Anahtari (Opsiyonel - Katman B icin)", False);

  API_TR_Skip := TCheckbox.Create(API_TR_Page.Surface);
  API_TR_Skip.Parent := API_TR_Page.Surface;
  API_TR_Skip.Top := API_TR_Page.Edits[2].Top + API_TR_Page.Edits[2].Height + ScaleY(16);
  API_TR_Skip.Left := ScaleX(8);
  API_TR_Skip.Caption := "API anahtari girme (sonra ayarlayabilirim)";
end;

