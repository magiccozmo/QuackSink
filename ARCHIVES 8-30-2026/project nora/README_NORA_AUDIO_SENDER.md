# Nora Audio Sender — first PPR proof of concept

This is the first, deliberately narrow Nora experiment: find the Nuance Labs page in the already-running PPR-controlled browser, choose an audio file, and play that file into a virtual audio cable that Nora's browser is using as its microphone.

It is not yet a PPR node, does not use the PPR message router, and does not capture Nora's replies.

## What it does

1. Checks the local Chromium DevTools endpoint used by W-PPR (default: http://127.0.0.1:9222).
2. Finds page targets on app.nuancelabs.ai or nora.nuancelabs.ai.
3. Enables SEND when a matching page and an audio playback device are selected.
4. Opens a normal Windows file picker.
5. Plays the selected file to the chosen output device.
6. Provides STOP AUDIO to interrupt playback.

The app is read-only with respect to the browser page. It does not click, navigate, inject scripts, or upload a file to the site.

## Audio routing requirement

A browser microphone receives audio from an input device. To feed a file into that microphone without physically speaking, use a virtual audio cable.

With VB-Audio Virtual Cable:

- Set Nora's browser microphone input to CABLE Output (the recording/input side).
- In this app, choose CABLE Input (the playback/output side).
- Start Nora's conversation after the microphone selection is set.
- Keep the selected virtual cable as Nora's microphone while testing.

Official VB-Audio Cable page: https://vb-audio.com/Cable/

The app may also work with another virtual audio device, provided you select its playback endpoint here and its matching recording endpoint as the browser microphone.

Important: this is audio-device routing, not tab-isolated injection. Any other application or browser tab using the same virtual microphone may also receive the audio. The app detects the Nuance Labs tab, but does not verify that Nora (rather than Emma) is selected inside the page. Confirm Nora is selected and that her live conversation is already running before sending.

## Browser requirement

W-PPR's current Chromium transport attaches through CDP on 127.0.0.1:9222. Keep using the browser instance started/controlled by PPR. The Nora Audio Sender does not launch a second browser.

If the app cannot find the tab:

- Confirm the PPR-controlled browser is running.
- Confirm its remote-debugging endpoint is available on port 9222.
- Confirm the Nora page is open in that browser.
- Use SCAN NOW or wait for the automatic scan.

The CDP address field accepts a local origin such as http://127.0.0.1:9222. For safety, remote CDP hosts are rejected.

## Install and run

Requirements: Windows, Python 3.10 or newer, and a Chromium-family browser started with the PPR CDP endpoint.

Double-click START_NORA_AUDIO_SENDER.bat. On first run it creates a local .venv folder and installs the packages in requirements.txt. Subsequent starts reuse that environment.

For the first test, use a short PCM WAV file at 44.1 kHz or 48 kHz. FLAC, OGG, AIFF and MP3 decoding depend on the formats supported by the installed libsndfile build. If a file or sample rate is unsupported, the app reports the error rather than silently converting it.

## First-test checklist

1. Install/configure a virtual audio cable.
2. In Windows/browser site microphone settings, select the cable's recording endpoint for Nora.
3. Start a live Nora conversation.
4. Start this app and wait for the Nuance Labs tab to be detected.
5. Select the cable's playback endpoint in the app.
6. Press SEND, choose a short WAV file, and confirm.
7. Watch/listen for Nora to receive the file audio as microphone input.
8. Use STOP AUDIO if needed.

## Scope and known limits

- No STT.
- No capture or routing of Nora's audio response.
- No PPR message transport.
- No automatic Nora call start/end.
- No page interaction or persona-selection inspection.
- No session renewal or time-limit handling.
- No simultaneous speaker mixing or FIFO queue.
- Playback must be supported by the selected audio device at the file's sample rate. For the first test, use common 44.1 kHz or 48 kHz PCM WAV audio.
