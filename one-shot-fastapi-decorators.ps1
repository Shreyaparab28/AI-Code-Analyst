<# 
One-shot: Create + index repo via local API, verify FastAPI decorator sites,
save a Markdown report, and optionally publish everything to a new GitHub repo.

Usage examples:

# FastAPI (correct branch is 'master'); publish to GitHub:
.\one-shot-fastapi-decorators.ps1 `
  -ApiUrl "http://127.0.0.1:8000" `
  -GitUrl "https://github.com/fastapi/fastapi.git" `
  -Branch "master" `
  -GithubRepoName "fastapi-decorator-slices" `
  -Publish

# If you already have a repoId (skips create):
.\one-shot-fastapi-decorators.ps1 -ApiUrl "http://127.0.0.1:8000" -RepoId 17 -Publish

Requires: PowerShell 5+; optional Git + GitHub CLI (`gh`) for Publish.
#>

param(
  [Parameter(Mandatory=$true)][string]$ApiUrl,
  [string]$GitUrl,
  [string]$Branch = "main",
  [int]$RepoId,
  [string]$GithubRepoName = "fastapi-decorator-slices",
  [switch]$Publish,
  [int]$ContextBefore = 15,
  [int]$ContextAfter  = 25
)

$ErrorActionPreference = "Stop"

function Write-Info($msg){ Write-Host "[INFO] $msg" -ForegroundColor Cyan }
function Write-Warn($msg){ Write-Host "[WARN] $msg" -ForegroundColor Yellow }
function Write-Err ($msg){ Write-Host "[ERR ] $msg" -ForegroundColor Red }

# --- Helpers ---------------------------------------------------------------

function Invoke-ApiJsonPost {
  param([string]$Url,[hashtable]$Body)
  $json = $Body | ConvertTo-Json -Depth 6
  try {
    $resp = Invoke-WebRequest -Method Post -Uri $Url -ContentType "application/json" -Body $json
    if (-not $resp.Content) { return $null }
    return ($resp.Content | ConvertFrom-Json)
  } catch {
    throw "POST $Url failed: $($_.Exception.Message)"
  }
}

function Show-Lines($Path, $Start, $End) {
  if (-not (Test-Path -LiteralPath $Path)) { return @("Missing file: $Path") }
  $all = Get-Content -LiteralPath $Path
  if (-not $all) { return @("Empty file: $Path") }
  $max = $all.Length
  $s = [Math]::Max(1, [int]$Start)
  $e = [Math]::Min([int]$End, $max)
  if ($e -lt $s) { return @("Bad range $Start-$End for $Path (len=$max)") }
  return ($s..$e | ForEach-Object { "{0,6}: {1}" -f $_, $all[$_-1] })
}

function Find-And-Show {
  param(
    [Parameter(Mandatory=$true)][string[]]$Files,
    [Parameter(Mandatory=$true)][string]$Pattern,
    [int]$Before = $ContextBefore,
    [int]$After  = $ContextAfter,
    [switch]$CaseSensitive
  )
  $sel = Select-String -Path $Files -Pattern $Pattern -CaseSensitive:$CaseSensitive -ErrorAction SilentlyContinue
  if (-not $sel) { return @("No matches for /$Pattern/") }

  $out = New-Object System.Collections.Generic.List[string]
  $seen = @{}
  foreach ($m in $sel) {
    $key = "$($m.Path):$($m.LineNumber)"
    if ($seen[$key]) { continue } else { $seen[$key] = $true }
    $out.Add("")
    $out.Add("### $($m.Path) : line $($m.LineNumber)  (/$Pattern/)")
    $start = [Math]::Max(1, $m.LineNumber - $Before)
    $end   = $m.LineNumber + $After
    (Show-Lines $m.Path $start $end) | ForEach-Object { $out.Add($_) }
  }
  return $out
}

# --- Step 1: Ensure repo (create if RepoId not given) ----------------------

if (-not $RepoId) {
  if (-not $GitUrl) {
    throw "You must pass -GitUrl when -RepoId is not provided."
  }
  Write-Info "Creating repo via API\.\.\."
  $createResp = Invoke-ApiJsonPost -Url "$ApiUrl/repos" -Body @{ name = ([IO.Path]::GetFileNameWithoutExtension($GitUrl)); git_url=$GitUrl; branch=$Branch }
  $RepoId = [int]$createResp.repo_id
  Write-Info "Repo created with repo_id=$RepoId"
}

# --- Step 2: Index ---------------------------------------------------------

Write-Info "Indexing repo $RepoId (force)\.\.\."
try {
  $idx = Invoke-RestMethod -Method Post -Uri "$ApiUrl/repos/$RepoId/index?force=1" -TimeoutSec 3600
  Write-Info "Index status: $($idx.status) | files: $($idx.indexed_files)"
} catch {
  Write-Err "Index failed: $($_.Exception.Message)"
  if ($GitUrl -match "fastapi/fastapi") {
    Write-Warn "If you used Branch='main' for FastAPI, use Branch='master'."
  }
  throw
}

# --- Step 3: Locate repo root on disk -------------------------------------

$ROOT = Join-Path (Get-Location) ("data\repos\repo_{0}" -f $RepoId)
if (-not (Test-Path $ROOT)) {
  throw "Repo root not found at $ROOT (did your API clone to a different path?)"
}
Write-Info "Repo root: $ROOT"

# --- Step 4: Files and patterns we care about ------------------------------

$files = @(
  (Join-Path $ROOT "fastapi\routing.py"),
  (Join-Path $ROOT "fastapi\applications.py")
)

$patterns = @(
  'def add_api_route\(',
  'def api_route\(',
  'def include_router\(',
  'def get\(',
  'def post\('
)

# --- Step 5: Generate a Markdown report -----------------------------------

$reportDir  = Join-Path (Get-Location) "out"
$new = New-Item -ItemType Directory -Force -Path $reportDir | Out-Null
$reportPath = Join-Path $reportDir "fastapi-decorator-slices.md"

"<!-- Auto-generated report -->" | Out-File -Encoding UTF8 $reportPath
"# FastAPI Path Operation Registration - Exact Slices" | Out-File -Append -Encoding UTF8 $reportPath
"" | Out-File -Append -Encoding UTF8 $reportPath
"*RepoId*: **$RepoId**  " | Out-File -Append -Encoding UTF8 $reportPath
"*RepoRoot*: `$(Resolve-Path $ROOT)`" | Out-File -Append -Encoding UTF8 $reportPath
"" | Out-File -Append -Encoding UTF8 $reportPath

"## Summary" | Out-File -Append -Encoding UTF8 $reportPath
@"
Path operation decorators (`get`, `post`, etc.) map to `.api_route()` which calls `.add_api_route()`:

- **APIRouter** (`fastapi\routing.py`)
  - `add_api_route(...)`  â€" lines around **960**
  - `api_route(...)`      â€" lines around **1042**
  - HTTP verb helpers (`get`, `post`, \.\.\.) â€" see slices

- **FastAPI app** (`fastapi\applications.py`)
  - `FastAPI.add_api_route(...)` delegates to `self.router.add_api_route(...)` â€" lines around **1168**
  - `FastAPI.api_route(...)` decorator that calls `self.router.add_api_route(...)` â€" lines around **1225**
  - HTTP verb helpers (`get`, `post`, \.\.\.) â€" see slices
"@ | Out-File -Append -Encoding UTF8 $reportPath
"" | Out-File -Append -Encoding UTF8 $reportPath

"## Exact Slices" | Out-File -Append -Encoding UTF8 $reportPath

foreach ($pat in $patterns) {
  "" | Out-File -Append -Encoding UTF8 $reportPath
  "#### Pattern: ``$pat``" | Out-File -Append -Encoding UTF8 $reportPath
  $block = Find-And-Show -Files $files -Pattern $pat -CaseSensitive -Before $ContextBefore -After $ContextAfter
  if ($block) {
    $block | ForEach-Object { "````" + "text"; $_; "````" } | ForEach-Object { $_ } | Out-File -Append -Encoding UTF8 $reportPath
  } else {
    "_No matches found._" | Out-File -Append -Encoding UTF8 $reportPath
  }
}

Write-Info "Report written: $reportPath"

# --- Step 6 (Optional): Prepare a tiny README and scripts ------------------

$readme = @"
# FastAPI Decorator Registration â€" Proven Slices

This repo contains a generated report that **pins down the code locations** where FastAPI registers path operation decorators.

- Generated by \`one-shot-fastapi-decorators.ps1\`
- From source repo **repo_id=$RepoId** under your local indexing API
- See: \`out/fastapi-decorator-slices.md\`

## What it proves

- `APIRouter.add_api_route(...)` and `APIRouter.api_route(...)` live in \`fastapi/routing.py\`
- `FastAPI.add_api_route(...)` & `FastAPI.api_route(...)` live in \`fastapi/applications.py\`
- HTTP verb helpers (`get`, `post`, \.\.\.) are thin wrappers that eventually call `.add_api_route(...)`
"@
$readme | Set-Content -Encoding UTF8 README.md

# Save the helper scripts used (nice to have in repo)
$verifyScript = @"
param(
  [Parameter(Mandatory=$true)][int]$RepoId,
  [int]$ContextBefore = 15,
  [int]$ContextAfter  = 25
)
`$ROOT = Join-Path (Get-Location) ("data\repos\repo_{0}" -f `$RepoId)

function Show-Lines(`$Path, `$Start, `$End) {
  if (-not (Test-Path -LiteralPath `$Path)) { Write-Host "Missing file: `$Path" -ForegroundColor Yellow; return }
  `$all = Get-Content -LiteralPath `$Path
  if (-not `$all) { Write-Host "Empty file: `$Path" -ForegroundColor Yellow; return }
  `$max = `$all.Length
  `$s = [Math]::Max(1, [int]`$Start)
  `$e = [Math]::Min([int]`$End, `$max)
  if (`$e -lt `$s) { Write-Host "Bad range `$Start-`$End for `$Path (len=`$max)"; return }
  (`$s..`$e | ForEach-Object { "{0,6}: {1}" -f `$_, `$all[`$_-1] })
}

