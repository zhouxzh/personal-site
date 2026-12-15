$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    python train.py
    if ($LASTEXITCODE) { throw "Training failed" }
    wsl.exe -d Ubuntu -- bash run.sh
    if ($LASTEXITCODE) { throw "Verification failed" }
} finally { Pop-Location }
