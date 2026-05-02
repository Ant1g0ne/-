$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$python = Join-Path $backend ".venv\Scripts\python.exe"
$dataDir = Join-Path $root "data\data_preprocessed_python"

Write-Host "== DEAP: data directory ==" -ForegroundColor Cyan
if (-not (Test-Path -LiteralPath $dataDir)) {
  throw "DEAP data directory not found: $dataDir"
}
Write-Host $dataDir

Write-Host "== DEAP: subject files ==" -ForegroundColor Cyan
$files = Get-ChildItem -Path $dataDir -Filter "s*.dat" | Sort-Object Name
if ($files.Count -ne 32) {
  throw "Expected 32 DEAP subject files, found $($files.Count)."
}
Write-Host "Found $($files.Count) subject files."

Write-Host "== DEAP: shape check ==" -ForegroundColor Cyan
Push-Location $backend
try {
  & $python -c "from pathlib import Path; from ml.deap_loader import load_deap_subject; data_dir = Path('..') / 'data' / 'data_preprocessed_python'; data, labels = load_deap_subject(data_dir / 's01.dat'); print('s01 data shape:', data.shape); print('s01 labels shape:', labels.shape); assert data.shape == (40, 40, 8064); assert labels.shape == (40, 4)"
  if ($LASTEXITCODE -ne 0) {
    throw "DEAP shape check failed."
  }
}
finally {
  Pop-Location
}

Write-Host "== Next training commands ==" -ForegroundColor Cyan
Write-Host "Quick baseline:"
Write-Host "  cd backend"
Write-Host "  .\.venv\Scripts\python.exe -m ml.train_baseline --target valence --max-subjects 3"
Write-Host ""
Write-Host "Full valence baseline:"
Write-Host "  cd backend"
Write-Host "  .\.venv\Scripts\python.exe -m ml.train_baseline --target valence"

Write-Host "DEAP checks passed." -ForegroundColor Green