function Find-And-Show {
  param(
    [Parameter(Mandatory=$true)][string[]]`$Files,
    [Parameter(Mandatory=$true)][string]`$Pattern,
    [int]`$Before = `$ContextBefore,
    [int]`$After  = `$ContextAfter,
    [switch]`$CaseSensitive
  )
  `$sel = Select-String -Path `$Files -Pattern `$Pattern -CaseSensitive:`$CaseSensitive -ErrorAction SilentlyContinue
  if (-not `$sel) { Write-Host "No matches for /`$Pattern/" -ForegroundColor Yellow; return }
  `$seen = @{}
  foreach (`$m in `$sel) {
    `$key = "`$(`$m.Path):`$(`$m.LineNumber)"
    if (`$seen[`$key]) { continue } else { `$seen[`$key] = $true }
    Write-Host "`n=== `$(`$m.Path) : line `$(`$m.LineNumber)  (/`$Pattern/)" -ForegroundColor Cyan
    `$start = [Math]::Max(1, `$m.LineNumber - `$Before)
    `$end   = `$m.LineNumber + `$After
    Show-Lines `$m.Path `$start `$end
  }
}

`$files = @(
  (Join-Path `$ROOT "fastapi\routing.py"),
  (Join-Path `$ROOT "fastapi\applications.py")
)

