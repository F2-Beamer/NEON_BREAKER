# Baut zuerst dist\NEON_BREAKER.exe und daraus dist\NEON_BREAKER_Setup_<Version>.exe.
# Benoetigt Inno Setup 6 (z. B.: winget install JRSoftware.InnoSetup).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

& .\build.ps1

$init = Get-Content -Raw -Encoding UTF8 "neon_breaker\__init__.py"
if ($init -notmatch '__version__\s*=\s*"([^"]+)"') { throw "__version__ nicht gefunden" }
$version = $Matches[1]

$iscc = @(
    (Get-Command iscc.exe -ErrorAction SilentlyContinue).Source,
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup 6 nicht gefunden (winget install JRSoftware.InnoSetup)" }

& $iscc "/DAppVersion=$version" "installer\NEON_BREAKER.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup fehlgeschlagen (Exit-Code $LASTEXITCODE)" }

$setup = Join-Path $PSScriptRoot "dist\NEON_BREAKER_Setup_$version.exe"
if (-not (Test-Path $setup)) { throw "$setup wurde nicht erzeugt" }
Write-Host "Fertig: $setup"
