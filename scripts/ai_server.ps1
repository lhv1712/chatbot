param(
    [string]$Model = "D:\code\chatbot-text\models\qwen2.5-1.5b-instruct-q4_k_m-00001-of-00001.gguf",
    [string]$Lora = "",
    [int]$Port = 8080
)

$llama = "D:\code\chatbot-text\models\llama.bin\llama-server.exe"
if (-not (Test-Path $llama)) {
    Write-Error "llama-server not found: $llama"
    exit 1
}
if (-not (Test-Path $Model)) {
    Write-Error "model not found: $Model"
    exit 1
}

$args = @("-m", $Model, "--host", "127.0.0.1", "--port", "$Port", "-c", "16384", "-np", "4")
if ($Lora -and (Test-Path $Lora)) {
    $args += @("--lora", $Lora)
}

& $llama @args