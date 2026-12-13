param(
    [switch]$Apply,
    [switch]$DeleteStagingArchives
)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$runRoot = Join-Path $repoRoot 'data\runs'
$kaggleWorkRoot = Join-Path $repoRoot '.venv\work\kaggle'
$spacingScratchRoot = Join-Path $repoRoot 'spacing_nwd'

if (-not (Test-Path -LiteralPath $runRoot)) {
    throw "Expected run directory is missing: $runRoot"
}

# Never remove files tracked by Git. This includes historical LFS-backed checkpoints.
$tracked = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
foreach ($path in (git -C $repoRoot ls-files)) {
    [void]$tracked.Add($path.Replace('/', '\'))
}

$candidates = [System.Collections.Generic.List[System.IO.FileInfo]]::new()
$scanRoots = @($runRoot)
if (Test-Path -LiteralPath $kaggleWorkRoot) {
    $scanRoots += $kaggleWorkRoot
}
if (Test-Path -LiteralPath $spacingScratchRoot) {
    # This root-level folder is a downloaded duplicate of the verified NWD run.
    # Remove only intermediate epochNN.pt files; keep best.pt, last.pt and reports.
    $scanRoots += $spacingScratchRoot
}

foreach ($scanRoot in $scanRoots) {
    foreach ($file in (Get-ChildItem -LiteralPath $scanRoot -File -Recurse -Filter 'epoch*.pt' -Force -ErrorAction SilentlyContinue)) {
        if ($file.Name -notmatch '^epoch\d+\.pt$') { continue }
        $relative = $file.FullName.Substring($repoRoot.Length).TrimStart([char[]]@('\', '/')).Replace('/', '\')
        if (-not $tracked.Contains($relative)) {
            $candidates.Add($file)
        }
    }
}

# Optional: generated upload archives can be rebuilt from the kept data and notebooks.
if ($DeleteStagingArchives) {
    $stagingRoot = Join-Path $kaggleWorkRoot 'staging'
    if (Test-Path -LiteralPath $stagingRoot) {
        foreach ($file in (Get-ChildItem -LiteralPath $stagingRoot -File -Recurse -Filter '*.zip' -Force -ErrorAction SilentlyContinue)) {
            $candidates.Add($file)
        }
    }
}

$unique = @($candidates | Sort-Object FullName -Unique)
$totalBytes = ($unique | Measure-Object Length -Sum).Sum
$totalGB = [math]::Round(($totalBytes / 1GB), 2)

Write-Host "Repository: $repoRoot"
Write-Host "Candidate files: $($unique.Count)"
Write-Host "Estimated reclaimable space: $totalGB GB"
Write-Host 'Only untracked epochNN.pt checkpoints are selected by default, including the verified root spacing_nwd scratch output.'
Write-Host 'best.pt, last.pt, resume.pt, source data, notebooks, reports, and Git-tracked files are preserved.'
if ($DeleteStagingArchives) {
    Write-Host 'Optional staging ZIP files are also selected; they can be rebuilt from retained project data.'
}

if ($unique.Count -eq 0) {
    Write-Host 'Nothing to clean.'
    exit 0
}

$unique | Select-Object @{Name='MB';Expression={[math]::Round($_.Length / 1MB, 1)}}, FullName | Format-Table -AutoSize

if (-not $Apply) {
    Write-Host 'Preview only. Re-run with -Apply to delete these files.' -ForegroundColor Yellow
    exit 0
}

$confirmation = Read-Host "Type DELETE-$($unique.Count) to remove exactly these files"
if ($confirmation -cne "DELETE-$($unique.Count)") {
    Write-Host 'Cancelled. No files were deleted.' -ForegroundColor Yellow
    exit 0
}

foreach ($file in $unique) {
    # Confirm each resolved target remains inside this repository before deleting.
    $fullPath = (Resolve-Path -LiteralPath $file.FullName).Path
    if (-not $fullPath.StartsWith($repoRoot + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to delete a path outside the repository: $fullPath"
    }
    Remove-Item -LiteralPath $fullPath -Force
}

Write-Host "Deleted $($unique.Count) files; estimated space recovered: $totalGB GB." -ForegroundColor Green
