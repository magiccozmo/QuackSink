# Nora Audio Sender v0.5 — explicit file selection

This additive revision separates choosing a file from sending it. The v0.1 through v0.4 files remain untouched.

## What changed in v0.5

The interface now has a clearly visible **SELECT AUDIO FILE** button. Clicking it opens the Windows file picker and displays the selected filename in the app. It does not start playback.

A separate **SEND TO NORA** button performs the playback step. It becomes active only after all three prerequisites are present:

1. A Nuance Labs Nora tab is detected and selected.
2. A playback device is selected.
3. An audio file has been selected.

The selected file can be changed with SELECT AUDIO FILE before sending. STOP AUDIO remains available while playback is active.

Supported picker formats: WAV, FLAC, OGG, AIFF/AIF, and MP3. For an initial compatibility test, use a PCM WAV at 44.1 kHz or 48 kHz.

## Run

Double-click `START_NORA_AUDIO_SENDER_v0.5.bat`.

The launcher reuses the project's existing `.venv` and dependencies. It installs requirements only if imports are missing.

## Startup archive and log

Before opening the UI, every launch:

1. Ensures the local `ARCHIVES` directory exists.
2. Creates a unique timestamped `NORA_AUDIO_SENDER_<timestamp>_v0.5` session directory.
3. Copies this exact running Python source file into that directory.
4. Verifies the archived copy exists and matches the source file size.
5. Creates `LOG.txt` and initializes operational logging.

If archive creation, source copying, verification, or log initialization fails, the program refuses to run.

## Audio routing and limitations

The application discovers Nuance Labs tabs through local Chromium CDP (default `http://127.0.0.1:9222`) and plays the chosen file to the selected audio output device.

For VB-Audio Cable, choose `CABLE Input` as this app's playback device and `CABLE Output` as Nora's browser microphone. Confirm Nora is selected and her live conversation is running.

This remains the first audio-input proof of concept. It does not verify which persona is active, interact with Nora's page, capture Nora's reply, run speech-to-text, or send messages into PPR. Routing is at the audio-device level, not isolated to the detected browser tab.

The original v0.1, v0.2, v0.3, and v0.4 files, launchers, READMEs, requirements file, and empty project placeholder are not modified by this revision.
