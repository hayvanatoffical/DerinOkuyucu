; ============================================================
;  Derin Okuyucu - PROFESYONEL Setup Wizard (Inno Setup 6+)
;  Config-driven (zero-hardcode): tum sabitler setup_config.json'dan gelir
;  Derlemeden once: python prepare_setup.py   (veya KurulumuDerle.bat)
; ============================================================

; ---- ISPP setup script dir ----
#ifndef SetupScriptDir
  #define SetupScriptDir "."
#endif

; ---- Auto-generated includes (zero-hardcode) ----
#include "generated_defines.iss"
#include "generated_api_consts.iss"
#include "generated_lang_strings_tr.iss"
#include "generated_lang_strings_en.iss"
#include "generated_dirs.iss"
#include "generated_userdata_dirs.iss"
; File associations include - dilersen sonradan elle duzenleme
#include "generated_file_assoc.iss"

; ============================================================
;  [Setup]
; ============================================================
[Setup]
AppId={#AppId}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppSupportURL}
AppUpdatesURL={#AppUpdatesURL}
DefaultDirName={#DefaultDirName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=no
OutputDir={#OutputExeDir}
OutputBaseFilename={#OutputBaseFilename}_{#AppVersion}
Compression={#Compression}
SolidCompression={#SolidCompression}
WizardStyle=modern
MinVersion={#MinVersion}
PrivilegesRequired={#PrivilegesRequired}
PrivilegesRequiredOverridesAllowed=dialog
AlwaysShowDirOnReadyPage=yes
AlwaysShowGroupOnReadyPage=yes
UninstallDisplayIcon={app}\{#PythonSubdir}\python.exe
UninstallFilesDir={app}\Uninstall
DisableWelcomePage=no
ChangesEnvironment=no
CloseApplications=force
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
TimeStampsInUTC=yes
UsePreviousAppDir=yes
UsePreviousGroup=yes
UsePreviousTasks=yes
UsePreviousSetupType=no
DisableDirPage=no

; Opsiyonel ikonlar - configden gelirse kullan
#if SetupIconFile != ""
SetupIconFile={#SetupScriptDir}\{#SetupIconFile}
#endif
#if UninstallIconFile != ""
UninstallIconFile={#SetupScriptDir}\{#UninstallIconFile}
#endif
#if WizardImageFile != ""
WizardImageFile={#SetupScriptDir}\{#WizardImageFile}
#endif
#if WizardImageSmallFile != ""
WizardSmallImageFile={#SetupScriptDir}\{#WizardImageSmallFile}
#endif

; ============================================================
;  [Languages] - Turkish.isl sistemde yoksa setup/Languages icinden alsin
; ============================================================
[Languages]
; ONCELIK: setup klasorumuzdeki Languages\Turkish.isl (varsa, custom override)
; SONRA: Inno Setup kurulum dizinindeki Languages\Turkish.isl
; FALLBACK: English (compiler:Default.isl) — hicbiri yoksa English ile devam eder
#if FileExists(SetupScriptDir + "\Languages\Turkish.isl")
Name: "turkish"; MessagesFile: "{#SetupScriptDir}\Languages\Turkish.isl,compiler:Languages\Turkish.isl,compiler:Default.isl"
#else
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl,compiler:Default.isl"
#endif
Name: "english"; MessagesFile: "compiler:Default.isl"

; ============================================================
;  [Messages] - Dil bazli wizard metinleri (override)
; ============================================================
[Messages]
turkish.WelcomeLabel1=%n%n'{#TR_WIZARD_WELCOME_TITLE}'%n%n
turkish.WelcomeLabel2='{#TR_WIZARD_WELCOME_SUBTITLE}'.%n%n'{#TR_WIZARD_WELCOME_PROMPT}'

english.WelcomeLabel1=%n%n'{#EN_WIZARD_WELCOME_TITLE}'%n%n
english.WelcomeLabel2='{#EN_WIZARD_WELCOME_SUBTITLE}'.%n%n'{#EN_WIZARD_WELCOME_PROMPT}'

turkish.SelectDirLabel3='{#TR_WIZARD_SELECT_DIR_PROMPT}'
english.SelectDirLabel3='{#EN_WIZARD_SELECT_DIR_PROMPT}'

turkish.ReadyLabel2='{#TR_WIZARD_READY_PROMPT}'
english.ReadyLabel2='{#EN_WIZARD_READY_PROMPT}'

turkish.FinishedHeadingLabel='{#TR_WIZARD_COMPLETE_TITLE}'
english.FinishedHeadingLabel='{#EN_WIZARD_COMPLETE_TITLE}'

turkish.FinishedLabel1='{#TR_WIZARD_COMPLETE_SUBTITLE}'
english.FinishedLabel1='{#EN_WIZARD_COMPLETE_SUBTITLE}'

turkish.BeveledLabel={#AppName} v{#AppVersion}
english.BeveledLabel={#AppNameEN} v{#AppVersion}

; ============================================================
;  [Types]
; ============================================================
[Types]
Name: "full";     Description: "{cm:TypeFull}"
Name: "compact";  Description: "{cm:TypeCompact}"
Name: "custom";   Description: "{cm:TypeCustom}"; Flags: iscustom

; ============================================================
;  [Components]
; ============================================================
[Components]
Name: "main"; \
  Description: "{cm:ComponentMain}"; \
  Types: full compact custom; \
  Flags: fixed
Name: "shortcuts"; \
  Description: "{cm:ComponentShortcuts}"; \
  Types: full
Name: "associations"; \
  Description: "{cm:ComponentAssociations}"; \
  Types: full

; ============================================================
;  [CustomMessages]
; ============================================================
[CustomMessages]
; ---- Bilesen isimleri ----
turkish.ComponentMain=Ana Program (Python, ffmpeg, uygulama kodu)
turkish.ComponentShortcuts=Kisayollar (Masaustu + Baslat Menusu)
turkish.ComponentAssociations=Dosya Iliskilendirmesi (MP3, MP4, WAV, MKV, ...)
turkish.TypeFull=Tam Kurulum (Onerilen)
turkish.TypeCompact=Sadece Program Dosyalari
turkish.TypeCustom=Ozel Kurulum

english.ComponentMain=Main Program (Python, ffmpeg, application code)
english.ComponentShortcuts=Shortcuts (Desktop + Start Menu)
english.ComponentAssociations=File Associations (MP3, MP4, WAV, MKV, ...)
english.TypeFull=Full Installation (Recommended)
english.TypeCompact=Program Files Only
english.TypeCustom=Custom Installation

; ---- Tasks custom messages (zero-hardcode: setup_config.json > tasks) ----
;        Kullanilan yer: [Tasks] icinde {cm:CreateDesktopIcon}, {cm:AdditionalIcons}, {cm:AssocFileProgram}
turkish.CreateDesktopIcon={#TR_TASKS_DESKTOPICON_NAME}
english.CreateDesktopIcon={#EN_TASKS_DESKTOPICON_NAME}
turkish.AdditionalIcons={#TR_TASKS_DESKTOPICON_GROUP}
english.AdditionalIcons={#EN_TASKS_DESKTOPICON_GROUP}
turkish.AssocFileProgram={#TR_TASKS_FILEASSOC_NAME}
english.AssocFileProgram={#EN_TASKS_FILEASSOC_NAME}

; ---- Post-install [Run] checkbox aciklamalari ----
turkish.RunAppSimdi='{#TR_WIZARD_COMPLETE_RUN_NOW}'
turkish.RunOpenFolder='{#TR_WIZARD_COMPLETE_OPEN_FOLDER}'
turkish.RunReadMe='{#TR_WIZARD_COMPLETE_README}'
turkish.AppDataFolder=Kullanici Verileri Klasorunu Ac

english.RunAppSimdi='{#EN_WIZARD_COMPLETE_RUN_NOW}'
english.RunOpenFolder='{#EN_WIZARD_COMPLETE_OPEN_FOLDER}'
english.RunReadMe='{#EN_WIZARD_COMPLETE_README}'
english.AppDataFolder=Open User Data Folder

; ============================================================
;  [Tasks] - desktop kisa yol + file assoc (Bilesenlere bagli)
; ============================================================
[Tasks]
Name: "desktopicon"; \
  Description: "{cm:CreateDesktopIcon}"; \
  GroupDescription: "{cm:AdditionalIcons}"; \
  Flags: {#TaskDesktopIconDefault}

Name: "fileassoc"; \
  Description: "{cm:AssocFileProgram}"; \
  GroupDescription: "{cm:AdditionalIcons}"; \
  Components: associations; \
  Flags: {#TaskFileAssocDefault}

; ============================================================
;  [Files] - zero-hardcode: SourceRoot + subdir'lerden
; ============================================================
[Files]
; --- Launcher batch ---
Source: "{#SourceRoot}\{#AppLauncherBat}"; DestDir: "{app}"; \
  Flags: ignoreversion; Components: main

; --- Dokumanlar ---
Source: "{#SourceRoot}\OKUBENI.txt"; DestDir: "{app}"; \
  Flags: ignoreversion skipifsourcedoesntexist; Components: main
Source: "..\LICENSE"; DestDir: "{app}"; \
  Flags: ignoreversion skipifsourcedoesntexist; Components: main
Source: "..\README.md"; DestDir: "{app}"; \
  Flags: ignoreversion skipifsourcedoesntexist; Components: main

; --- Python runtime ---
Source: "{#SourceRoot}\{#PythonSubdir}\*"; \
  DestDir: "{app}\{#PythonSubdir}"; \
  Flags: ignoreversion recursesubdirs createallsubdirs; \
  Components: main

; --- ffmpeg ---
Source: "{#SourceRoot}\{#FfmpegSubdir}\*"; \
  DestDir: "{app}\{#FfmpegSubdir}"; \
  Flags: ignoreversion recursesubdirs createallsubdirs; \
  Components: main

; --- assets (fonts, vb.) ---
Source: "{#SourceRoot}\{#AssetsSubdir}\*"; \
  DestDir: "{app}\{#AssetsSubdir}"; \
  Flags: ignoreversion recursesubdirs createallsubdirs; \
  Components: main

; --- Kaynak kod (src modulu) ---
Source: "{#SrcSubdir}\__init__.py";     DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\__main__.py";     DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\app.py";           DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\audio.py";         DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\config.py";        DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\diarize.py";       DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\ffmpeg_setup.py";  DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\hardware.py";      DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\parser.py";        DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\pdf_export.py";    DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\pipeline.py";      DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\scribe.py";        DestDir: "{app}\src"; Flags: ignoreversion; Components: main
Source: "{#SrcSubdir}\transcribe.py";    DestDir: "{app}\src"; Flags: ignoreversion; Components: main

; --- .env sablon ---
Source: "..\.env.example"; DestDir: "{app}"; DestName: ".env.example"; \
  Flags: ignoreversion skipifsourcedoesntexist; Components: main

; ============================================================
;  [Icons] - Kisayollar (Components: shortcuts bagli)
; ============================================================
[Icons]
Name: "{group}\{#AppName}"; \
  Filename: "{app}\{#AppLauncherBat}"; \
  Comment: "{#AppName} - {#UninstallComments}"; \
  Components: shortcuts

Name: "{group}\{cm:UninstallProgram,{#AppName}}"; \
  Filename: "{uninstallexe}"; \
  Components: shortcuts

Name: "{group}\{cm:AppDataFolder}"; \
  Filename: "explorer.exe"; \
  Parameters: """{userappdata}\DerinOkuyucu"""; \
  Components: shortcuts

Name: "{autodesktop}\{#AppName}"; \
  Filename: "{app}\{#AppLauncherBat}"; \
  Comment: "{#AppName} - {#UninstallComments}"; \
  Tasks: desktopicon; \
  Components: shortcuts

; ============================================================
;  [Run] - Kurulum SONRASI islemler
;  ONEMLI: Inno Setup built-in postinstall checkbox ozelligini kullaniyoruz.
;  Boylece wpFinished sonrasi timing sorunu YOK - Inno Setup kendisi halleder.
; ============================================================
[Run]
; 1) Uygulamayi calistir (checkbox on isaretli ise, default ON)
Filename: "{app}\{#AppLauncherBat}"; \
  Description: "{cm:RunAppSimdi}"; \
  Flags: nowait postinstall skipifsilent runascurrentuser; \
  Check: IsMainComponentSelected

; 2) Kurulum klasorunu ac (opsiyonel, default OFF)
Filename: "explorer.exe"; \
  Parameters: """{app}"""; \
  Description: "{cm:RunOpenFolder}"; \
  Flags: postinstall unchecked skipifsilent; \
  Check: IsMainComponentSelected

; 3) README'yi ac (opsiyonel, default OFF)
Filename: "{app}\README.md"; \
  Description: "{cm:RunReadMe}"; \
  Flags: postinstall unchecked skipifsilent shellexec skipifdoesntexist; \
  Check: IsMainComponentSelected

; ============================================================
;  [UninstallDelete] - Kaldirma sonrasi temizlik
; ============================================================
[UninstallDelete]
; Uygulama alt klasorleri (input, output, models, config)
Type: filesandordirs; Name: "{app}\input"
Type: filesandordirs; Name: "{app}\output"
Type: filesandordirs; Name: "{app}\models"
Type: filesandordirs; Name: "{app}\config"

; Kullanici verileri - configden izin verilmisse sil
#if UninstallRemoveUserData == "1"
Type: filesandordirs; Name: "{userappdata}\DerinOkuyucu"
#endif

; Kisa yol kalintilari
Type: filesandordirs; Name: "{group}"

; ============================================================
;  [UninstallRun] - Kaldirma oncesi log kaydi vb. (bos birakiyoruz)
; ============================================================

; ============================================================
;  [Code] - Ozel sayfalar ve mantik
;  - Dil algılama (TR/EN)
;  - API anahtari giris sayfasi (ozel TInputQueryWizardPage)
;  - .env dosyasini yazma (ssPostInstall)
;  - Eski surum algılama + otomatik kaldirma onerisi
;  - Dosya iliskilendirme refresh (SHChangeNotify)
; ============================================================
[Code]

// ========== Shell32 SHChangeNotify import (dosya iliskilendirme sonrasi refresh) ==========
const
  SHCNE_ASSOCCHANGED = $08000000;
  SHCNF_IDLIST       = $0000;
  SHCNF_FLUSH        = $1000;

function SHChangeNotify(wEventId: Cardinal; uFlags: Cardinal;
                        dwItem1: LongWord; dwItem2: LongWord): LongWord;
  external 'SHChangeNotify@shell32.dll stdcall delayload';

// ========== Sabitler (sadece scalar const desteklenir, Pascal array const YOKTUR) ==========
const
  API_KEY_COUNT = {#ApiKeyCount};

// ========== Global değişkenler ==========
// NOT: API dizileri KULLANILMIYOR. Runtime'da sabit diziler yerine,
//      ISPP indexlenmis define'lar (ApiEnvName_0..9, ApiLabelTR_0..9, vb.)
//      kullanilarak for donguleri derleme zamaninda ACIYOR (#if ile).
//      Boylece Pascal syntax array/const kısıtlamaları tamamen atlanmış olur.
var
  CurLangIsTR: Boolean;
  APIPage: TInputQueryWizardPage;
  APISkip: TCheckbox;
  APIInitialized: Boolean;

// ========== Dil Yardimcilari ==========
procedure InitCurrentLang;
var
  lng: String;
begin
  lng := ActiveLanguage;
  CurLangIsTR := (CompareText(lng, 'turkish') = 0);
end;

function S_(const TRStr, ENStr: String): String;
begin
  if CurLangIsTR then Result := TRStr else Result := ENStr;
end;

// Dil eventlerini her defasinda tekrar al
procedure CurPageChanged(CurPageID: Integer);
begin
  InitCurrentLang;
end;

function InitializeSetup(): Boolean;
begin
  InitCurrentLang;
  Result := True;
end;

// Kaldirici icin
function InitializeUninstall(): Boolean;
begin
  InitCurrentLang;
  Result := True;
end;

// ========== Component / Task Check Yardimcilari ==========
function IsMainComponentSelected(): Boolean;
begin
  Result := IsComponentSelected('main');
end;

function FileAssocWanted(): Boolean;
begin
  Result := IsComponentSelected('associations') and IsTaskSelected('fileassoc');
end;

// ========== API Anahtari Sayfasi (SIFIR HARDCODE) ==========
// ONEMLI: Bu bolumde ARRAY KULLANILMAZ. Inno Setup Pascal Script'in
//   'const array' ve 'static var array' kisitlamalarindan kacinmak icin,
//   ISPP indexlenmis define'lar (ApiEnvName_0..9, ApiLabelTR_0..9, vb.)
//   ile her API alanı TEK TEK uretılır (#if ile derleme zamani acilimi).
procedure CreateAPIPage;
var
  DummyEdit: Integer;
begin
  if APIInitialized then Exit;
  APIInitialized := True;

  InitCurrentLang;

  if CurLangIsTR then begin
    APIPage := CreateInputQueryPage(wpSelectDir,
      '{#TR_WIZARD_API_CONFIG_TITLE}',
      '{#TR_WIZARD_API_CONFIG_SUBTITLE}',
      '{#TR_WIZARD_API_CONFIG_DESCRIPTION}');
  end else begin
    APIPage := CreateInputQueryPage(wpSelectDir,
      '{#EN_WIZARD_API_CONFIG_TITLE}',
      '{#EN_WIZARD_API_CONFIG_SUBTITLE}',
      '{#EN_WIZARD_API_CONFIG_DESCRIPTION}');
  end;

  // === 1) API alanlarini tek tek ekle (S_ helper TR/EN secimini yapar) ===
  #if ApiKeyCount >= 1
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_0}', '{#ApiLabelEN_0}'), ('{#ApiIsPassword_0}' = 'True'));
  #endif
  #if ApiKeyCount >= 2
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_1}', '{#ApiLabelEN_1}'), ('{#ApiIsPassword_1}' = 'True'));
  #endif
  #if ApiKeyCount >= 3
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_2}', '{#ApiLabelEN_2}'), ('{#ApiIsPassword_2}' = 'True'));
  #endif
  #if ApiKeyCount >= 4
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_3}', '{#ApiLabelEN_3}'), ('{#ApiIsPassword_3}' = 'True'));
  #endif
  #if ApiKeyCount >= 5
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_4}', '{#ApiLabelEN_4}'), ('{#ApiIsPassword_4}' = 'True'));
  #endif
  #if ApiKeyCount >= 6
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_5}', '{#ApiLabelEN_5}'), ('{#ApiIsPassword_5}' = 'True'));
  #endif
  #if ApiKeyCount >= 7
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_6}', '{#ApiLabelEN_6}'), ('{#ApiIsPassword_6}' = 'True'));
  #endif
  #if ApiKeyCount >= 8
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_7}', '{#ApiLabelEN_7}'), ('{#ApiIsPassword_7}' = 'True'));
  #endif
  #if ApiKeyCount >= 9
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_8}', '{#ApiLabelEN_8}'), ('{#ApiIsPassword_8}' = 'True'));
  #endif
  #if ApiKeyCount >= 10
    DummyEdit := APIPage.Add(S_('{#ApiLabelTR_9}', '{#ApiLabelEN_9}'), ('{#ApiIsPassword_9}' = 'True'));
  #endif

  // === 2) Hint (yardım URL'leri) tek tek ata ===
  #if ApiKeyCount >= 1
    if Assigned(APIPage.Edits[0]) then begin
      APIPage.Edits[0].ShowHint := True;
      if '{#ApiHelpHint_0}' <> '' then
        APIPage.Edits[0].Hint := '{#ApiHelpHint_0}';
    end;
  #endif
  #if ApiKeyCount >= 2
    if Assigned(APIPage.Edits[1]) then begin
      APIPage.Edits[1].ShowHint := True;
      if '{#ApiHelpHint_1}' <> '' then
        APIPage.Edits[1].Hint := '{#ApiHelpHint_1}';
    end;
  #endif
  #if ApiKeyCount >= 3
    if Assigned(APIPage.Edits[2]) then begin
      APIPage.Edits[2].ShowHint := True;
      if '{#ApiHelpHint_2}' <> '' then
        APIPage.Edits[2].Hint := '{#ApiHelpHint_2}';
    end;
  #endif
  #if ApiKeyCount >= 4
    if Assigned(APIPage.Edits[3]) then begin
      APIPage.Edits[3].ShowHint := True;
      if '{#ApiHelpHint_3}' <> '' then
        APIPage.Edits[3].Hint := '{#ApiHelpHint_3}';
    end;
  #endif
  #if ApiKeyCount >= 5
    if Assigned(APIPage.Edits[4]) then begin
      APIPage.Edits[4].ShowHint := True;
      if '{#ApiHelpHint_4}' <> '' then
        APIPage.Edits[4].Hint := '{#ApiHelpHint_4}';
    end;
  #endif
  #if ApiKeyCount >= 6
    if Assigned(APIPage.Edits[5]) then begin
      APIPage.Edits[5].ShowHint := True;
      if '{#ApiHelpHint_5}' <> '' then
        APIPage.Edits[5].Hint := '{#ApiHelpHint_5}';
    end;
  #endif
  #if ApiKeyCount >= 7
    if Assigned(APIPage.Edits[6]) then begin
      APIPage.Edits[6].ShowHint := True;
      if '{#ApiHelpHint_6}' <> '' then
        APIPage.Edits[6].Hint := '{#ApiHelpHint_6}';
    end;
  #endif
  #if ApiKeyCount >= 8
    if Assigned(APIPage.Edits[7]) then begin
      APIPage.Edits[7].ShowHint := True;
      if '{#ApiHelpHint_7}' <> '' then
        APIPage.Edits[7].Hint := '{#ApiHelpHint_7}';
    end;
  #endif
  #if ApiKeyCount >= 9
    if Assigned(APIPage.Edits[8]) then begin
      APIPage.Edits[8].ShowHint := True;
      if '{#ApiHelpHint_8}' <> '' then
        APIPage.Edits[8].Hint := '{#ApiHelpHint_8}';
    end;
  #endif
  #if ApiKeyCount >= 10
    if Assigned(APIPage.Edits[9]) then begin
      APIPage.Edits[9].ShowHint := True;
      if '{#ApiHelpHint_9}' <> '' then
        APIPage.Edits[9].Hint := '{#ApiHelpHint_9}';
    end;
  #endif

  // === 3) Skip checkbox - her zaman son editin altina yerlesir ===
  if Assigned(APIPage)
     and Assigned(APIPage.Edits[{#ApiKeyCount}-1]) then begin
    APISkip := TCheckbox.Create(APIPage.Surface);
    APISkip.Parent := APIPage.Surface;
    APISkip.Top := APIPage.Edits[{#ApiKeyCount}-1].Top
                 + APIPage.Edits[{#ApiKeyCount}-1].Height
                 + ScaleY(20);
    APISkip.Left := ScaleX(10);
    APISkip.Width := APIPage.SurfaceWidth - ScaleX(20);
    APISkip.Caption := S_('{#TR_WIZARD_API_CONFIG_SKIP}', '{#EN_WIZARD_API_CONFIG_SKIP}');
    APISkip.Checked := False;
  end;
end;

procedure InitializeWizard;
begin
  InitCurrentLang;
#if FeatureApiKeyConfig == "1"
  CreateAPIPage;
#endif
end;

// ========== .env dosyasini yaz (kurulum sonu - ssPostInstall) ==========
function WriteEnvFile(): Boolean;
var
  envPath: String;
  i: Integer;
  val: String;
  line: String;
  content: String;
  appFolder: String;
  F: Integer;
begin
  Result := True;

#if FeatureApiKeyConfig != "1"
  Exit;
#endif

  if not Assigned(APISkip) then Exit;
  if APISkip.Checked then Exit;

  appFolder := ExpandConstant('{app}');
  if not DirExists(appFolder) then begin
    Result := False;
    Exit;
  end;

  envPath := appFolder + '\.env';

  // Header
  content := '';
  content := content + '# Derin Okuyucu - Ortam Degiskenleri' + #13#10;
  content := content + '# Deep Reader - Environment variables' + #13#10;
  content := content + '# Bu dosya kurulum sihirbazi tarafindan olusturuldu.' + #13#10;
  content := content + '# Generated by setup wizard.' + #13#10;
  content := content + '' + #13#10;

  // API anahtarlari tek tek (ISPP loop substitution)
  #if ApiKeyCount >= 1
    if Assigned(APIPage) and Assigned(APIPage.Edits[0]) then begin
      val := Trim(APIPage.Edits[0].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_0}=' + val;
      end else begin
        line := '# {#ApiEnvName_0}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 2
    if Assigned(APIPage) and Assigned(APIPage.Edits[1]) then begin
      val := Trim(APIPage.Edits[1].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_1}=' + val;
      end else begin
        line := '# {#ApiEnvName_1}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 3
    if Assigned(APIPage) and Assigned(APIPage.Edits[2]) then begin
      val := Trim(APIPage.Edits[2].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_2}=' + val;
      end else begin
        line := '# {#ApiEnvName_2}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 4
    if Assigned(APIPage) and Assigned(APIPage.Edits[3]) then begin
      val := Trim(APIPage.Edits[3].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_3}=' + val;
      end else begin
        line := '# {#ApiEnvName_3}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 5
    if Assigned(APIPage) and Assigned(APIPage.Edits[4]) then begin
      val := Trim(APIPage.Edits[4].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_4}=' + val;
      end else begin
        line := '# {#ApiEnvName_4}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 6
    if Assigned(APIPage) and Assigned(APIPage.Edits[5]) then begin
      val := Trim(APIPage.Edits[5].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_5}=' + val;
      end else begin
        line := '# {#ApiEnvName_5}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 7
    if Assigned(APIPage) and Assigned(APIPage.Edits[6]) then begin
      val := Trim(APIPage.Edits[6].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_6}=' + val;
      end else begin
        line := '# {#ApiEnvName_6}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 8
    if Assigned(APIPage) and Assigned(APIPage.Edits[7]) then begin
      val := Trim(APIPage.Edits[7].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_7}=' + val;
      end else begin
        line := '# {#ApiEnvName_7}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 9
    if Assigned(APIPage) and Assigned(APIPage.Edits[8]) then begin
      val := Trim(APIPage.Edits[8].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_8}=' + val;
      end else begin
        line := '# {#ApiEnvName_8}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif
  #if ApiKeyCount >= 10
    if Assigned(APIPage) and Assigned(APIPage.Edits[9]) then begin
      val := Trim(APIPage.Edits[9].Text);
      if val <> '' then begin
        line := '{#ApiEnvName_9}=' + val;
      end else begin
        line := '# {#ApiEnvName_9}=your_key_here';
      end;
      content := content + line + #13#10;
    end;
  #endif

  content := content + #13#10;

  // UTF-8 BOM'siz dosya yaz
  Result := SaveStringToFile(envPath, content, False);

  if (not Result) and (CurLangIsTR) then begin
    MsgBox('{#TR_WIZARD_ERROR_WRITE_ENV}', mbError, MB_OK);
  end else if not Result then begin
    MsgBox('{#EN_WIZARD_ERROR_WRITE_ENV}', mbError, MB_OK);
  end;
end;

// ========== Adim degisimlerinde calisan mantik ==========
// TEK BIR CurStepChanged - Onceki cift tanimlama HATASINI DUZELTTIK
procedure CurStepChanged(CurStep: TSetupStep);
begin
  InitCurrentLang;

  if CurStep = ssInstall then begin
    // Install oncesi son dil kontrolu
    InitCurrentLang;
  end
  else if CurStep = ssPostInstall then begin
    // .env yaz (kurulan uygulamaya ait klasorler mevcut)
    WriteEnvFile;
    // Dosya iliskilendirme ikonlarini yenile (Windows shell)
    if FileAssocWanted then begin
      try
        SHChangeNotify(SHCNE_ASSOCCHANGED,
          Cardinal(SHCNF_IDLIST or SHCNF_FLUSH), 0, 0);
      except
        // ignor et - kritik degil, Windows yeniden baslatinca zaten duzelir
      end;
    end;
  end;
end;

// ========== Eski surum algilama + kaldirma onerisi ==========
function GetUninstallStringFromRoot(RootKey: Integer; var OutStr: String): Boolean;
var
  SubPath: String;
begin
  Result := False;
  SubPath := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppIdCode}_is1';
  if RegQueryStringValue(RootKey, SubPath, 'UninstallString', OutStr) then begin
    Result := True;
    Exit;
  end;
  if RegQueryStringValue(RootKey, SubPath, 'QuietUninstallString', OutStr) then begin
    Result := True;
    Exit;
  end;
end;

function GetAnyUninstallString(): String;
var
  s: String;
begin
  Result := '';
  s := '';
  if GetUninstallStringFromRoot(HKLM, s) then begin
    Result := s;
    Exit;
  end;
  s := '';
  if GetUninstallStringFromRoot(HKCU, s) then begin
    Result := s;
    Exit;
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  ResultCode: Integer;
  UninstallStr: String;
  ExePart: String;
  Params: String;
  Prompt: String;
begin
  Result := True;
  InitCurrentLang;

  // Welcome sayfasinda - eski surum var mi kontrol et
  if CurPageID = wpWelcome then begin
    UninstallStr := GetAnyUninstallString;
    if UninstallStr <> '' then begin
      if CurLangIsTR then
        Prompt := '{#TR_WIZARD_INFO_OLD_VERSION}'
      else
        Prompt := '{#EN_WIZARD_INFO_OLD_VERSION}';
      if MsgBox(Prompt, mbConfirmation, MB_YESNO) = IDYES then begin
        // UninstallString: "C:\...\unins000.exe" /SILENT  (ya da /VERYSILENT)
        // Exec 2 arguman alir: program ve parametreler
        if Pos(' ', Trim(UninstallStr)) > 0 then begin
          if Copy(UninstallStr, 1, 1) = '"' then begin
            // Tirnakli form: "exe" params
            Delete(UninstallStr, 1, 1);
            ExePart := Copy(UninstallStr, 1, Pos('"', UninstallStr)-1);
            Delete(UninstallStr, 1, Length(ExePart)+2);
            Params := Trim(UninstallStr);
          end else begin
            // Ilk space'ten ayir
            ExePart := Copy(UninstallStr, 1, Pos(' ', UninstallStr)-1);
            Params := Trim(Copy(UninstallStr, Length(ExePart)+1, Length(UninstallStr)));
          end;
        end else begin
          ExePart := UninstallStr;
          Params := '';
        end;
        if (Params = '') then Params := '/SILENT /NORESTART';
        if ExePart <> '' then begin
          Exec(ExePart, Params, '', SW_SHOW, ewWaitUntilTerminated, ResultCode);
        end;
      end;
    end;
  end;
end;


// ========== Kaldirici onay (ozellestirilmis) ==========
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then begin
    InitCurrentLang;
    // Varsayilan Inno onayi yeterli, ek onay istemiyoruz
    // Istersen burada kullanici verilerini silme sorusu eklenebilir
  end;
end;

// ========== Sonuc: Deinitialize ==========
procedure DeinitializeSetup;
begin
  // Gerekirse cleanup yap
end;
