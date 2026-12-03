$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

$version = (Get-Content version.json | ConvertFrom-Json).version
$dest = "dist\ThienHaKieuHung-portable"
$cache = "build\portable-cache"
$pyVer = "3.12.10"
$embedUrl = "https://www.python.org/ftp/python/$pyVer/python-$pyVer-embed-amd64.zip"
$getPipUrl = "https://bootstrap.pypa.io/get-pip.py"

Remove-Item -Recurse -Force $dest -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path "$dest\python" -Force | Out-Null
New-Item -ItemType Directory -Path $cache -Force | Out-Null

# 1. Relocatable CPython (embeddable)
$embedZip = "$cache\python-$pyVer-embed-amd64.zip"
if (-not (Test-Path $embedZip)) {
    Write-Host "Downloading embeddable Python $pyVer ..."
    Invoke-WebRequest -Uri $embedUrl -OutFile $embedZip -UseBasicParsing
}
Expand-Archive -Path $embedZip -DestinationPath "$dest\python" -Force

# 2. Enable site-packages + game/launcher import paths in the embeddable runtime.
#    A ._pth file isolates sys.path (ignores PYTHONPATH/cwd), so add the portable
#    root (for `launcher`) and the game dir (for `server.conf.settings`) as
#    relative entries; relative paths resolve against the python dir, staying relocatable.
$pth = Get-ChildItem "$dest\python" -Filter "python*._pth" | Select-Object -First 1
if ($pth) {
    $lines = Get-Content $pth.FullName
    $lines = $lines -replace '#import site', 'import site'
    foreach ($extra in @('..', '..\thienha')) {
        if ($lines -notcontains $extra) { $lines += $extra }
    }
    Set-Content $pth.FullName $lines -Encoding ASCII

# 2b. The embeddable runtime omits sqlite3.dll, and Evennia overwrites
#     sys.path[1] (the python dir that holds the .pyd extensions). Supply the
#     DLL and re-append the python dir at startup via sitecustomize.
$basePy = & ".\.venv\Scripts\python.exe" -c "import sys; print(sys.base_prefix)"
if (Test-Path "$basePy\DLLs\sqlite3.dll") {
    Copy-Item "$basePy\DLLs\sqlite3.dll" "$dest\python\sqlite3.dll" -Force
}
New-Item -ItemType Directory -Path "$dest\python\Lib\site-packages" -Force | Out-Null
@'
import os, sys
_py = os.path.dirname(os.path.abspath(sys.executable))
if not sys.path or sys.path[-1] != _py:
    sys.path.append(_py)
'@ | Set-Content "$dest\python\Lib\site-packages\sitecustomize.py" -Encoding ASCII
}

# 3. Bootstrap pip
$getPip = "$cache\get-pip.py"
if (-not (Test-Path $getPip)) {
    Invoke-WebRequest -Uri $getPipUrl -OutFile $getPip -UseBasicParsing
}
& "$dest\python\python.exe" $getPip --no-warn-script-location

# 4. Install runtime deps (no PyInstaller: Evennia needs a real interpreter)
& "$dest\python\python.exe" -m pip install --no-warn-script-location evennia==6.1.0 PySide6==6.12.1 httpx==0.29.0

# 4b. Relocatability: Evennia spawns Scripts\twistd.exe, whose embedded shebang is
#     the build machine's absolute python path. Patch the launcher to run twistd as
#     a module via the current interpreter so the package runs from any folder/PC.
$lp = "$dest\python\Lib\site-packages\evennia\server\evennia_launcher.py"
if (Test-Path $lp) {
    (Get-Content $lp) -replace 'TWISTED_BINARY,', 'sys.executable, "-c", "from twisted.scripts.twistd import run; run()",' | Set-Content $lp -Encoding UTF8
}

# 5. Copy game + launcher + data
Copy-Item "thienha" "$dest\thienha" -Recurse -Force
Copy-Item "launcher" "$dest\launcher" -Recurse -Force
Copy-Item "version.json" "$dest\version.json" -Force
Get-ChildItem "$dest\thienha" -Recurse -Include *.log, __pycache__ -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
Get-ChildItem "$dest\launcher" -Recurse -Include __pycache__ -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force

# 6. llama.cpp runtime (optional; AI disabled by default)
New-Item -ItemType Directory -Path "$dest\runtime\llama" -Force | Out-Null
if (Test-Path "..\chatbot-text\models\llama.bin") {
    Copy-Item "..\chatbot-text\models\llama.bin\*" "$dest\runtime\llama" -Recurse -Force
}

# 7. Launch scripts
@'
@echo off
cd /d "%~dp0"
"%~dp0python\python.exe" -m launcher.app
'@ | Set-Content "$dest\run.bat" -Encoding ASCII

@'
@echo off
cd /d "%~dp0thienha"
"%~dp0python\python.exe" -m evennia start
start "" "http://127.0.0.1:4001/game/"
'@ | Set-Content "$dest\start-server.bat" -Encoding ASCII

# 8. Portable zip + manifest
$release = "release"
Remove-Item -Recurse -Force $release -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path $release -Force | Out-Null
$zip = "$release\ThienHaKieuHung-$version-portable.zip"
Compress-Archive -Path $dest -DestinationPath $zip -Force
$hash = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
$manifest = @{
    version = $version
    url     = "https://github.com/lhv1712/chatbot/releases/download/v$version/ThienHaKieuHung-$version-portable.zip"
    sha256  = $hash
}
$manifest | ConvertTo-Json | Set-Content "$release\manifest.json" -Encoding UTF8

Write-Host "Portable build done: $zip"
Write-Host "Manifest: $release\manifest.json"