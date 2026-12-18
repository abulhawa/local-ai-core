param([switch]$IntegratedGPU)
$ErrorActionPreference = 'Stop'
$exe = Join-Path $env:LOCALAPPDATA 'Programs\LocalAICore\ollama.exe'
if (!(Test-Path $exe)) { $exe = (Get-Command ollama.exe).Source }
$settings = @{
    OLLAMA_HOST = '127.0.0.1:11434'
    OLLAMA_KEEP_ALIVE = '30s'
    OLLAMA_NO_CLOUD = '1'
    OLLAMA_MAX_LOADED_MODELS = '1'
    OLLAMA_NUM_PARALLEL = '1'
    OLLAMA_IGPU_ENABLE = [string][int]$IntegratedGPU.IsPresent
}
$previous = @{}
try {
    foreach ($key in $settings.Keys) {
        $previous[$key] = [Environment]::GetEnvironmentVariable($key)
        [Environment]::SetEnvironmentVariable($key, $settings[$key])
    }
    & $exe serve
} finally {
    foreach ($key in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($key, $previous[$key])
    }
}
