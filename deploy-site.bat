@echo off
:: deploy-site.bat — Run after dumping to push to Vercel
:: 1. Copy dump data into site/public/data/
:: 2. Copy comparison data
:: 3. Push to git → triggers GitHub Action → deploys to Vercel
cd /d "%~dp0"
echo [deploy] Copying dump data...
node site/scripts/copy-data.js
echo [deploy] Copying comparison data...
copy /Y src\comparison\comparison.json site\public\data\comparison.json >nul 2>&1
echo [deploy] Committing and pushing...
git add site/public/ src/site/template.html src/bin/viewer.rs
git commit -m "deploy: update dump data for site" || echo Nothing to commit
git push
echo [deploy] Done! Vercel will deploy automatically.
pause
