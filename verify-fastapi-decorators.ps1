param(
  [Parameter(Mandatory=True)][int]18,
  [int]15 = 15,
  [int]25  = 25
)
$ROOT = Join-Path (Get-Location) ("data\repos\repo_{0}" -f $RepoId)

function Show-Lines($Path, $Start, $End) {
  if (-not (Test-Path -LiteralPath $Path)) { Write-Host "Missing file: $Path" -ForegroundColor Yellow; return }
  $all = Get-Content -LiteralPath $Path
  if (-not $all) { Write-Host "Empty file: $Path" -ForegroundColor Yellow; return }
  $max = $all.Length
  $s = [Math]::Max(1, [int]$Start)
  $e = [Math]::Min([int]$End, $max)
  if ($e -lt $s) { Write-Host "Bad range $Start-$End for $Path (len=$max)"; return }
  ($s..$e | ForEach-Object { "{0,6}: {1}" -f $_, $all[$_-1] })
}

function Find-And-Show {
  param(
    [Parameter(Mandatory=True)][string[]]$Files,
    [Parameter(Mandatory=True)][string]$Pattern,
    [int]$Before = $ContextBefore,
    [int]$After  = $ContextAfter,
    [switch]$CaseSensitive
  )
  $sel = Select-String -Path $Files -Pattern $Pattern -CaseSensitive:$CaseSensitive -ErrorAction SilentlyContinue
  if (-not $sel) { Write-Host "No matches for /$Pattern/" -ForegroundColor Yellow; return }
  $seen = @{}
  foreach ($m in $sel) {
    $key = "$($m.Path):$($m.LineNumber)"
    if ($seen[$key]) { continue } else { $seen[$key] = True }
    Write-Host "
=== $($m.Path) : line $($m.LineNumber)  (/$Pattern/)" -ForegroundColor Cyan
    $start = [Math]::Max(1, $m.LineNumber - $Before)
    $end   = $m.LineNumber + $After
    Show-Lines $m.Path $start $end
  }
}

$files = @(
  (Join-Path $ROOT "fastapi\routing.py"),
  (Join-Path $ROOT "fastapi\applications.py")
)

Find-And-Show -Files $files -Pattern 'def add_api_route\(' -CaseSensitive
Find-And-Show -Files $files -Pattern 'def api_route\('     -CaseSensitive
Find-And-Show -Files $files -Pattern 'def include_router\(' -CaseSensitive
Find-And-Show -Files $files -Pattern 'def get\('           -CaseSensitive
Find-And-Show -Files $files -Pattern 'def post\('          -CaseSensitive
