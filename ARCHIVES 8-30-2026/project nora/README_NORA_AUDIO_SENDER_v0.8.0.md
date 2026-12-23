# Nora Audio Sender v0.8.0

This is an additive version. It does not replace or modify earlier Nora Audio Sender files.

## What changed

- The audio file picker opens in:
  \`D:\QuackSink\ARCHIVES 8-30-2026\project nora\`
- The app automatically selects the best complete virtual audio route it can verify.
- VB-Audio Cable is preferred over VoiceMeeter. Within a route, Windows WASAPI is preferred, with other Windows audio APIs as fallbacks.
- The app displays both sides of the route: the playback endpoint for this app and the matching recording endpoint that must be selected as Nora's browser microphone.
- Ordinary speakers, headphones, and Windows Sound Mapper are never treated as a Nora feed.
- Sending is disabled unless both sides of a recognized virtual route are present. This prevents another local-only playback attempt.
- Existing Nora-tab discovery, MP4 audio-only extraction, larger UI, scroll behavior, and operational archiving remain.

## Launch

Double-click \`START_NORA_AUDIO_SENDER_v0.8.0.bat\`.

The launcher uses the existing project \`.venv\` and \`requirements_v0.7.txt\`.

## Route requirement

A virtual audio driver must be installed and enabled in Windows. For VB-Audio Cable, the app's playback endpoint is normally \`CABLE Input\`; Nora's browser microphone must be set to \`CABLE Output\`.

The app cannot create a Windows microphone endpoint by itself. If no complete pair appears, it will explain that no route exists and will not play the audio to ordinary speakers.

## Run archive and logs

Before opening the UI, the app creates a unique folder under the project's \`ARCHIVES\` directory, copies the exact running source into it, and creates \`LOG.txt\` plus \`DEVICE_DIAGNOSTICS.jsonl\`. It fails closed if archive initialization fails.
