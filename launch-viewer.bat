@echo off
:: CS2 SDK Viewer — auto-launch from target/release/include
:: Watches for new dumps and serves them live with auto-refresh.
cd /d "%~dp0"
if exist "target\release\cs2-sdk-viewer.exe" (
    start "" "target\release\cs2-sdk-viewer.exe" --port 8080
) else (
    echo [!] target\release\cs2-sdk-viewer.exe not found. Build first: cargo build --release
    pause
)
