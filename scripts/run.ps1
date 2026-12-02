$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$evennia = Join-Path $PSScriptRoot "..\.venv\Scripts\evennia.exe"

if ($args[0] -eq "stop") {
    & $evennia stop
    exit 0
}

& $evennia start
Start-Process "http://127.0.0.1:4001"