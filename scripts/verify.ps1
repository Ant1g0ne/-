$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$python = Join-Path $backend ".venv\Scripts\python.exe"

function Invoke-CheckedCommand {
  param(
    [Parameter(Mandatory = $true)]
    [string] $FilePath,

    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $Arguments
  )

  & $FilePath @Arguments
  if ($LASTEXITCODE -ne 0) {
    throw "Command failed with exit code $LASTEXITCODE`: $FilePath $($Arguments -join ' ')"
  }
}

Write-Host "== Backend: compileall ==" -ForegroundColor Cyan
Push-Location $backend
try {
  Invoke-CheckedCommand $python -m compileall app ml

  Write-Host "== Backend: pytest ==" -ForegroundColor Cyan
  Invoke-CheckedCommand $python -m pytest
}
finally {
  Pop-Location
}

Write-Host "== Frontend: lint ==" -ForegroundColor Cyan
Push-Location $frontend
try {
  Invoke-CheckedCommand "npm.cmd" run lint

  Write-Host "== Frontend: build ==" -ForegroundColor Cyan
  Invoke-CheckedCommand "npm.cmd" run build
}
finally {
  Pop-Location
}

Write-Host "All checks passed." -ForegroundColor Green
