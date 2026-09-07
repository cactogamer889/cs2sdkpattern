@echo off
:: deploy-site.bat — Run after dumping to push to GitHub → Vercel auto-deploys
cd /d "%~dp0"
echo [deploy] Copying dump data...
node site/scripts/copy-data.js
echo [deploy] Copying comparison data...
copy /Y src\comparison\comparison.json site\public\data\comparison.json >nul 2>&1
echo [deploy] Staging and pushing...
git add site/public/ src/site/template.html src/bin/viewer.rs
git commit -m "deploy: update dump data" || echo Nothing to commit
git push
echo [deploy] Done! Vercel deploys automatically.
pause
