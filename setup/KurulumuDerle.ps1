# =====================================================================
#  Derin Okuyucu - PROFESYONEL Setup EXE Derleme Scripti (PowerShell)
#  Launcher: KurulumuDerle.bat (bu .ps1'i cagirir)
#  PowerShell, Batch'in aksine; & karakteri, Turkce karakter, bosluklu
#  path sorunlarini HEPSINI dogrudan cozer.
# =====================================================================
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
chcp 65001 | Out-Null

# ---------- PATH SABITLERI ----------
$ScriptDir      = Split-Path -Parent $MyInvocation.MyCommand.Path
$SetupConfig    = Join-Path $ScriptDir "setup_config.json"
$PreparePy      = Join-Path $ScriptDir "prepare_setup.py"
$MainIss        = Join-Path $ScriptDir "DerinOkuyucu_Setup.iss"
$ExpectedIss    = @(
    "generated_defines.iss","generated_api_consts.iss",
    "generated_lang_strings_tr.iss","generated_lang_strings_en.iss",
    "generated_dirs.iss","generated_userdata_dirs.iss",
    "generated_file_assoc.iss"
)

Write-Host ""
Write-Host "  ================================================================" -ForegroundColor Cyan
Write-Host "    Derin Okuyucu - Setup EXE Derleyici  (PowerShell)"           -ForegroundColor Cyan
Write-Host "    Script Dizini: $ScriptDir"                                    -ForegroundColor Gray
Write-Host "  ================================================================" -ForegroundColor Cyan
Write-Host ""

# ==================================================================
# [0/6] Python
# ==================================================================
Write-Host "[0/6] Python kontrol ediliyor..." -ForegroundColor Yellow

