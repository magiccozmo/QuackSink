# Nora Audio Sender v0.4 — scrollable interface

This is an additive revision of the Nora audio-file input experiment. It leaves v0.1, v0.2, and v0.3 untouched.

## What changed in v0.4

- The entire interface is inside a scrollable content area.
- A vertical scrollbar is always available on the right.
- The Windows mouse wheel scrolls the interface, including when the pointer is over controls.
- The content width follows the window width; explanatory text wraps to fit.
- The default window is 980 × 680 and can be reduced to 720 × 500, allowing it to fit smaller displays.
- The larger, more readable v0.3 fonts and larger buttons are retained.

## Run

Double-click `START_NORA_AUDIO_SENDER_v0.4.bat`.

The launcher reuses the project's existing `.venv` and dependencies. It installs requirements only if imports are missing.

## Startup archive and log

Before opening the UI, every launch:

1. Ensures the local `ARCHIVES` directory exists.
2. Creates a unique timestamped `NORA_AUDIO_SENDER_<timestamp>_v0.4` session directory.
3. Copies this exact running Python source file into that directory.
4. Verifies the archived copy exists and matches the source file size.
5. Creates `LOG.txt` and initializes operational logging.

If archive creation, source copying, verification, or log initialization fails, the program refuses to run.

## Functionality

The application still discovers Nuance Labs browser tabs through local Chromium CDP (default `http://127.0.0.1:9222`), lets the operator select an audio file, and plays it to the chosen audio output device.

For VB-Audio Cable, choose `CABLE Input` as this app's playback device and `CABLE Output` as Nora's browser microphone. Confirm Nora is selected and her live conversation is running.

This remains only the first audio-input proof of concept. It does not verify which persona is active, interact with Nora's page, capture Nora's reply, run speech-to-text, or send messages into PPR. Routing is at the audio-device level, not isolated to the detected browser tab.

The original v0.1, v0.2, and v0.3 files, launchers, READMEs, requirements file, and empty project placeholder are not modified by this revision.
