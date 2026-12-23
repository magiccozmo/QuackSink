@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" goto create_venv
goto check_dependencies

:create_venv
echo Creating the Nora Audio Sender environment...
py -3 -m venv .venv
if errorlevel 1 goto venv_failed

:check_dependencies
".venv\Scripts\python.exe" -c "import numpy, sounddevice, soundfile, imageio_ffmpeg" >nul 2>&1
if errorlevel 1 goto install_dependencies
goto run_application

:install_dependencies
echo Installing Nora Audio Sender v0.7.1 dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements_v0.7.txt
if errorlevel 1 goto install_failed

:run_application
".venv\Scripts\python.exe" nora_audio_sender_v0.7.1.py
if errorlevel 1 goto app_failed
goto finished

:venv_failed
echo.
echo Could not create the environment. Install Python 3.10 or newer with the Python Launcher.
pause
exit /b 1

:install_failed
echo.
echo Dependency installation failed.
pause
exit /b 1

:app_failed
echo.
echo Nora Audio Sender v0.7.1 stopped with an error.
pause
exit /b 1

:finished
endlocal
