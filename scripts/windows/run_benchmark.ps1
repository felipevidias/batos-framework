param(
    [Parameter(Mandatory = $true)]
    [string]$Manifest,

    [string]$OutputDir = "D:/BA-TOS-RUNS/benchmarks/method-comparison"
)

$ErrorActionPreference = "Stop"

Set-Location (git rev-parse --show-toplevel)
& .\.venv\Scripts\Activate.ps1

batos-compare-methods `
  --manifest $Manifest `
  --out-dir $OutputDir `
  --reference-method Macke `
  --thresholds 0.25,0.50,0.75 `
  --min-gt-area 1000
