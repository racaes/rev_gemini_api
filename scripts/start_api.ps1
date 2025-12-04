<#
.SYNOPSIS
    Start the Rev Gemini API server.

.DESCRIPTION
    Launches the FastAPI server with uvicorn. Can be run directly or via a Windows shortcut.
    
    To create a desktop shortcut:
    1. Right-click on Desktop → New → Shortcut
    2. Location: pwsh.exe -ExecutionPolicy Bypass -NoExit -File "C:\Users\reslava\git\rev_gemini_api\scripts\start_api.ps1"
    3. Name: "Rev Gemini API"
    4. Optional: Right-click shortcut → Properties → Change Icon

.PARAMETER ListenHost
    The host address to bind to. Default: 127.0.0.1

.PARAMETER Port
    The port to listen on. Default: 8787

.PARAMETER EnvFile
    Path to the .env file relative to repo root. Default: .env

.PARAMETER NoReload
    Disable auto-reload (for production use).

.EXAMPLE
    .\start_api.ps1
    .\start_api.ps1 -Port 9000
    .\start_api.ps1 -ListenHost 0.0.0.0 -Port 8787 -NoReload
#>

param(
    [string]$ListenHost = "127.0.0.1",
    [int]$Port = 8787,
    [string]$EnvFile = ".env",
    [switch]$NoReload
)

$ErrorActionPreference = "Stop"

# Resolve paths - works whether called from repo root or via shortcut
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $scriptDir

# Change to repo root so relative imports work
Set-Location $repoRoot

# Set window title
$host.UI.RawUI.WindowTitle = "Rev Gemini API - :$Port"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Rev Gemini API Server" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Repository: $repoRoot" -ForegroundColor Gray
Write-Host "  Endpoint:   http://${ListenHost}:${Port}/v1/chat/completions" -ForegroundColor Green
Write-Host ""

$activateScript = Join-Path $repoRoot ".venv/Scripts/Activate.ps1"

if (-not (Test-Path $activateScript)) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Run: python -m venv .venv && .\.venv\Scripts\pip install -r requirements.txt" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Press any key to exit..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

. $activateScript

# Load .env file
$envPath = Join-Path $repoRoot $EnvFile
if (Test-Path $envPath) {
    Write-Host "Loading environment from: $EnvFile" -ForegroundColor Gray
    Get-Content $envPath |
        Where-Object { $_ -and ($_ -notmatch '^\s*#') } |
        ForEach-Object {
            $pair = $_ -split '=', 2
            if ($pair.Length -eq 2) {
                [System.Environment]::SetEnvironmentVariable($pair[0].Trim(), $pair[1].Trim())
            }
        }
}

Write-Host ""
Write-Host "Starting uvicorn..." -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

# Build uvicorn command
$uvicornArgs = @("app.main:app", "--host", $ListenHost, "--port", $Port)
if (-not $NoReload) {
    $uvicornArgs += "--reload"
}

try {
    uvicorn @uvicornArgs
} catch {
    Write-Host ""
    Write-Host "Server stopped: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "Press any key to close this window..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
