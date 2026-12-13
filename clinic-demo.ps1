$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $projectRoot '.venv/Scripts/python.exe'
$portal = Join-Path $projectRoot 'clinic-system/clinic-portal/dist/index.html'
$apiFolder = Join-Path $projectRoot 'clinic-system/clinic-api'
$workFolder = Join-Path $projectRoot '.venv/work/clinic-ecosystem'
New-Item -ItemType Directory -Force -Path $workFolder | Out-Null

if (!(Test-Path -LiteralPath $portal)) {
    throw 'Build the clinic portal first: cd clinic-system/clinic-portal; npm.cmd run build'
}

$existing = Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue
if (!$existing) {
    Start-Process -FilePath $python -ArgumentList @('-m','uvicorn','main:app','--host','0.0.0.0','--port','8765') `
        -WorkingDirectory $apiFolder -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $workFolder 'api.log') `
        -RedirectStandardError (Join-Path $workFolder 'api-error.log') | Out-Null
}

$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    try { Invoke-RestMethod 'http://127.0.0.1:8765/api/health' -TimeoutSec 2 | Out-Null; $ready = $true; break }
    catch { Start-Sleep -Milliseconds 400 }
}
if (!$ready) { throw 'Clinic API did not become ready. Read .venv/work/clinic-ecosystem/api-error.log' }

$addresses = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' -and $_.AddressState -eq 'Preferred' } |
    Select-Object -ExpandProperty IPAddress -Unique
Write-Host 'Clinic demo is ready:'
Write-Host '  This computer: http://127.0.0.1:8765'
foreach ($address in $addresses) { Write-Host "  Same Wi-Fi/LAN device: http://${address}:8765" }
Write-Host '  API: http://127.0.0.1:8765/api/health'
Start-Process 'http://127.0.0.1:8765'
