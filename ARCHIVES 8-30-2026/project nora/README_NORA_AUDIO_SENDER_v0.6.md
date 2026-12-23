# Nora Audio Sender v0.6 — MP4 audio-only support

This additive revision adds MP4 input while preserving the v0.5 file-selection workflow, scrollable large-font interface, and startup archive/log behavior. Earlier versions are left untouched.

## What changed in v0.6

The file picker now accepts MP4 video files. For an MP4, the app invokes its bundled FFmpeg decoder and explicitly selects the first audio stream:

- `-map 0:a:0` selects the first audio track.
- `-vn` disables video processing.
- Subtitle and data streams are also excluded.
- FFmpeg decodes the audio to an in-memory WAV stream at 48 kHz.
- Only that decoded audio is sent to the selected playback device.

No video frames are decoded for playback or transmitted to Nora. If the MP4 has no audio track, the app reports an extraction error.

The existing WAV, FLAC, OGG, AIFF/AIF, and MP3 paths remain unchanged.

## First launch / dependency

The v0.6 launcher reuses the existing `.venv`. It checks for `imageio_ffmpeg`; if missing, it installs `requirements_v0.6.txt`, which includes the original requirements plus `imageio-ffmpeg`.

The FFmpeg-enabled Windows wheel is approximately 39 MB. It is a one-time download; later launches reuse the installed package.

## Run

Double-click `START_NORA_AUDIO_SENDER_v0.6.bat`.

Then:
1. Confirm the detected tab is Nora and the correct playback device is selected.
2. Click **SELECT AUDIO FILE** and choose the MP4.
3. Click **SEND TO NORA**.
4. Confirm the prompt explicitly says MP4 audio-only mode.
5. Use **STOP AUDIO** if needed.

For VB-Audio Cable, choose `CABLE Input` as this app's playback device and `CABLE Output` as Nora's browser microphone. Nora's live conversation must already be running.

## Startup archive and log

Before opening the UI, every launch:

1. Ensures the local `ARCHIVES` directory exists.
2. Creates a unique timestamped `NORA_AUDIO_SENDER_<timestamp>_v0.6` session directory.
3. Copies this exact running Python source file into that directory.
4. Verifies the archived copy exists and matches the source file size.
5. Creates `LOG.txt` and initializes operational logging.

If archive creation, source copying, verification, or log initialization fails, the program refuses to run.

The log records MP4 extraction start/completion/failure and selected audio metadata. It does not store audio or video contents.

## Scope and limitations

This is still the first audio-input proof of concept. The app does not verify which persona is active, interact with Nora's page, capture Nora's reply, run speech-to-text, or send messages into PPR. Audio routing is at the device level, not isolated to the detected tab.

The v0.1 through v0.5 source files, launchers, READMEs, existing requirements file, and original empty placeholder are not modified by this revision.
