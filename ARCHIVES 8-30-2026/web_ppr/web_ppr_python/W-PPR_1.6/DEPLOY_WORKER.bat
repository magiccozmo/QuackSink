@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 (echo ERROR: Node.js and npm are required. & pause & exit /b 1)
for /f "delims=" %%V in ('node -p "process.versions.node"') do set "NODE_VERSION=%%V"
node -e "const [major,minor]=process.versions.node.split('.').map(Number); if(major<22 || (major===22 && minor<12)) process.exit(1)"
if errorlevel 1 (
  echo ERROR: Wrangler 4.171.0 requires Node.js 22.12.0 or newer.
  echo Current Node.js version: %NODE_VERSION%
  echo Update Node.js from https://nodejs.org/ and run this again.
  pause
  exit /b 1
)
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
