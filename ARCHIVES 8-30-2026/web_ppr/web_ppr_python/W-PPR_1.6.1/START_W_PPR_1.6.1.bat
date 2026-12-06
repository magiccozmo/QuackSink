@echo off
setlocal
cd /d "%~dp0"
echo W-PPR 1.6.1 - ChatGPT Composer Safety Release
where node >nul 2>&1
if errorlevel 1 (echo ERROR: Node.js was not found. Install Node.js LTS. & pause & exit /b 1)
where python >nul 2>&1
if errorlevel 1 (echo ERROR: Python not found. Activate the PW environment first. & pause & exit /b 1)
python -c "import websocket" >nul 2>&1
if errorlevel 1 (
  echo Installing websocket-client...
  python -m pip install -r requirements.txt
  if errorlevel 1 (echo ERROR: dependency installation failed. & pause & exit /b 1)
)
if not exist "node_modules\puppeteer-core\package.json" if not exist "..\node_modules\puppeteer-core\package.json" if not exist "..\..\node_modules\puppeteer-core\package.json" if not exist "..\..\..\node_modules\puppeteer-core\package.json" if not exist "..\..\..\..\node_modules\puppeteer-core\package.json" (
  echo Puppeteer Core was not found in this folder or its parent folders.
  echo Install once from QuackSink with: npm install --no-save puppeteer-core@25.6.0
  pause
  exit /b 1
)
python "w_ppr1.6.1.py"
if errorlevel 1 (echo W-PPR exited with an error. & pause)
endlocal
