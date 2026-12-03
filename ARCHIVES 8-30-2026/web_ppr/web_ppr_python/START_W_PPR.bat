@echo off
setlocal
cd /d "%~dp0"

echo.
echo ============================================
echo   W-PPR 1.0 - Purple Python Relay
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

if not exist "node_modules\puppeteer-core\package.json" (
    echo Installing the pinned Puppeteer Core dependency...
    call npm install --no-audit --no-fund
    if errorlevel 1 (
        echo.
        echo ERROR: npm could not install puppeteer-core.
        pause
        exit /b 1
    )
)

where py >nul 2>&1
if not errorlevel 1 (
    py -3 "w_ppr1.0.py"
) else (
    where python >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python 3 was not found. Install Python 3.10 or later.
        pause
        exit /b 1
    )
    python "w_ppr1.0.py"
)

if errorlevel 1 (
    echo.
    echo W-PPR exited with an error. Review the messages above.
    pause
)
endlocal
