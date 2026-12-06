@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 (echo ERROR: Node.js and npm are required. & pause & exit /b 1)
call npm install
if errorlevel 1 (echo ERROR: npm install failed. & pause & exit /b 1)
call npx wrangler login
if errorlevel 1 (echo ERROR: Cloudflare login failed. & pause & exit /b 1)
call npx wrangler deploy
if errorlevel 1 (echo ERROR: Worker deployment failed. & pause & exit /b 1)
echo Deployment done. Next run: npx wrangler secret put HOST_SECRET
echo Use the same secret in W-PPR 1.6 WORKER SETUP. Never put it in GitHub.
pause
endlocal
