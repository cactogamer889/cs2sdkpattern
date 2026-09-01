# CS2 SDK Viewer — serve from target/release/include with live auto-refresh
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$viewer = "target\release\cs2-sdk-viewer.exe"
if (-not (Test-Path $viewer)) {
    Write-Host "[!] $viewer not found. Build first: cargo build --release" -ForegroundColor Red
    exit 1
}

Write-Host "[*] Starting CS2 SDK Viewer on http://127.0.0.1:8080" -ForegroundColor Cyan
Write-Host "[*] Serving from: target/release/include/" -ForegroundColor Cyan
Write-Host "[*] Auto-refreshes every 2s when new dumps arrive" -ForegroundColor Cyan
Write-Host ""
& $viewer --port 8080
