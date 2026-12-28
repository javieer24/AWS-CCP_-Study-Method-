<#
.SYNOPSIS
  Stops the dev servers started by start-all.ps1.

.USAGE
      powershell -ExecutionPolicy Bypass -File scripts\stop-all.ps1

.NOTES
  Approach: primarily kill by PID, recorded by start-all.ps1 into
  scripts\.running-pids.json (one entry per spawned window, with id/type/pid/port/title).
  PID-based killing is precise (won't touch an unrelated process that happens to be using
  a dev port). As a robustness fallback -- in case the PID file is missing/stale (e.g. the
  machine was rebooted, or a process was already closed manually) -- this script also reads
  certs.config.json and, for every active cert's backendPort/frontendPort, looks up any
  process currently LISTENing on that port (Get-NetTCPConnection) and kills it too.
  Idempotent: if nothing is running, prints a message and exits cleanly (no error).
#>

$ErrorActionPreference = 'Continue'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot  = Split-Path -Parent $scriptDir
$configPath = Join-Path $repoRoot 'certs.config.json'
$pidFile = Join-Path $scriptDir '.running-pids.json'

$stoppedAny = $false

# --- 1. Kill by recorded PID ---
if (Test-Path $pidFile) {
    try {
        $entries = Get-Content $pidFile -Raw | ConvertFrom-Json
    } catch {
        $entries = @()
    }
    foreach ($entry in $entries) {
        $proc = Get-Process -Id $entry.pid -ErrorAction SilentlyContinue
        if ($proc) {
            try {
                # taskkill /T kills the whole process tree (the PowerShell window, the
                # python/npm it launched, AND any child workers those spawn, e.g. uvicorn
                # --reload's worker process) -- Stop-Process alone only kills the top PID
                # and leaves reload workers orphaned (observed in QA testing).
                & taskkill /PID $entry.pid /T /F 2>$null | Out-Null
                Write-Host "Stopped $($entry.id)-$($entry.type) (PID $($entry.pid), port $($entry.port))" -ForegroundColor Yellow
                $stoppedAny = $true
            } catch {
                Write-Warning "Could not stop PID $($entry.pid) ($($entry.id)-$($entry.type)): $_"
            }
        }
    }
    Remove-Item $pidFile -Force -ErrorAction SilentlyContinue
} else {
    Write-Host "No PID file found (scripts\.running-pids.json) -- falling back to port-based cleanup." -ForegroundColor DarkGray
}

# --- 2. Fallback: kill anything still listening on known ports ---
if (Test-Path $configPath) {
    $config = Get-Content $configPath -Raw | ConvertFrom-Json
    $activeCerts = $config.certifications | Where-Object { $_.status -eq 'active' }
    $ports = @(3000)  # portal (home) port
    foreach ($cert in $activeCerts) {
        if ($cert.backendPort)  { $ports += $cert.backendPort }
        if ($cert.frontendPort) { $ports += $cert.frontendPort }
    }
    # Two passes with a short pause: killing a parent (step 1) can leave a child worker
    # (e.g. uvicorn --reload's spawned process) still holding the port for a brief moment
    # before the OS reassigns/releases it -- a single immediate check can miss it.
    for ($pass = 1; $pass -le 2; $pass++) {
        if ($pass -eq 2) { Start-Sleep -Milliseconds 800 }
        foreach ($port in $ports) {
            $conns = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
            foreach ($conn in $conns) {
                $p = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
                if ($p) {
                    try {
                        & taskkill /PID $p.Id /T /F 2>$null | Out-Null
                        Write-Host "Stopped process on port $port (PID $($p.Id), $($p.ProcessName))" -ForegroundColor Yellow
                        $stoppedAny = $true
                    } catch {
                        Write-Warning "Could not stop PID $($p.Id) on port $port`: $_"
                    }
                }
            }
        }
    }
} else {
    Write-Warning "certs.config.json not found at $configPath -- skipped port-based fallback."
}

if (-not $stoppedAny) {
    Write-Host "Nothing was running. Already stopped / idempotent no-op." -ForegroundColor DarkGray
} else {
    Write-Host "Done." -ForegroundColor Cyan
}
