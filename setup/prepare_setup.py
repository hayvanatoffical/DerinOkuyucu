"""
Derin Okuyucu - Setup Config -> Inno Setup Generator
======================================================
- setup_config.json'u doğrular (schema check)
- Zero hardcode: tum sabitler JSON'dan gelir
- ISPP uyumlu #define "NAME" "VALUE" formatinda uretir
- API anahtar sayisi/env isimleri: JSON'dan otomatik pascal array olarak uretir
- File associations: Check + Components filtreleri eklenmis sekilde uretir
- Tum ciktilar: generated_*.iss (BOM'lu UTF-8, Inno Setup 6 bunu dogru okur)
"""
import json
import os
import sys
from typing import Any, Dict, List

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "setup_config.json")
OUTPUT_DEFINES = os.path.join(SCRIPT_DIR, "generated_defines.iss")
OUTPUT_FILE_ASSOC = os.path.join(SCRIPT_DIR, "generated_file_assoc.iss")
OUTPUT_DIRS = os.path.join(SCRIPT_DIR, "generated_dirs.iss")
OUTPUT_API_CONSTS = os.path.join(SCRIPT_DIR, "generated_api_consts.iss")
OUTPUT_LANG_STRINGS_TR = os.path.join(SCRIPT_DIR, "generated_lang_strings_tr.iss")
OUTPUT_LANG_STRINGS_EN = os.path.join(SCRIPT_DIR, "generated_lang_strings_en.iss")
OUTPUT_USERDATA_DIRS = os.path.join(SCRIPT_DIR, "generated_userdata_dirs.iss")

REQUIRED_TOP_LEVEL_KEYS = [
    "app", "paths", "features", "uninstall", "api_keys",
    "directories", "components", "tasks", "languages"
]

REQUIRED_APP_KEYS = [
    "name", "name_en", "version", "publisher", "publisher_en",
    "default_install_dir", "app_id", "output_base_filename",
    "launcher_bat", "wizard_size_percent", "app_mutex_name"
]

REQUIRED_PATHS_KEYS = ["source_root", "python_subdir", "ffmpeg_subdir", "src_subdir", "output_exe_dir"]


# ------------------------------------------------------------------
# Escaping helpers - Inno Setup ve ISPP uyumlu
# ------------------------------------------------------------------
def esc_iss_value(s: Any) -> str:
    # Inno Setup [Setup]/#define value icin kacis: sadece \ ve ".
    # Burada ISPP #define icindeyiz, {} lari ExpandConstant etmez derleme
    # zamaninda, onlari oldugu gibi birakmaliyiz ({autopf} gibi).
    if s is None:
        return ""
    ss = str(s)
    ss = ss.replace("\\", "\\\\")
    ss = ss.replace("\"", "\\\"")
    ss = ss.replace("'", "''")
    return ss


def esc_registry_value(s: Any) -> str:
    # [Registry] ValueData icin kacis - Inno Setup bunu ExpandConstant yapiyor.
    # ValueData syntaxinda icerideki tek tirnaklari escape etmeye gerek yok,
    # ancak {} oldugu gibi kalir.
    if s is None:
        return ""
    return str(s)


