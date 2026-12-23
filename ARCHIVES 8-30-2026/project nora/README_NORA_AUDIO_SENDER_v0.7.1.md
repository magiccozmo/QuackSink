# Nora Audio Sender v0.7.1 — diagnostic JSONL correction

This is an additive correction to v0.7. It keeps the complete audio-device inventory and user interface, and corrects the line delimiter used when appending snapshots to `DEVICE_DIAGNOSTICS.jsonl`. Each refresh now writes one valid JSON object per physical line, so the file is proper JSON Lines and can be parsed/read reliably.

It also corrects the archive initializer's return type annotation to reflect its three returned paths. No behavior or device-detection rules change.

## Run

Use `START_NORA_AUDIO_SENDER_v0.7.1.bat`. It reuses the existing `.venv`, checks for MP4 support, and uses CMD labels rather than parenthesized command blocks.

## Diagnostic output

Each run creates a fresh archive with:
- `nora_audio_sender_v0.7.1.py` — exact running source.
- `LOG.txt` — readable chronological log of all enumerated Windows audio input/output devices, host APIs, device channel counts, default sample rate, default device indices, route detection, and selected playback device.
- `DEVICE_DIAGNOSTICS.jsonl` — one valid JSON object per line for startup and every device refresh.

The UI's route status explicitly says whether virtual playback and recording endpoints were detected. **COPY DIAGNOSTICS** copies the latest full device inventory to the clipboard.

The startup archive, source copy, readable log, and JSONL diagnostics file are initialized before the UI is started. Failure of any required initialization step prevents the app from running.

MP4 audio-only handling, scrollable large-font UI, separate file selection/send buttons, and the warnings for physical playback devices are retained. Earlier source files and the empty project placeholder remain untouched.
