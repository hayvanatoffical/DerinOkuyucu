; ============================================
; AUTO-GENERATED API key page Pascal for en
; Injected into [Code] section
; ============================================

// ===== API Page Builders (en) =====
var
  API_EN_Page: TInputQueryWizardPage;
  API_EN_Skip: TCheckbox;
  // hf_token: HuggingFace Token (for pyannote diarization)
  // gemini_api_key: Gemini API Key (for smart parser)
  // elevenlabs_api_key: ElevenLabs API Key (Optional - for Layer B)

procedure CreateAPIPage_EN;
var
  i: Integer;
  helpText: String;
begin
  API_EN_Page := CreateInputQueryPage(wpSelectDir,
    "Configure API Keys",
    "Enter your API keys (you can change them later in the .env file).",
    "");

  API_EN_Page.Add("HuggingFace Token (for pyannote diarization)", False);
  API_EN_Page.Add("Gemini API Key (for smart parser)", False);
  API_EN_Page.Add("ElevenLabs API Key (Optional - for Layer B)", False);

  API_EN_Skip := TCheckbox.Create(API_EN_Page.Surface);
  API_EN_Skip.Parent := API_EN_Page.Surface;
  API_EN_Skip.Top := API_EN_Page.Edits[2].Top + API_EN_Page.Edits[2].Height + ScaleY(16);
  API_EN_Skip.Left := ScaleX(8);
  API_EN_Skip.Caption := "Skip API keys (I'll configure them later)";
end;

