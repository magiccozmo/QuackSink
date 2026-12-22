# Nora Audio Sender v0.3 — larger, easier-to-read interface

This is an additive revision of the first Nora audio-file input experiment. It leaves v0.1 and v0.2 untouched.

## What changed in v0.3

The interface now uses larger typography and more generous spacing:

- Main title: 24-point bold.
- Main explanatory text: 13-point.
- General controls and labels: 12-point.
- Section headings: 14-point bold.
- Buttons: 12-point bold with larger click targets.
- Window opens at 1120 × 800 pixels, with a 960 × 700 minimum.

The window can still be resized. The larger type is intended to make the controls easier to read without changing the audio-routing experiment.

## Run

Double-click `START_NORA_AUDIO_SENDER_v0.3.bat`.

The launcher reuses the project's existing `.venv` and dependencies. It installs requirements only if imports are missing.

## Startup archive and log

Before opening the UI, every launch:

1. Ensures the local `ARCHIVES` directory exists.
2. Creates a unique timestamped `NORA_AUDIO_SENDER_<timestamp>_v0.3` session directory.
3. Copies this exact running Python source file into that directory.
4. Verifies the archived copy exists and matches the source file size.
5. Creates `LOG.txt` and initializes operational logging.

If archive creation, source copying, verification, or log initialization fails, the program refuses to run.

## Functionality

The application still discovers Nuance Labs browser tabs through local Chromium CDP (default `http://127.0.0.1:9222`), lets the operator select an audio file, and plays it to the chosen audio output device.

For VB-Audio Cable, choose `CABLE Input` as this app's playback device and `CABLE Output` as Nora's browser microphone. Confirm Nora is selected and her live conversation is running.

This remains only the first audio-input proof of concept. It does not verify which persona is active, interact with Nora's page, capture Nora's reply, run speech-to-text, or send messages into PPR. Routing is at the audio-device level, not isolated to the detected browser tab.

The original v0.1 and v0.2 files, launchers, READMEs, requirements file, and empty project placeholder are not modified by this revision.
