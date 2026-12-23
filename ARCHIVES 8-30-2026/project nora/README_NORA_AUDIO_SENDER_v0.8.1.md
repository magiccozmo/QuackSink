# Nora Audio Sender v0.8.1

This is an additive version. Earlier Nora Audio Sender files are left untouched.

Default file-picker directory:
D:\QuackSink\ARCHIVES 8-30-2026\project nora

Changes:
- Automatically selects the best complete virtual audio route detected in Windows.
- Prefers VB-Audio Cable, then VoiceMeeter; prefers Windows WASAPI within the selected route.
- Displays both endpoints: the app playback endpoint and the microphone endpoint Nora must use.
- Ordinary speakers, headphones, and Windows Sound Mapper are not accepted as Nora feed routes.
- Send is disabled unless both matching virtual endpoints are present.
- Existing Nora tab discovery, MP4 audio-only extraction, larger UI, scrolling, and logs are retained.

Launch START_NORA_AUDIO_SENDER_v0.8.1.bat. It uses the existing project .venv and requirements_v0.7.txt.

VB-Audio Cable normally uses CABLE Input for this app's playback and CABLE Output as Nora's browser microphone. The app cannot create a Windows microphone endpoint by itself. If Windows reports no complete virtual pair, the app will not send audio to ordinary speakers.

Before the UI opens, the app creates a unique session archive under the project's ARCHIVES folder, copies the exact running source, and creates LOG.txt and DEVICE_DIAGNOSTICS.jsonl. It fails closed if archive initialization fails.