$ErrorActionPreference = "Stop"

Set-Location (git rev-parse --show-toplevel)

if (-not (Test-Path ".venv")) {
    py -3.12 -m venv .venv
}

& .\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[dev]"

python scripts\freeze_dependencies.py `
  --output requirements-lock-windows.txt

Write-Host "Windows environment installed successfully."
