param(
    [Parameter(Mandatory = $true)]
    [string]$Manifest,

    [string]$OutputDir = "D:/BA-TOS-RUNS/crops",

    [string]$Preset = "paper"
)

$ErrorActionPreference = "Stop"

Set-Location (git rev-parse --show-toplevel)
& .\.venv\Scripts\Activate.ps1

python scripts\check_manifest.py $Manifest `
  --expected-rows 12 `
  --require-paths

batos-benchmark-manifest `
  --manifest $Manifest `
  --out-dir $OutputDir `
  --mode auto `
  --preset $Preset `
  --thresholds 0.25,0.50,0.75 `
  --min-gt-area 1000
