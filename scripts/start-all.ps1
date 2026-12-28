<#
.SYNOPSIS
  Starts backend + frontend dev servers for every "active" entry in certs.config.json,
  each in its own visible PowerShell window.

.USAGE
  Default PowerShell execution policy (Restricted/RemoteSigned) blocks running .ps1 files
  directly. Run this script with the bypass flag instead of double-clicking it or typing
  ".\start-all.ps1":

      powershell -ExecutionPolicy Bypass -File scripts\start-all.ps1

  (This only bypasses the policy for this one invocation; it does not change your system
  setting.) Alternatively, set it once for your user account:

      Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

.NOTES
  - Reads certs.config.json at repo root (relative to this script's parent folder).
  - For each "active" cert:
      * Backend: checks certifications/<id>/backend/.env exists. If missing, prints a
        warning telling the user to run `Copy-Item .env.example .env` in that folder, and
        SKIPS starting that backend (does not fail the whole script).
      * Backend is started via `python -m uvicorn main:app --reload --port <port>` (NOT
        bare `uvicorn` — it is not guaranteed to be on PATH).
      * Frontend is started via `npm run dev -- --port <port>`.
  - Each process opens in its own new PowerShell window (Start-Process powershell -ArgumentList
    ... -WindowStyle Normal) so the user can see each app's logs separately. The window title
    is tagged "<certId>-backend" / "<certId>-frontend" so stop-all.ps1 can find them.
  - Before spawning, checks whether the target port is already in use (Get-NetTCPConnection)
    and skips with a warning instead of erroring, in case a previous run wasn't cleaned up.
  - PIDs of spawned processes are recorded to scripts\.running-pids.json so stop-all.ps1 can
    kill them precisely; stop-all.ps1 also falls back to port-based kill for robustness.
  - This script returns control to the caller immediately; it does not wait on the spawned
    windows.
#>

$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot  = Split-Path -Parent $scriptDir
$configPath = Join-Path $repoRoot 'certs.config.json'
$pidFile = Join-Path $scriptDir '.running-pids.json'

if (-not (Test-Path $configPath)) {
    Write-Error "Registry not found at $configPath"
    exit 1
}

$config = Get-Content $configPath -Raw | ConvertFrom-Json
$activeCerts = $config.certifications | Where-Object { $_.status -eq 'active' }

if (-not $activeCerts -or $activeCerts.Count -eq 0) {
    Write-Warning "No active certifications found in certs.config.json. Nothing to start."
    exit 0
}

function Test-PortInUse {
    param([int]$Port)
    try {
        $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
        return [bool]$conn
    } catch {
        return $false
    }
}

$runningEntries = @()

foreach ($cert in $activeCerts) {
    $certFolder = Join-Path $repoRoot $cert.folder
    $backendDir = Join-Path $certFolder 'backend'
    $frontendDir = Join-Path $certFolder 'frontend'

    Write-Host "=== $($cert.name) [$($cert.id)] ===" -ForegroundColor Cyan

    # --- Backend ---
    if (-not (Test-Path $backendDir)) {
        Write-Warning "  Backend folder not found: $backendDir. Skipping backend for $($cert.id)."
    } else {
        $envPath = Join-Path $backendDir '.env'
        if (-not (Test-Path $envPath)) {
            Write-Warning "  Missing .env in $backendDir."
            Write-Warning "  -> Run this first, then re-run start-all.ps1:"
            Write-Warning "       cd `"$backendDir`"; Copy-Item .env.example .env"
            Write-Warning "  Skipping backend for $($cert.id) for now."
        } elseif (Test-PortInUse -Port $cert.backendPort) {
            Write-Warning "  Port $($cert.backendPort) already in use. Skipping backend for $($cert.id) (already running?)."
        } else {
            $title = "$($cert.id)-backend"
            $cmd = "`$Host.UI.RawUI.WindowTitle = '$title'; Set-Location '$backendDir'; python -m uvicorn main:app --reload --port $($cert.backendPort)"
            $proc = Start-Process powershell -ArgumentList @('-NoExit', '-Command', $cmd) -WindowStyle Normal -PassThru
            Write-Host "  Backend starting on port $($cert.backendPort) (PID $($proc.Id))" -ForegroundColor Green
            $runningEntries += [PSCustomObject]@{ id = $cert.id; type = 'backend'; pid = $proc.Id; port = $cert.backendPort; title = $title }
        }
    }

    # --- Frontend ---
    if (-not (Test-Path $frontendDir)) {
        Write-Warning "  Frontend folder not found: $frontendDir. Skipping frontend for $($cert.id)."
        continue
    }
    $nodeModulesPath = Join-Path $frontendDir 'node_modules'
    if (-not (Test-Path $nodeModulesPath)) {
        Write-Warning "  Missing node_modules in $frontendDir."
        Write-Warning "  -> Run this first, then re-run start-all.ps1:"
        Write-Warning "       cd `"$frontendDir`"; npm install"
        Write-Warning "  Skipping frontend for $($cert.id) for now."
        continue
    }
    if (Test-PortInUse -Port $cert.frontendPort) {
        Write-Warning "  Port $($cert.frontendPort) already in use. Skipping frontend for $($cert.id) (already running?)."
        continue
    }
    $title = "$($cert.id)-frontend"
    $cmd = "`$Host.UI.RawUI.WindowTitle = '$title'; Set-Location '$frontendDir'; npm run dev -- --port $($cert.frontendPort)"
    $proc = Start-Process powershell -ArgumentList @('-NoExit', '-Command', $cmd) -WindowStyle Normal -PassThru
    Write-Host "  Frontend starting on port $($cert.frontendPort) (PID $($proc.Id))" -ForegroundColor Green
    $runningEntries += [PSCustomObject]@{ id = $cert.id; type = 'frontend'; pid = $proc.Id; port = $cert.frontendPort; title = $title }
}

# --- Portal (punto de entrada único, siempre en el mismo puerto) ---
# Solo sirve la carpeta portal/ (nunca la raiz del repo: esta contiene .env con
# secretos reales, y http.server no tiene autenticacion). Para que portal/index.html
# pueda leer certs.config.json, se copia una copia local dentro de portal/ antes de
# levantar el servidor. --bind 127.0.0.1 evita exponerlo en la red local.
$portalDir = Join-Path $repoRoot 'portal'
$portalPort = 3000
if ((Test-Path $portalDir) -and -not (Test-PortInUse -Port $portalPort)) {
    Copy-Item -Path $configPath -Destination (Join-Path $portalDir 'certs.config.json') -Force
    $title = "portal"
    $cmd = "`$Host.UI.RawUI.WindowTitle = '$title'; Set-Location '$portalDir'; python -m http.server $portalPort --bind 127.0.0.1"
    $proc = Start-Process powershell -ArgumentList @('-NoExit', '-Command', $cmd) -WindowStyle Normal -PassThru
    Write-Host "Portal (home) starting on http://localhost:$portalPort (PID $($proc.Id))" -ForegroundColor Magenta
    $runningEntries += [PSCustomObject]@{ id = 'portal'; type = 'portal'; pid = $proc.Id; port = $portalPort; title = $title }
} elseif (Test-PortInUse -Port $portalPort) {
    Write-Warning "Port $portalPort already in use. Skipping portal (already running?)."
}

$runningEntries | ConvertTo-Json | Set-Content -Path $pidFile -Encoding UTF8

Write-Host ""
Write-Host "Done. $($runningEntries.Count) process(es) launched in separate windows." -ForegroundColor Cyan
Write-Host "Abre SIEMPRE http://localhost:$portalPort primero -- es el punto de entrada unico." -ForegroundColor Yellow
Write-Host "Run scripts\stop-all.ps1 (same -ExecutionPolicy Bypass trick) to stop everything." -ForegroundColor Cyan