Find-And-Show -Files `$files -Pattern 'def add_api_route\(' -CaseSensitive
Find-And-Show -Files `$files -Pattern 'def api_route\('     -CaseSensitive
Find-And-Show -Files `$files -Pattern 'def include_router\(' -CaseSensitive
Find-And-Show -Files `$files -Pattern 'def get\('           -CaseSensitive
Find-And-Show -Files `$files -Pattern 'def post\('          -CaseSensitive
"@
$verifyScript | Set-Content -Encoding UTF8 verify-fastapi-decorators.ps1

# --- Step 7 (Optional): Initialize local git + publish to GitHub -----------

if ($Publish) {
  if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Warn "Git not found. Skipping publish."
  } else {
    # .gitignore
    @"
# basics
*.pyc
__pycache__/
.env
.venv
# local data (keep generated report, exclude heavy repos)
data/
!out/
out/*.md
"@ | Set-Content -Encoding UTF8 .gitignore

    if (-not (Test-Path .git)) {
      Write-Info "Initializing git repo\.\.\."
      git init | Out-Null
    }
    git add README.md verify-fastapi-decorators.ps1 out/fastapi-decorator-slices.md .gitignore | Out-Null
    git commit -m "Add FastAPI decorator registration report and verifier script" | Out-Null

    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
      Write-Warn "GitHub CLI (gh) not found. Skipping GitHub repo creation. You can push manually later."
    } else {
      Write-Info "Creating GitHub repo '$GithubRepoName' (private)\.\.\."
      gh repo create $GithubRepoName --private --source . --remote origin --push
      Write-Info "Published to GitHub: $GithubRepoName"
    }
  }
}

Write-Host "`nAll done âœ…" -ForegroundColor Green
Write-Host "Report: $reportPath"
if ($Publish) { Write-Host "If publish succeeded, your GitHub repo: $GithubRepoName" }


