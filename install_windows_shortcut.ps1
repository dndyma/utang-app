$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ExePath = Join-Path $ProjectRoot "dist\UtangApp.exe"

if (-not (Test-Path $ExePath)) {
    Write-Host "UtangApp.exe belum ditemukan di folder dist." -ForegroundColor Red
    Write-Host "Jalankan .\build_exe.ps1 terlebih dahulu."
    exit 1
}

$Shell = New-Object -ComObject WScript.Shell
$Desktop = [Environment]::GetFolderPath("Desktop")
$Programs = [Environment]::GetFolderPath("Programs")

$Shortcuts = @(
    (Join-Path $Desktop "UtangApp.lnk"),
    (Join-Path $Programs "UtangApp.lnk")
)

foreach ($ShortcutPath in $Shortcuts) {
    $Shortcut = $Shell.CreateShortcut($ShortcutPath)
    $Shortcut.TargetPath = $ExePath
    $Shortcut.WorkingDirectory = Split-Path -Parent $ExePath
    $Shortcut.Description = "Aplikasi pencatat utang dan piutang"
    $Shortcut.Save()
}

Write-Host "Shortcut Desktop dan Start Menu berhasil dibuat." -ForegroundColor Green
