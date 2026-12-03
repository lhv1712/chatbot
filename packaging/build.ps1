$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
& ".\.venv\Scripts\pyinstaller.exe" --noconfirm launcher.spec

$dest = "dist\ThienHaKieuHung"
Remove-Item -Recurse -Force "$dest\thienha" -ErrorAction SilentlyContinue
Copy-Item "thienha" "$dest\thienha" -Recurse -Force
Get-ChildItem "$dest\thienha" -Recurse -Include *.sqlite3, *.log, __pycache__ -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force

New-Item -ItemType Directory -Path "$dest\runtime\llama" -Force | Out-Null
Copy-Item "..\chatbot-text\models\llama.bin\*" "$dest\runtime\llama" -Recurse -Force
Copy-Item "thienha\data\*.json" "$dest\thienha\data" -Force

if (Get-Command iscc.exe -ErrorAction SilentlyContinue) {
    & "iscc.exe" "installer\thienha.iss"
    Write-Host "Build done: installer\Output\ThienHaKieuHung-Setup.exe"
} else {
    Write-Host "iscc.exe not found; skipping installer. Portable folder: $dest"
}