$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCmd) {
    Write-Host "  [HATA] Python bulunamadi." -ForegroundColor Red
    Write-Host "         Lutfen Python 3.9+ kurun: https://www.python.org/downloads/"
    Write-Host "         (Kurulum sirasinda ""Add Python to PATH"" secenegini isaretleyin)"
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
$pyver = & python --version 2>&1
Write-Host "  OK: $pyver" -ForegroundColor Green
Write-Host ""

# ==================================================================
# [1/6] setup_config.json + prepare_setup.py
# ==================================================================
Write-Host "[1/6] setup_config.json isleniyor..." -ForegroundColor Yellow

if (-not (Test-Path -LiteralPath $SetupConfig)) {
    Write-Host "  [HATA] setup_config.json bulunamadi: $SetupConfig" -ForegroundColor Red
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}

# Config dogrulama: JSON parse edelim (hataliysa burada durur)
try {
    $cfg = Get-Content -LiteralPath $SetupConfig -Raw -Encoding UTF8 | ConvertFrom-Json
} catch {
    Write-Host "  [HATA] setup_config.json GECERSIZ JSON: $_" -ForegroundColor Red
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
Write-Host "  OK: setup_config.json JSON format gecerli." -ForegroundColor Green

# prepare_setup.py calistir
Write-Host "  prepare_setup.py calistiriliyor..."
Push-Location $ScriptDir
try {
    & python $PreparePy
    if ($LASTEXITCODE -ne 0) {
        throw "prepare_setup.py exit code = $LASTEXITCODE"
    }
} catch {
    Write-Host "  [HATA] prepare_setup.py BASARISIZ: $_" -ForegroundColor Red
    Pop-Location
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
Pop-Location

# 8 adet expected iss dosyasi var mi kontrol et
$missingIss = $ExpectedIss | Where-Object { -not (Test-Path (Join-Path $ScriptDir $_)) }
if ($missingIss.Count -gt 0) {
    Write-Host "  [HATA] Beklenen generated_*.iss dosyalari EKSIK:" -ForegroundColor Red
    $missingIss | ForEach-Object { Write-Host "    - $_" -ForegroundColor Red }
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
Write-Host "  OK: Tum generated_*.iss dosyalari uretildi." -ForegroundColor Green
Write-Host ""

# ==================================================================
# [2/6] Kaynak dizinleri (configden oku, path'leri normallestir)
# ==================================================================
Write-Host "[2/6] Kaynak dizinler kontrol ediliyor..." -ForegroundColor Yellow

function Resolve-FromScriptDir($relOrAbs) {
    # Absolute ise direkt dondur, degilse ScriptDir'den relative cozumle
    if ([System.IO.Path]::IsPathRooted($relOrAbs)) { return $relOrAbs }
    return [System.IO.Path]::GetFullPath((Join-Path $ScriptDir $relOrAbs))
}

$sourceRoot   = Resolve-FromScriptDir $cfg.paths.source_root
$launcherBat  = $cfg.app.launcher_bat
$pythonSubdir = $cfg.paths.python_subdir
$srcSubdir    = Resolve-FromScriptDir $cfg.paths.src_subdir
$outputExeDir = Resolve-FromScriptDir $cfg.paths.output_exe_dir
$outBase      = "$($cfg.app.output_base_filename)_$($cfg.app.version)"
$expectedExe  = Join-Path $outputExeDir "$outBase.exe"

if (-not (Test-Path -LiteralPath $sourceRoot)) {
    Write-Host "  [HATA] Kaynak kok dizini bulunamadi: $sourceRoot" -ForegroundColor Red
    Write-Host "         _dagitim\DerinOkuyucu klasorunu hazirlayin veya setup_config.json"
    Write-Host "         icindeki paths.source_root yolunu duzeltin."
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
Write-Host "  OK: Kaynak kok    = $sourceRoot" -ForegroundColor Green

$launcherFull = Join-Path $sourceRoot $launcherBat
if (-not (Test-Path -LiteralPath $launcherFull)) {
    Write-Host "  [UYARI] Launcher bulunamadi: $launcherFull" -ForegroundColor DarkYellow
    Write-Host "         Kurulum EXE calisinca hata verebilir, ama devam ediliyor."
} else {
    Write-Host "  OK: Launcher      = $launcherFull" -ForegroundColor Green
}

$pythonExe = Join-Path $sourceRoot "$pythonSubdir\python.exe"
if (-not (Test-Path -LiteralPath $pythonExe)) {
    Write-Host "  [UYARI] Gomulu Python runtime bulunamadi: $pythonExe" -ForegroundColor DarkYellow
} else {
    Write-Host "  OK: Python runtime mevcut." -ForegroundColor Green
}

$initPy = Join-Path $srcSubdir "__init__.py"
if (-not (Test-Path -LiteralPath $initPy)) {
    Write-Host "  [UYARI] src kaynak kodu eksik: $initPy" -ForegroundColor DarkYellow
    Write-Host "         setup_config.json > paths.src_subdir yolunu kontrol edin."
} else {
    Write-Host "  OK: src kaynak kodu mevcut." -ForegroundColor Green
}
Write-Host ""

# ==================================================================
# [3/6] Inno Setup ISCC.exe ara (8 konum + PATH + winget + scoop + choco)
# ==================================================================
Write-Host "[3/6] Inno Setup ISCC.exe araniyor..." -ForegroundColor Yellow

$isccCandidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 5\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 5\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "$env:USERPROFILE\scoop\shims\ISCC.exe",
    "$env:ProgramData\chocolatey\bin\ISCC.exe"
)

$isccPath = $null
foreach ($c in $isccCandidates) {
    if (Test-Path -LiteralPath $c) { $isccPath = $c; break }
}
if (-not $isccPath) {
    $fromPath = Get-Command ISCC -ErrorAction SilentlyContinue
    if ($fromPath) { $isccPath = $fromPath.Source }
}

if (-not $isccPath) {
    Write-Host "  [HATA] Inno Setup derleyicisi (ISCC.exe) bulunamadi." -ForegroundColor Red
    Write-Host ""
    Write-Host "  Yuklemek icin (SECENEKLER):"
    Write-Host "    1) Resmi web:     https://jrsoftware.org/isdl.php"
    Write-Host "    2) winget:        winget install JRSoftware.InnoSetup"
    Write-Host "    3) Chocolatey:    choco install innosetup"
    Write-Host "    4) Scoop:         scoop install innosetup"
    Write-Host ""
    Write-Host "  Onerilen: winget komutunu YONETICI PowerShell'de calistirin."
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
Write-Host "  OK: ISCC bulundu:  $isccPath" -ForegroundColor Green
Write-Host ""

# ==================================================================
# [4/6] Turkish.isl dil paketi kontrol (zorunlu degil, ama guzel olur)
# ==================================================================
Write-Host "[4/6] Turkce dil paketi (Turkish.isl) kontrol ediliyor..." -ForegroundColor Yellow

$innoRoot        = Split-Path -Parent $isccPath
$innoTurkishIsl  = Join-Path $innoRoot        "Languages\Turkish.isl"
$localTurkishIsl = Join-Path $ScriptDir       "Languages\Turkish.isl"

$foundTurkish = $false
if (Test-Path -LiteralPath $innoTurkishIsl)  { $foundTurkish = $true; Write-Host "  OK: Inno Setup Compiler\Languages\Turkish.isl mevcut." -ForegroundColor Green }
if (Test-Path -LiteralPath $localTurkishIsl) { $foundTurkish = $true; Write-Host "  OK: setup\Languages\Turkish.isl mevcut."                -ForegroundColor Green }

if (-not $foundTurkish) {
    Write-Host "  [UYARI] Turkish.isl dil paketi BULUNAMADI." -ForegroundColor DarkYellow
    Write-Host "         Turkce arayuz gorunmeyebilir, English fallback kullanilacak."
    Write-Host "         Duzeltme yollari:"
    Write-Host "           a) Inno Setup kurarken 'Additional Languages' secenegini isaretle,"
    Write-Host "           b) Veya bu dosyayi kopyala -> setup\Languages\Turkish.isl :"
    Write-Host "              https://raw.githubusercontent.com/jrsoftware/issrc/main/Files/Languages/Turkish.isl"
}
Write-Host ""

# ==================================================================
# [5/6] ISCC Derleme
# ==================================================================
Write-Host "[5/6] Derleme basliyor..." -ForegroundColor Yellow
Write-Host "  Setup scripti : $MainIss"
Write-Host "  Cikti dizini  : $outputExeDir"
Write-Host "  Beklenen EXE  : $expectedExe"
Write-Host ""

if (-not (Test-Path -LiteralPath $outputExeDir)) {
    New-Item -ItemType Directory -Path $outputExeDir -Force | Out-Null
}

$scriptDirNoSlash = $ScriptDir.TrimEnd('\', '/')
$isccArgs = @(
    "/DSETUP_SCRIPT_DIR=`"$scriptDirNoSlash`"",
    "`"$MainIss`""
)

Push-Location $ScriptDir
try {
    & $isccPath @isccArgs
    $compileErr = $LASTEXITCODE
} catch {
    Write-Host "  [HATA] ISCC cagirilirken ISTISNA: $_" -ForegroundColor Red
    Pop-Location
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
Pop-Location
Write-Host ""

# ==================================================================
# [6/6] Sonuc dogrulama
# ==================================================================
Write-Host "[6/6] Sonuclar kontrol ediliyor..." -ForegroundColor Yellow

if (Test-Path -LiteralPath $expectedExe) {
    $fi = Get-Item -LiteralPath $expectedExe
    $sizeBytes = $fi.Length
    $sizeMB    = [math]::Round($sizeBytes / 1MB, 2)
    Write-Host ""
    Write-Host "  ================================================================" -ForegroundColor Green
    Write-Host "    BASARILI! Kurulum EXE'si HAZIR."                                 -ForegroundColor Green
    Write-Host "  ================================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "    Dosya   : $($fi.FullName)"
    Write-Host "    Boyut   : $sizeBytes bytes  (yaklasik $sizeMB MB)"
    Write-Host "    Tarih   : $($fi.LastWriteTime)"
    Write-Host ""
    Write-Host "    Not: Ilk calistirmada modeller (~3GB) indirilecek."
    Write-Host ""

    # EXE konumunu explorer'da secili olarak goster
    try {
        Start-Process explorer.exe -ArgumentList "/select,`"$($fi.FullName)`""
    } catch {
        Write-Host "  [Bilgi] Explorer acilamadi. Dosya yolu: $($fi.FullName)"
    }
    Write-Host ""
    Write-Host "  Cikmak icin herhangi bir tusa basin..." -ForegroundColor Gray
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 0
} else {
    if ($compileErr -eq 0) {
        Write-Host "  [UYARI] ISCC exit code 0, ama beklenen EXE yerinde yok:" -ForegroundColor DarkYellow
        Write-Host "         $expectedExe"
        Write-Host "         [Setup] OutputDir / OutputBaseFilename ayarlarini kontrol edin."
    } else {
        Write-Host "  [HATA] Inno Setup derleme HATASI. Exit code: $compileErr" -ForegroundColor Red
        Write-Host "         Yukaridaki ISCC ciktisinda SATIR ve SUTUN numarasi var."
        Write-Host ""
        Write-Host "         Sik hatalar:"
        Write-Host "           - Pascal [Code] syntax hatasi (satir numarasi uzerinden duzelt)"
        Write-Host "           - Source dosya eksik (ISCC tam hangi dosyayi bulamadigini yazar)"
        Write-Host "           - ISPP define eksik (generated_*.iss dosyalari bozulmus olabilir)"
    }
    Read-Host "Cikmak icin Enter'a basin"
    exit 1
}
