# Nora Audio Sender v0.2 — startup archive and operational log

This is the archived/logged revision of the first Nora audio-file input experiment.

## New in v0.2

Every launch performs these steps before opening the UI:

1. Ensures the local \`ARCHIVES\` directory exists beside the application.
2. Creates a unique timestamped session directory named \`NORA_AUDIO_SENDER_<timestamp>_v0.2\`.
3. Copies the exact running Python source file into that session directory.
4. Verifies the archived copy exists and has the same byte size as the running source.
5. Creates \`LOG.txt\` in that session directory and opens the operational logger.
6. Only then creates the application UI.

If the archive directory, source copy, or log cannot be created, the application refuses to start. It does not silently run without an archive.

The log records startup, browser discovery results, detected Nuance Labs page targets, audio-device enumeration failures, selected audio file metadata, playback start/completion/failure, STOP AUDIO, and shutdown. Audio contents are not stored in the log.

## Archive layout

Each run creates a new directory. No previous run is reused or overwritten.

\`\`\`
project nora/
  ARCHIVES/
    NORA_AUDIO_SENDER_Dec 22 2026 06_30_00_PM_v0.2/
      nora_audio_sender_v0.2.py
      LOG.txt
    NORA_AUDIO_SENDER_Dec 22 2026 06_45_00_PM_v0.2/
      nora_audio_sender_v0.2.py
      LOG.txt
\`\`\`

The timestamp above is illustrative. The app uses the local Windows date/time when it starts.

## Run

Double-click \`START_NORA_AUDIO_SENDER_v0.2.bat\`.

The launcher reuses the project directory's existing \`.venv\` if it exists and installs the requirements only when needed. The original v0.1 source, launcher, README, requirements file, and placeholder are left untouched.

## Functionality retained

- Detects a Nuance Labs page through W-PPR's local CDP endpoint (default \`http://127.0.0.1:9222\`).
- Enables SEND when a Nuance Labs page and playback device are selected.
- Opens the Windows audio file picker.
- Plays the chosen file into the selected audio output device.
- Provides STOP AUDIO.

Use a virtual audio cable (for example VB-Audio Cable): choose CABLE Input as this app's playback device and CABLE Output as Nora's browser microphone input. Confirm Nora is selected and her live conversation is running.

This is still only the first audio-in proof of concept. It does not inspect persona selection, interact with Nora's UI, capture Nora's reply, run STT, or send messages into the PPR router. Device-level virtual-microphone routing is not isolated to the detected tab.

See the v0.1 README for the full first-test checklist and troubleshooting notes.
