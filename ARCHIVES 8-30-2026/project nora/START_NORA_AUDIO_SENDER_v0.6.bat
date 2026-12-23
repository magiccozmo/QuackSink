@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating the Nora Audio Sender environment...
    py -3 -m venv .venv
    if errorlevel 1 (
        echo.
        echo Could not create the environment. Install Python 3.10+ with the Python Launcher.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" -c "import numpy, sounddevice, soundfile, imageio_ffmpeg" >nul 2>&1
if errorlevel 1 (
    echo Installing Nora Audio Sender v0.6 dependencies...
    echo MP4 support includes an FFmpeg decoder download (approximately 40 MB).
    ".venv\Scripts\python.exe" -m pip install -r requirements_v0.6.txt
    if errorlevel 1 (
        echo.
        echo Dependency installation failed.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" nora_audio_sender_v0.6.py
if errorlevel 1 (
    echo.
    echo Nora Audio Sender v0.6 stopped with an error.
    pause
)
endlocal
