# deploy-site.ps1 — Run after dumping to push to GitHub → Vercel auto-deploys
Set-Location $PSScriptRoot

Write-Host "[deploy] Copying dump data..."
node site/scripts/copy-data.js

Write-Host "[deploy] Copying comparison data..."
Copy-Item "src\comparison\comparison.json" "site\public\data\comparison.json" -Force -ErrorAction SilentlyContinue

Write-Host "[deploy] Staging and pushing..."
git add site/public/ src/site/template.html src/bin/viewer.rs
git commit -m "deploy: update dump data" 2>&1
if ($LASTEXITCODE -eq 0) { git push }
else { Write-Host "Nothing to commit" }

Write-Host "[deploy] Done! Vercel deploys automatically."
