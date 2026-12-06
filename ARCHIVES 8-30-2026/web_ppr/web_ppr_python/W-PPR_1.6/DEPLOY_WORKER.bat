@echo off
setlocal
cd /d "%~dp0"

where node >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js and npm are required.
    pause
    exit /b 1
)

for /f "delims=" %%V in ('node -p "process.versions.node"') do set "NODE_VERSION=%%V"

node -e "const [major,minor]=process.versions.node.split('.').map(Number); if(major<22 || (major===22 && minor<12)) process.exit(1)"
if errorlevel 1 (
    echo ERROR: Wrangler requires Node.js 22.12.0 or newer.
    echo Current Node.js version: %NODE_VERSION%
    pause
    exit /b 1
)

if not exist "node_modules\wrangler\bin\wrangler.js" (
    call npm install
    if errorlevel 1 (
        echo ERROR: npm install failed.
        pause
        exit /b 1
    )
)

echo.
echo Checking existing Cloudflare login...
call npx wrangler whoami >nul 2>&1
if not errorlevel 1 goto DEPLOY

:LOGIN
echo.
echo ============================================
echo CLOUDFLARE DEVICE AUTHORIZATION
echo ============================================
echo.
echo You will have FIVE MINUTES to authorize.
echo Take your time. There is no need to rush.
echo.
call npx wrangler login --device

if errorlevel 1 (
    echo.
    echo Authorization did not complete.
    echo.
    choice /C YN /N /M "Get a fresh five-minute authorization code? [Y/N] "
    if errorlevel 2 (
        echo Login cancelled.
        pause
        exit /b 1
    )
    goto LOGIN
)

:DEPLOY
echo.
echo Cloudflare login successful.
echo.
echo Deploying W-PPR Worker...
echo.

call npx wrangler deploy

if errorlevel 1 (
    echo.
    echo ERROR: Worker deployment failed.
    pause
    exit /b 1
)

echo.
echo ============================================
echo WORKER DEPLOYMENT SUCCESSFUL!
echo ============================================
echo.
echo Next run:
echo npx wrangler secret put HOST_SECRET
echo.
echo Use the same secret in W-PPR 1.6 WORKER SETUP.
echo NEVER put that secret in GitHub.
echo.
pause
endlocal