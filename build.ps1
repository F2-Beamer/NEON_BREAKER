# Baut dist\NEON_BREAKER.exe (eine Datei, ohne Konsole).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

& .\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name NEON_BREAKER --icon assets\neon_breaker.ico --add-data "levels;levels" main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller fehlgeschlagen (Exit-Code $LASTEXITCODE)" }

$exe = Join-Path $PSScriptRoot "dist\NEON_BREAKER.exe"
if (-not (Test-Path $exe)) { throw "dist\NEON_BREAKER.exe wurde nicht erzeugt" }
Write-Host "Fertig: $exe"
