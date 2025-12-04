<#
.SYNOPSIS
    Creates a desktop shortcut for the Rev Gemini API server.

.DESCRIPTION
    Creates a Windows shortcut (.lnk) on the desktop that launches the API server
    in a new PowerShell window.

.PARAMETER ShortcutName
    Name for the shortcut. Default: "Rev Gemini API"

.PARAMETER StartupFolder
    If specified, also creates a shortcut in the Windows Startup folder
    so the API starts automatically at login.

.EXAMPLE
    .\create_shortcut.ps1
    .\create_shortcut.ps1 -StartupFolder
    .\create_shortcut.ps1 -ShortcutName "My Gemini Server"
#>

param(
    [string]$ShortcutName = "Rev Gemini API",
    [switch]$StartupFolder
)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $scriptDir
$startApiScript = Join-Path $scriptDir "start_api.ps1"

# Verify the script exists
if (-not (Test-Path $startApiScript)) {
    Write-Host "ERROR: start_api.ps1 not found at: $startApiScript" -ForegroundColor Red
    exit 1
}

function Create-Shortcut {
    param(
        [string]$ShortcutPath,
        [string]$TargetPath,
        [string]$Arguments,
        [string]$WorkingDirectory,
        [string]$Description,
        [string]$IconLocation
    )
    
    $WshShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut($ShortcutPath)
    $Shortcut.TargetPath = $TargetPath
    $Shortcut.Arguments = $Arguments
    $Shortcut.WorkingDirectory = $WorkingDirectory
    $Shortcut.Description = $Description
    if ($IconLocation) {
        $Shortcut.IconLocation = $IconLocation
    }
    $Shortcut.Save()
    
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($WshShell) | Out-Null
}

# Desktop shortcut
$desktopPath = [Environment]::GetFolderPath("Desktop")
$desktopShortcut = Join-Path $desktopPath "$ShortcutName.lnk"

$pwshCmd = Get-Command pwsh -ErrorAction SilentlyContinue
if ($pwshCmd) {
    $pwshPath = $pwshCmd.Source
} else {
    $pwshPath = (Get-Command powershell).Source
}

$arguments = "-ExecutionPolicy Bypass -NoExit -File `"$startApiScript`""

Write-Host "Creating desktop shortcut..." -ForegroundColor Cyan
Create-Shortcut `
    -ShortcutPath $desktopShortcut `
    -TargetPath $pwshPath `
    -Arguments $arguments `
    -WorkingDirectory $repoRoot `
    -Description "Start the Rev Gemini API server for VS Code Copilot"

Write-Host "  Created: $desktopShortcut" -ForegroundColor Green

# Startup folder shortcut (optional)
if ($StartupFolder) {
    $startupPath = [Environment]::GetFolderPath("Startup")
    $startupShortcut = Join-Path $startupPath "$ShortcutName.lnk"
    
    # For startup, we don't use -NoExit so window closes on Ctrl+C
    $startupArguments = "-ExecutionPolicy Bypass -WindowStyle Normal -File `"$startApiScript`""
    
    Write-Host "Creating startup shortcut..." -ForegroundColor Cyan
    Create-Shortcut `
        -ShortcutPath $startupShortcut `
        -TargetPath $pwshPath `
        -Arguments $startupArguments `
        -WorkingDirectory $repoRoot `
        -Description "Auto-start Rev Gemini API server at login"
    
    Write-Host "  Created: $startupShortcut" -ForegroundColor Green
    Write-Host ""
    Write-Host "The API will now start automatically when you log in." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Done! You can now:" -ForegroundColor Cyan
Write-Host "  - Double-click '$ShortcutName' on your desktop to start the server" -ForegroundColor White
Write-Host "  - Pin it to the taskbar by right-clicking and selecting 'Pin to taskbar'" -ForegroundColor White
Write-Host ""
