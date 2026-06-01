param(
    [switch]$OneDir
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    $Python = Get-Command py -ErrorAction SilentlyContinue
}

if (-not $Python) {
    Write-Host "Python belum ditemukan di PATH." -ForegroundColor Red
    Write-Host "Install Python 3.11+ dari https://www.python.org/downloads/windows/ lalu aktifkan opsi Add python.exe to PATH."
    exit 1
}

Write-Host "Memastikan PyInstaller tersedia..."
& $Python.Source -m pip install -r requirements-build.txt

$ModeArgs = @("--onefile")
if ($OneDir) {
    $ModeArgs = @("--onedir")
}

Write-Host "Membuat executable Windows..."
& $Python.Source -m PyInstaller `
    --name "UtangApp" `
    --windowed `
    --clean `
    @ModeArgs `
    main.py

Write-Host ""
Write-Host "Selesai. File ada di folder dist." -ForegroundColor Green
