param(
  [string]$ApiUrl     = "http://127.0.0.1:8000",
  [Parameter(Mandatory=$true)][string]$GitUrl,
  [string]$Branch     = "",
  [Parameter(Mandatory=$true)][string]$Question,
  [int]$TopK          = 12,
  [string[]]$Only     = @(),
  [string[]]$Exclude  = @("tests/**","docs/**","examples/**"),
  [string[]]$KeywordsAny = @(),
  [switch]$ForceReindex
)

$ErrorActionPreference = "Stop"

# 1) Create the repo (with branch if provided)
$createBody = @{ name = "ad-hoc"; git_url = $GitUrl }
if ($Branch) { $createBody.branch = $Branch }
$resp   = Invoke-WebRequest -Method Post -Uri "$ApiUrl/repos" -ContentType "application/json" -Body ($createBody | ConvertTo-Json)
$repoId = ($resp.Content | ConvertFrom-Json).repo_id
Write-Host "[INGEST] repo_id=$repoId"

# 2) Index
$force = if ($ForceReindex) { 1 } else { 0 }
$idx = Invoke-RestMethod -Method Post -Uri "$ApiUrl/repos/$repoId/index?force=$force" -TimeoutSec 3600
Write-Host ("[INDEX] {0} | files={1}" -f $idx.status, $idx.indexed_files)

# 3) Ask (structured so we get slices)
$body = @{
  repo_id  = $repoId
  question = $Question
  top_k    = $TopK
}
if ($Only.Count)        { $body.only         = $Only }
if ($Exclude.Count)     { $body.exclude      = $Exclude }
if ($KeywordsAny.Count) { $body.keywords_any = $KeywordsAny }

$ans = Invoke-RestMethod -Method Post -Uri "$ApiUrl/qa/structured" -ContentType "application/json" -Body ($body | ConvertTo-Json)

# 4) Print nicely
Write-Host "`n=== Short Answer ===" -ForegroundColor Cyan
$ans.short_answer

Write-Host "`n=== Exact Slices ===" -ForegroundColor Cyan
if ($ans.modules -and $ans.modules.Count) {
  $ans.modules | ForEach-Object {
    "{0}:{1}-{2}" -f $_.path, $_.start_line, $_.end_line
  }
} else {
  "(none)"
}
