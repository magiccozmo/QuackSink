@echo off
setlocal
cd /d "%~dp0"

echo.
echo ============================================
echo   W-PPR 1.4.1 - Purple Python Relay
echo   Named Cloudflare Tunnel
echo ============================================
echo.

where node >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js was not found.
    echo Install the current Node.js LTS release, then run this launcher again.
    echo https://nodejs.org/
    pause
    exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
    echo ERROR: npm was not found. Repair or reinstall Node.js.
    pause
    exit /b 1
)

rem Reuse puppeteer-core from this folder or any parent QuackSink node_modules folder.
if not exist "node_modules\puppeteer-core\package.json" if not exist "..\node_modules\puppeteer-core\package.json" if not exist "..\..\node_modules\puppeteer-core\package.json" if not exist "..\..\..\node_modules\puppeteer-core\package.json" if not exist "..\..\..\..\node_modules\puppeteer-core\package.json" (
    echo.
    echo Puppeteer Core was not found in the existing parent folders.
    echo Install it once from D:\QuackSink with:
    echo npm install --no-save puppeteer-core@25.6.0
    echo.
    pause
    exit /b 1
)

where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python 3 was not found. Activate your Python environment or install Python 3.10 or later.
    pause
    exit /b 1
)

python "w_ppr1.4.1.py"

if errorlevel 1 (
    echo.
    echo W-PPR exited with an error. Review the messages above.
    pause
)
endlocal
