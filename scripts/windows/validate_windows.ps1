$ErrorActionPreference = "Stop"

Set-Location (git rev-parse --show-toplevel)
& .\.venv\Scripts\Activate.ps1

ruff check .
pytest -q
python -m compileall -q src
python scripts\check_manifest.py manifests\crops_12.template.csv

Write-Host "Windows validation completed."
