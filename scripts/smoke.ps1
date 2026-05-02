$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$backendUrl = "http://127.0.0.1:8000"
$frontendUrl = "http://127.0.0.1:5173"
$tempDir = Join-Path $root ".tmp"
$sampleFile = Join-Path $tempDir "smoke_eeg.csv"

Add-Type -AssemblyName System.Net.Http

function Assert-True {
  param(
    [Parameter(Mandatory = $true)]
    [bool] $Condition,

    [Parameter(Mandatory = $true)]
    [string] $Message
  )

  if (-not $Condition) {
    throw $Message
  }
}

function Invoke-Json {
  param(
    [Parameter(Mandatory = $true)]
    [string] $Uri,

    [string] $Method = "GET",

    [object] $Body = $null
  )

  $params = @{
    Uri = $Uri
    Method = $Method
    TimeoutSec = 15
  }

  if ($null -ne $Body) {
    $params.ContentType = "application/json"
    $params.Body = ($Body | ConvertTo-Json -Depth 30)
  }

  Invoke-RestMethod @params
}

Write-Host "== Smoke: frontend ==" -ForegroundColor Cyan
$frontendResponse = Invoke-WebRequest -UseBasicParsing -Uri $frontendUrl -TimeoutSec 15
Assert-True ($frontendResponse.StatusCode -eq 200) "Frontend is not reachable at $frontendUrl"

Write-Host "== Smoke: backend health ==" -ForegroundColor Cyan
$health = Invoke-Json "$backendUrl/api/health"
Assert-True ($health.status -eq "ok") "Backend health check failed"

Write-Host "== Smoke: model reports ==" -ForegroundColor Cyan
$reports = Invoke-Json "$backendUrl/api/model-reports"
Assert-True (($reports.reports | Measure-Object).Count -ge 1) "Expected at least one model report or demo report"

Write-Host "== Smoke: upload sample CSV ==" -ForegroundColor Cyan
New-Item -ItemType Directory -Path $tempDir -Force | Out-Null
@"
time,F3,F4,C3,C4,O1,O2
0.00,12.4,11.8,8.2,8.6,6.1,6.4
0.01,12.8,12.0,8.5,8.9,6.3,6.5
0.02,13.1,12.4,8.7,9.1,6.4,6.7
0.03,12.7,12.1,8.4,8.8,6.2,6.5
0.04,13.0,12.5,8.8,9.0,6.5,6.8
"@ | Set-Content -Path $sampleFile -Encoding UTF8

$httpClient = [System.Net.Http.HttpClient]::new()
$multipart = [System.Net.Http.MultipartFormDataContent]::new()
$fileStream = [System.IO.File]::OpenRead($sampleFile)
$fileContent = [System.Net.Http.StreamContent]::new($fileStream)
$fileContent.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse("text/csv")
$multipart.Add($fileContent, "file", "smoke_eeg.csv")

try {
  $uploadResponse = $httpClient.PostAsync("$backendUrl/api/upload", $multipart).GetAwaiter().GetResult()
  Assert-True $uploadResponse.IsSuccessStatusCode "Upload failed with status $($uploadResponse.StatusCode)"
  $uploadJson = $uploadResponse.Content.ReadAsStringAsync().GetAwaiter().GetResult()
  $upload = $uploadJson | ConvertFrom-Json
}
finally {
  $fileStream.Dispose()
  $fileContent.Dispose()
  $multipart.Dispose()
  $httpClient.Dispose()
}
Assert-True ($upload.file_name -like "smoke_eeg*.csv") "Upload did not return the expected file name"
Assert-True ($upload.eeg_check.is_possible_eeg -eq $true) "Uploaded sample was not recognized as possible EEG data"

Write-Host "== Smoke: analyze uploaded CSV ==" -ForegroundColor Cyan
$analyzePayload = @{
  file_name = $upload.file_name
  sample_rate = 128
  channels = $upload.eeg_check.detected_channels
  model_name = "mock-emotion-v1"
}
$analysis = Invoke-Json "$backendUrl/api/analyze" "POST" $analyzePayload
Assert-True ([string]::IsNullOrWhiteSpace($analysis.emotion) -eq $false) "Analysis did not return an emotion"
Assert-True ($analysis.feature_summary.channel_count -ge 2) "Analysis feature summary is missing channels"

Write-Host "== Smoke: analysis records ==" -ForegroundColor Cyan
$recordId = "smoke-$([guid]::NewGuid().ToString())"
$record = @{
  id = $recordId
  createdAt = (Get-Date).ToUniversalTime().ToString("o")
  settingsSnapshot = @{
    sampleRate = 128
    modelName = "mock-emotion-v1"
  }
  uploadResult = @{
    file_name = $upload.file_name
    file_type = $upload.file_type
    row_count = $upload.row_count
    column_count = $upload.column_count
    eeg_check = @{
      is_possible_eeg = $upload.eeg_check.is_possible_eeg
      channel_count = $upload.eeg_check.channel_count
      detected_channels = @($upload.eeg_check.detected_channels)
    }
  }
  analysisResult = @{
    emotion = $analysis.emotion
    confidence = $analysis.confidence
    model_name = $analysis.model_name
    model_source = $analysis.model_source
  }
}

$saved = Invoke-Json "$backendUrl/api/analysis-records" "POST" @{ record = $record }
Assert-True ($saved.record.id -eq $recordId) "Record save response did not include the saved record"

$records = Invoke-Json "$backendUrl/api/analysis-records"
$matching = @($records.records | Where-Object { $_.id -eq $recordId })
Assert-True ($matching.Count -eq 1) "Saved smoke record was not found"

$clearResponse = Invoke-Json "$backendUrl/api/analysis-records" "DELETE"
Assert-True ([string]::IsNullOrWhiteSpace($clearResponse.message) -eq $false) "Record clear response was empty"

$uploadedPath = Join-Path (Join-Path $root "backend\uploads") $upload.file_name
if (Test-Path -LiteralPath $uploadedPath) {
  Remove-Item -LiteralPath $uploadedPath -Force
}
if (Test-Path -LiteralPath $sampleFile) {
  Remove-Item -LiteralPath $sampleFile -Force
}

Write-Host "Smoke checks passed." -ForegroundColor Green
