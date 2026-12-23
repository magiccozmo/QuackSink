# Nora Audio Sender v0.6.1 launcher correction

The v0.6 Python application and its MP4 audio-only functionality are unchanged.

The original v0.6 batch launcher had a Windows CMD parsing error: an echo message contained literal parentheses inside a parenthesized conditional block. The corrected launcher below uses labels and GOTO instead of parenthesized command blocks, avoiding that parsing problem.

## Run

Use `START_NORA_AUDIO_SENDER_v0.6.1.bat`.

It:
- Reuses the existing `.venv`.
- Creates the environment only if it is missing.
- Checks for NumPy, sounddevice, soundfile, and imageio_ffmpeg.
- Installs `requirements_v0.6.txt` only when the decoder or another required package is missing.
- Starts the unchanged `nora_audio_sender_v0.6.py`.

The Python application retains its own unique run archive, exact source copy, operational log, and fail-closed startup behavior.
