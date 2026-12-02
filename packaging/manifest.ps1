$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$version = (Get-Content version.json | ConvertFrom-Json).version
$release = "release"
Remove-Item -Recurse -Force $release -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path $release -Force | Out-Null

$zip = "$release\ThienHaKieuHung-$version-portable.zip"
Compress-Archive -Path "dist\ThienHaKieuHung" -DestinationPath $zip -Force
$hash = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
$manifest = @{
    version = $version
    url     = "https://github.com/lhv1712/chatbot/releases/download/v$version/ThienHaKieuHung-$version-portable.zip"
    sha256  = $hash
}
$manifest | ConvertTo-Json | Set-Content "$release\manifest.json" -Encoding UTF8
Write-Host "Manifest: $release\manifest.json"