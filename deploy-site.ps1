# deploy-site.ps1 — Run after dumping to push to Vercel
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "[deploy] Copying dump data..."
node site/scripts/copy-data.js

Write-Host "[deploy] Copying comparison data..."
Copy-Item "src\comparison\comparison.json" "site\public\data\comparison.json" -Force -ErrorAction SilentlyContinue

Write-Host "[deploy] Committing and pushing..."
git add site/public/ src/site/template.html src/bin/viewer.rs
git commit -m "deploy: update dump data for site" 2>&1
if ($LASTEXITCODE -eq 0) { git push }
else { Write-Host "Nothing to commit" }

Write-Host "[deploy] Done! Vercel will deploy automatically."
