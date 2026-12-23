# Nora Audio Sender v0.7 — audio route diagnostics

This additive revision is designed to identify why audio plays locally but Nora does not hear it. It preserves v0.6 MP4 audio-only support, the large-font scrollable UI, file selection, and playback behavior.

## What v0.7 adds

On startup and every REFRESH DEVICES action, the app records a complete audio-device inventory:

- Every PortAudio device, including input-only, output-only, and duplex devices.
- Device index, exact Windows-reported name, host API, input channel count, output channel count, and default sample rate.
- Available host APIs and their Windows audio backend metadata.
- PortAudio and sounddevice versions.
- Default input/output device indices.
- Detection of virtual playback endpoints (`CABLE Input` or `Voicemeeter Input`) and matching recording endpoints (`CABLE Output` or `Voicemeeter Output`).

The UI now reports whether a recognizable virtual audio route was found. If no virtual playback endpoint exists, it explicitly warns that playback will be heard locally rather than delivered to Nora.

The SEND confirmation also warns when the selected playback device is not recognized as a virtual cable endpoint.

## Logs for review

Every run creates a unique archive containing:

- `nora_audio_sender_v0.7.py` — exact running source.
- `LOG.txt` — readable chronological operational log, including each audio device and route result.
- `DEVICE_DIAGNOSTICS.jsonl` — one machine-readable JSON snapshot per startup/refresh, with full input/output inventory and route-detection results.

The **COPY DIAGNOSTICS** button copies the latest complete device inventory as formatted JSON to the clipboard.

All archive setup and both log files are initialized before the UI starts. If archive creation, source copy, readable log, or diagnostics file initialization fails, the app refuses to run.

## Run

Use `START_NORA_AUDIO_SENDER_v0.7.bat`. It uses the existing `.venv`, checks for MP4 support, and installs requirements only if needed. This launcher uses CMD labels rather than parenthesized command blocks to avoid the earlier batch parsing error.

## MP4 audio-only support

MP4 files are decoded with FFmpeg by selecting only the first audio stream (`-map 0:a:0`) and disabling video (`-vn`), subtitles (`-sn`), and data streams (`-dn`). Only the decoded audio samples are played through the selected output endpoint.

## Scope

The app does not change Nora's browser microphone selection or inspect the browser's live microphone permissions. It diagnoses Windows audio endpoints and warns about playback destinations; it does not yet measure whether Nora's browser is actively receiving the virtual microphone.