def validate_config(data: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    for k in REQUIRED_TOP_LEVEL_KEYS:
        if k not in data:
            errors.append(f"Top-level key eksik: '{k}'")
    if "app" in data:
        for k in REQUIRED_APP_KEYS:
            if k not in data["app"]:
                errors.append(f"app.{k} eksik")
    if "paths" in data:
        for k in REQUIRED_PATHS_KEYS:
            if k not in data["paths"]:
                errors.append(f"paths.{k} eksik")
    if "api_keys" in data:
        if not isinstance(data["api_keys"], list):
            errors.append("api_keys bir ARRAY (liste) olmali (object degil)")
        else:
            for i, ak in enumerate(data["api_keys"]):
                for req in ("env_name", "label_tr", "label_en"):
                    if req not in ak:
                        errors.append(f"api_keys[{i}].{req} eksik")
    if "languages" in data:
        for lng in ("tr", "en"):
            if lng not in data["languages"]:
                errors.append(f"languages.{lng} eksik")
                continue
            for sec in ("wizard", "messages"):
                if sec not in data["languages"][lng]:
                    errors.append(f"languages.{lng}.{sec} eksik")
    if "features" in data and "file_associations" in data["features"]:
        fa = data["features"]["file_associations"]
        if "extensions" not in fa or not isinstance(fa["extensions"], list):
            errors.append("features.file_associations.extensions array olmali")
        else:
            for i, ext in enumerate(fa["extensions"]):
                for req in ("ext", "prog_id", "description", "description_en"):
                    if req not in ext:
                        errors.append(f"file_associations.extensions[{i}].{req} eksik")
    return errors


# ------------------------------------------------------------------
# Write generators
# ------------------------------------------------------------------
def write_defines(data: Dict[str, Any], out) -> None:
    app = data["app"]
    paths = data["paths"]
    features = data["features"]
    uninstall = data["uninstall"]
    tasks = data.get("tasks", {})
    comps = data.get("components", {})

    lines: List[str] = [
        "; ============================================================",
        "; AUTO-GENERATED from setup_config.json  --  DO NOT EDIT BY HAND",
        "; Run: python prepare_setup.py   (veya KurulumuDerle.bat)",
        "; ============================================================",
        "",
    ]

    def D(name: str, val: Any) -> None:
        v = esc_iss_value(val)
        lines.append(f'#define {name} "{v}"')

    D("AppName",                  app["name"])
    D("AppNameEN",                app["name_en"])
    D("AppVersion",               app["version"])
    D("AppPublisher",             app["publisher"])
    D("AppPublisherEN",           app["publisher_en"])
    D("AppURL",                   app.get("url", ""))
    D("AppSupportURL",            app.get("support_url", ""))
    D("AppUpdatesURL",            app.get("updates_url", ""))
    D("AppExeName",               app.get("exe_name", app["name"] + ".exe"))
    D("AppLauncherBat",           app["launcher_bat"])
    D("DefaultDirName",           app["default_install_dir"])
    D("DefaultDirNameEN",         app.get("default_install_dir_en", app["default_install_dir"]))
    # AppId icin [Setup] direktifi {{..}} (constant olarak algilanmasin),
    # [Code] tarafinda registry yolu icin ise tek {..} (raw) lazim.
    _aid = app["app_id"]
    if _aid.startswith("{") and not _aid.startswith("{{"):
        lines.append(f'#define AppId "{{{_aid}"')       # [Setup]  icin: {{..}}
        lines.append(f'#define AppIdCode "{_aid}"')     # [Code]   icin:  {..}
    else:
        D("AppId", _aid)
        lines.append(f'#define AppIdCode "{esc_iss_value(_aid)}"')
    D("MinVersion",               app.get("minimum_windows_version", "6.1sp1"))
    D("OutputDir",                app.get("output_dir", "Output"))
    D("OutputBaseFilename",       app["output_base_filename"])
    D("Compression",              app.get("compression", "lzma2/ultra64"))
    lines.append(f'#define SolidCompression       "{"yes" if app.get("solid_compression", True) else "no"}"')
    D("SetupIconFile",            app.get("setup_icon_filename", ""))
    D("UninstallIconFile",        app.get("uninstall_icon_filename", ""))
    D("WizardImageSmallFile",     app.get("wizard_image_small", ""))
    D("WizardImageFile",          app.get("wizard_image_completed", ""))
    D("PrivilegesRequired",       app.get("privileges_required", "admin"))
    lines.append(f'#define WizardSizePercent      {int(app.get("wizard_size_percent", 85))}')
    D("AppMutexName",             app.get("app_mutex_name", app["name"] + "_AppMutex"))
    lines.append("")

    D("SourceRoot",               paths["source_root"])
    D("PythonSubdir",             paths["python_subdir"])
    D("FfmpegSubdir",             paths["ffmpeg_subdir"])
    D("AssetsSubdir",             paths.get("assets_subdir", "assets"))
    D("SrcSubdir",                paths["src_subdir"])
    D("OutputExeDir",             paths["output_exe_dir"])
    lines.append("")

    def F(name: str, b: bool) -> None:
        lines.append(f'#define {name} "{"1" if b else "0"}"')
    F("FeatureDesktopShortcut",   features.get("desktop_shortcut", True))
    F("FeatureStartMenuShortcut", features.get("start_menu_shortcut", True))
    F("FeatureFileAssoc",         features.get("file_associations", {}).get("enabled", True))
    F("FeatureUninstall",         features.get("uninstall", True))
    F("FeatureApiKeyConfig",      features.get("api_key_config", True))
    F("FeatureAutoOpenAfter",     features.get("auto_open_after_install", True))
    lines.append("")

    D("UninstallDisplayName",     uninstall.get("display_name", app["name"]))
    D("UninstallDisplayNameEN",   uninstall.get("display_name_en", app.get("name_en", app["name"])))
    D("UninstallPublisher",       uninstall.get("publisher", app["publisher"]))
    D("UninstallPublisherEN",     uninstall.get("publisher_en", app.get("publisher_en", app["publisher"])))
    D("UninstallHelpLink",        uninstall.get("help_link", ""))
    D("UninstallURLUpdateInfo",   uninstall.get("url_update_info", ""))
    D("UninstallComments",        uninstall.get("comments", ""))
    D("UninstallCommentsEN",      uninstall.get("comments_en", ""))
    lines.append(f'#define UninstallRemoveUserData "{"1" if uninstall.get("remove_user_data_on_uninstall", False) else "0"}"')
    lines.append("")

    # tasks defaults
    dt = tasks.get("desktopicon", {}).get("default_checked", False)
    ft = tasks.get("fileassoc", {}).get("default_checked", False)
    lines.append(f'#define TaskDesktopIconDefault "{"checked" if dt else "unchecked"}"')
    lines.append(f'#define TaskFileAssocDefault   "{"checked" if ft else "unchecked"}"')
    lines.append("")

    # tasks custom messages (cm) — zero-hardcode, JSON'dan gelir
    # [Tasks] icinde {cm:CreateDesktopIcon}, {cm:AdditionalIcons}, {cm:AssocFileProgram}
    # olarak kullanilir. Istediğin gibi override edebilirsin.
    dicon = tasks.get("desktopicon", {})
    fassoc = tasks.get("fileassoc", {})
    D("TR_TASKS_DESKTOPICON_NAME",  dicon.get("name_tr",  "Masaustu kisayol"))
    D("EN_TASKS_DESKTOPICON_NAME",  dicon.get("name_en",  "Desktop shortcut"))
    D("TR_TASKS_DESKTOPICON_GROUP", dicon.get("group_tr", "Ekstra kisayollar:"))
    D("EN_TASKS_DESKTOPICON_GROUP", dicon.get("group_en", "Additional icons:"))
    D("TR_TASKS_FILEASSOC_NAME",    fassoc.get("name_tr", "Dosya iliskilendir"))
    D("EN_TASKS_FILEASSOC_NAME",    fassoc.get("name_en", "Associate files"))
    lines.append("")

    # component names for CustomMessages (already handwritten in .iss main)
    lines.append("; ---- Component names (only reference, CustomMessages in .iss) ----")
    for cname, cval in comps.items():
        lines.append(f'; Component[{cname}] TR={cval.get("name_tr","")}  EN={cval.get("name_en","")}')
    lines.append("")

    out.write("\n".join(lines) + "\n")


def write_file_assoc(data: Dict[str, Any], out) -> None:
    """
    [Registry] satirlarini uretir.
    - Components: associations (bilesen secilmezse hic yazilmaz)
    - Check: IsTaskSelected('fileassoc') (task secilmezse yazilmaz)
    - Languages filtresi YOK (cunku prog_id/value hem TR hem EN icin ayni)
    - Per-language description: key basina Languages: turkish/english yazilir,
      fakat bu kez 2 kez degil 1 kez (ProgID default value, dil bagimli) -
      ancak Windows 1 tane tutar, biz EN varsayilan kabul ederiz,
      alternatif olarak farkli prog_id kullanmak gerekir, onu yapmiyoruz.
    """
    fa = data["features"]["file_associations"]
    launcher = data["app"]["launcher_bat"]
    python_subdir = data["paths"]["python_subdir"]

    lines: List[str] = [
        "; ============================================================",
        "; AUTO-GENERATED [Registry] - file associations",
        "; Components: associations + Check: IsTaskSelected('fileassoc')",
        "; ============================================================",
        "",
        "[Registry]",
    ]

    for ext_entry in fa["extensions"]:
        ext     = ext_entry["ext"]
        desc_tr = esc_registry_value(ext_entry["description"])
        desc_en = esc_registry_value(ext_entry["description_en"])
        prog_id = esc_registry_value(ext_entry["prog_id"])
        icon_idx = int(ext_entry.get("icon_index", 0))

        lines.append(f"; --- {ext} ---")

        # 1) .ext -> prog_id (dilden bagimsiz)
        lines.append(
            'Root: HKCU; Subkey: "Software\\Classes\\' + ext + '"; '
            'ValueType: string; ValueName: ""; ValueData: "' + prog_id + '"; '
            "Flags: uninsdeletevalue; "
            "Components: associations; "
            "Check: FileAssocWanted"
        )

        # 2) prog_id default description TR (dilsel secimde uygula)
        lines.append(
            'Root: HKCU; Subkey: "Software\\Classes\\' + prog_id + '"; '
            'ValueType: string; ValueName: ""; ValueData: "' + desc_tr + '"; '
            "Flags: uninsdeletekey; "
            "Languages: turkish; "
            "Components: associations; "
            "Check: FileAssocWanted"
        )
        # 2b) prog_id default description EN
        lines.append(
            'Root: HKCU; Subkey: "Software\\Classes\\' + prog_id + '"; '
            'ValueType: string; ValueName: ""; ValueData: "' + desc_en + '"; '
            "Flags: uninsdeletekey; "
            "Languages: english; "
            "Components: associations; "
            "Check: FileAssocWanted"
        )

        # 3) shell\open\command -> "{app}\launcher.bat" "%1"
        #    Inno Setup Registry ValueData icinde {app} ExpandConstant edilir.
        #    Komut satirinda batch + arguman: "C:\Program Files\X\Bat" "path"
        #    ValueData="""{app}\bat"" ""%1"""  -> Inno bunu parse eder
        command = f'"{{{{app}}}}\\{launcher}" "%1"'
        # Yukarida {{{{app}}}} -> ISPP asamasinda {{app}} haline gelir, sonra
        # Inno Setup runtime {app} olarak expand eder.
        lines.append(
            'Root: HKCU; Subkey: "Software\\Classes\\' + prog_id + '\\shell\\open\\command"; '
            'ValueType: string; ValueName: ""; '
            'ValueData: """{{app}}\\' + launcher + '"" ""%1"""; '
            "Flags: uninsdeletekey; "
            "Components: associations; "
            "Check: FileAssocWanted"
        )

        # 4) DefaultIcon: {app}\python\python.exe,0 (bat ikonu olmaz,
        #    Python ikonu daha profesyonel gorunur)
        icon_path = f'"{{{{app}}}}\\{python_subdir}\\python.exe"'
        lines.append(
            'Root: HKCU; Subkey: "Software\\Classes\\' + prog_id + '\\DefaultIcon"; '
            'ValueType: string; ValueName: ""; '
            'ValueData: "{{app}}\\' + python_subdir + '\\python.exe,' + str(icon_idx) + '"; '
            "Flags: uninsdeletekey; "
            "Components: associations; "
            "Check: FileAssocWanted"
        )

        lines.append("")

    # SHChangeNotify() çağırılması için kalsın (Inno Setup dosya ilişkisi sonrası otomatik çağırmaz)
    lines.append("; Refresh Windows icon cache after install is handled in [Code]")
    lines.append("")

    out.write("\n".join(lines) + "\n")


def write_dirs(data: Dict[str, Any], out) -> None:
    dirs = data["directories"]["create"]
    lines: List[str] = [
        "; ============================================================",
        "; AUTO-GENERATED [Dirs] - application subfolders",
        "; ============================================================",
        "",
        "[Dirs]",
    ]
    for d in dirs:
        lines.append(f'Name: "{{app}}\\{esc_iss_value(d)}"; Flags: uninsalwaysuninstall')
    lines.append("")
    out.write("\n".join(lines) + "\n")


def write_userdata_dirs(data: Dict[str, Any], out) -> None:
    userdirs = data["directories"].get("create_userdata", [])
    lines: List[str] = [
        "; ============================================================",
        "; AUTO-GENERATED [Dirs] - userdata folders (e.g. %AppData%\\DerinOkuyucu)",
        "; ============================================================",
        "",
    ]
    if not userdirs:
        lines.append("; (no userdata dirs configured)")
    for ud in userdirs:
        lines.append(f'Name: "{esc_iss_value(ud)}"')
    lines.append("")
    out.write("\n".join(lines) + "\n")


def write_api_consts(data: Dict[str, Any], out) -> None:
    # API key metadata: [Code] tarafinda DINAMIK dizilere (var) runtime'da atanir.
    # Neden: Inno Setup Pascal Script 'const' blokta ARRAY sabitlerini DESTEKLEMEZ.
    #   Bu yuzden her API anahtari icin AYRI AYRI indexlenmis ISPP define uretiriz,
    #   [Code] tarafinda ise InitializeSetup() icinde SetLength + tek tek atama yapariz.
    api_keys = data["api_keys"]
    n = len(api_keys)
    lines: List[str] = [
        "; ============================================================",
        "; AUTO-GENERATED - API key metadata for [Code]",
        "; Zero hardcode: sayisi ve isimleri JSON'dan gelir",
        "; ============================================================",
        "",
        f"#define ApiKeyCount {n}",
        "",
        "; ---- Indexlenmis tekil defines (her API anahtari icin ayri satir) ----",
        "; [Code] InitializeSetup icinde kullanim:",
        ";   SetLength(API_ENV_NAMES, {#ApiKeyCount});",
        ";   API_ENV_NAMES[0] := {#ApiEnvName_0};",
        ";   API_ENV_NAMES[1] := {#ApiEnvName_1}; ...",
        "",
    ]

    for i, ak in enumerate(api_keys):
        env_name = esc_iss_value(ak["env_name"])
        is_pw    = "True" if ak.get("password", False) else "False"
        lbl_tr   = esc_iss_value(ak["label_tr"])
        lbl_en   = esc_iss_value(ak["label_en"])
        hint     = esc_iss_value(ak.get("help_tr", "") or ak.get("help_en", ""))
        # ONEMLI: String turundeki defines'larda UCLU TIRNAK kullaniyoruz:
        #   #define X """value"""    =>    {#X} genislediginde "value" (PASCAL STRING SABITI) olur.
        # Boylece ISS dosyasinda direkt := {#ApiEnvName_0} yazdigimizda tırnaklarla birlikte gelir.
        # Boolean defines ise oldugu gibi (True/False) ciktilanir (pascal keyword).
        lines.append(f'#define ApiEnvName_{i}      "{env_name}"')
        lines.append(f'#define ApiIsPassword_{i}   {is_pw}')
        lines.append(f'#define ApiLabelTR_{i}      "{lbl_tr}"')
        lines.append(f'#define ApiLabelEN_{i}      "{lbl_en}"')
        lines.append(f'#define ApiHelpHint_{i}     "{hint}"')
    lines.append("")

    # Legacy geriye donuk uyumluluk (tek satirli defines, kullanilmiyor ama tutalim)
    env_parts = []
    pw_parts = []
    tr_parts = []
    en_parts = []
    hint_parts = []
    for ak in api_keys:
        env_parts.append(f'"{esc_iss_value(ak["env_name"])}"')
        pw_parts.append("True" if ak.get("password", False) else "False")
        tr_parts.append(f'"{esc_iss_value(ak["label_tr"])}"')
        en_parts.append(f'"{esc_iss_value(ak["label_en"])}"')
        hint = ak.get("help_tr", "") or ak.get("help_en", "")
        hint_parts.append(f'"{esc_iss_value(hint)}"')
    lines.append("; ---- Legacy (kullanimdan kaldirildi, geriye uyumluluk) ----")
    lines.append(f'#define ApiEnvNames    {",".join(env_parts)}')
    lines.append(f'#define ApiIsPassword {",".join(pw_parts)}')
    lines.append(f'#define ApiLabelsTR   {",".join(tr_parts)}')
    lines.append(f'#define ApiLabelsEN   {",".join(en_parts)}')
    lines.append(f'#define ApiHelpHint   {",".join(hint_parts)}')
    lines.append("")
    out.write("\n".join(lines) + "\n")


def write_lang_ispp_defines(data: Dict[str, Any], lang_code: str, out) -> None:
    """
    Dil stringlerini ISPP #define formatinda uretir - Boylece
    DerinOkuyucu_Setup.iss icinde {#TR_WIZ_COMPLETE_RUN_NOW} kullanilabilir.
    Onceki format hataliydi: sadece NAME=value idi, #define ve tirnak sarti vardi.
    """
    prefix = "TR" if lang_code == "tr" else "EN"
    lng = data["languages"][lang_code]
    lines: List[str] = [
        f"; ============================================================",
        f"; AUTO-GENERATED ISPP #defines - language {lang_code.upper()}",
        f"; Kullanim: DerinOkuyucu_Setup.iss icinde {{#{prefix}_WIZ_XXX}}",
        "; ============================================================",
        "",
    ]

    def write_dict(d: Dict[str, Any], prefix_full: str) -> None:
        for k, v in d.items():
            if isinstance(v, dict):
                write_dict(v, f"{prefix_full}_{k.upper()}")
            else:
                lines.append(f'#define {prefix_full}_{k.upper()} "{esc_iss_value(v)}"')

    write_dict(lng, prefix)
    lines.append("")
    out.write("\n".join(lines) + "\n")


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
def main() -> int:
    print(f"[prepare_setup] Config: {CONFIG_PATH}")

    if not os.path.exists(CONFIG_PATH):
        print(f"[prepare_setup] HATA: Config bulunamadi: {CONFIG_PATH}")
        return 1

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"[prepare_setup] HATA: setup_config.json JSON hatasi: {e}")
            return 2

    errors = validate_config(data)
    if errors:
        print("[prepare_setup] HATA: setup_config.json schema dogrulamasi basarisiz:")
        for e in errors:
            print(f"  - {e}")
        return 3

    print(f"[prepare_setup] Config schema OK. API anahtari: {len(data['api_keys'])} adet, "
          f"file assoc: {len(data['features']['file_associations']['extensions'])} adet")

    with open(OUTPUT_DEFINES, "w", encoding="utf-8-sig") as f:
        write_defines(data, f)
        print(f"[prepare_setup] OK -> generated_defines.iss")

    with open(OUTPUT_DIRS, "w", encoding="utf-8-sig") as f:
        write_dirs(data, f)
        print(f"[prepare_setup] OK -> generated_dirs.iss")

    with open(OUTPUT_USERDATA_DIRS, "w", encoding="utf-8-sig") as f:
        write_userdata_dirs(data, f)
        print(f"[prepare_setup] OK -> generated_userdata_dirs.iss")

    with open(OUTPUT_FILE_ASSOC, "w", encoding="utf-8-sig") as f:
        write_file_assoc(data, f)
        print(f"[prepare_setup] OK -> generated_file_assoc.iss")

    with open(OUTPUT_API_CONSTS, "w", encoding="utf-8-sig") as f:
        write_api_consts(data, f)
        print(f"[prepare_setup] OK -> generated_api_consts.iss")

    with open(OUTPUT_LANG_STRINGS_TR, "w", encoding="utf-8-sig") as f:
        write_lang_ispp_defines(data, "tr", f)
        print(f"[prepare_setup] OK -> generated_lang_strings_tr.iss")

    with open(OUTPUT_LANG_STRINGS_EN, "w", encoding="utf-8-sig") as f:
        write_lang_ispp_defines(data, "en", f)
        print(f"[prepare_setup] OK -> generated_lang_strings_en.iss")

    print("[prepare_setup] TAMAM. Tum generated_*.iss dosyalari guncellendi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
