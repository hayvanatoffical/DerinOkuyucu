; ============================================================
; AUTO-GENERATED - API key metadata for [Code]
; Zero hardcode: sayisi ve isimleri JSON'dan gelir
; ============================================================

#define ApiKeyCount 3

; ---- Indexlenmis tekil defines (her API anahtari icin ayri satir) ----
; [Code] InitializeSetup icinde kullanim:
;   SetLength(API_ENV_NAMES, {#ApiKeyCount});
;   API_ENV_NAMES[0] := {#ApiEnvName_0};
;   API_ENV_NAMES[1] := {#ApiEnvName_1}; ...

#define ApiEnvName_0      """HF_TOKEN"""
#define ApiIsPassword_0   False
#define ApiLabelTR_0      """HuggingFace Token (pyannote diarization icin)"""
#define ApiLabelEN_0      """HuggingFace Token (for pyannote diarization)"""
#define ApiHelpHint_0     """https://huggingface.co/settings/tokens adresinden ucretsiz alabilirsiniz."""
#define ApiEnvName_1      """GEMINI_API_KEY"""
#define ApiIsPassword_1   False
#define ApiLabelTR_1      """Gemini API Anahtari (Akilli parser icin)"""
#define ApiLabelEN_1      """Gemini API Key (for smart parser)"""
#define ApiHelpHint_1     """https://ai.google.dev adresinden ucretsiz alabilirsiniz."""
#define ApiEnvName_2      """ELEVENLABS_API_KEY"""
#define ApiIsPassword_2   False
#define ApiLabelTR_2      """ElevenLabs API Anahtari (Opsiyonel - Katman B icin)"""
#define ApiLabelEN_2      """ElevenLabs API Key (Optional - for Layer B)"""
#define ApiHelpHint_2     """https://elevenlabs.io adresinden alabilirsiniz."""

; ---- Legacy (kullanimdan kaldirildi, geriye uyumluluk) ----
#define ApiEnvNames    "HF_TOKEN","GEMINI_API_KEY","ELEVENLABS_API_KEY"
#define ApiIsPassword False,False,False
#define ApiLabelsTR   "HuggingFace Token (pyannote diarization icin)","Gemini API Anahtari (Akilli parser icin)","ElevenLabs API Anahtari (Opsiyonel - Katman B icin)"
#define ApiLabelsEN   "HuggingFace Token (for pyannote diarization)","Gemini API Key (for smart parser)","ElevenLabs API Key (Optional - for Layer B)"
#define ApiHelpHint   "https://huggingface.co/settings/tokens adresinden ucretsiz alabilirsiniz.","https://ai.google.dev adresinden ucretsiz alabilirsiniz.","https://elevenlabs.io adresinden alabilirsiniz."

