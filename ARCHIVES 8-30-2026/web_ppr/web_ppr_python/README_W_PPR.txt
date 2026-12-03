W-PPR 1.0 — COMPLETE PYTHON PACKAGE
=====================================

This is a new W-PPR copy based on the complete archived PPR 1.94b source.
The original PPR 1.94b file and archive are not modified.

FILES
- w_ppr1.0.py           Complete relay program, retaining the PPR 1.94b relay/UI/browser features.
- web_ppr_bridge.py    Local-only WebSocket room + Cloudflare Quick Tunnel manager.
- START_W_PPR.bat      Windows launcher; installs pinned Puppeteer Core on first run.
- package.json         Node dependency declaration.

START
1. Extract the entire ZIP into its own folder, for example:
   D:\QuackSink\ARCHIVES 8-30-2026\web_ppr\web_ppr_python\
2. Double-click START_W_PPR.bat.
3. The launcher checks for Node.js/npm and installs puppeteer-core 25.6.0 when needed.
4. W-PPR follows the existing PPR browser/CDP startup sequence.

REQUIREMENTS
- Windows 10/11.
- Python 3.10 or later.
- Node.js with npm (current supported LTS recommended).
- A Chromium-family browser supported by the existing PPR browser bootstrap.
- cloudflared is required only when OPEN COMMS is pressed. Install separately and ensure
  cloudflared.exe is available on PATH:
  https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/

WEB COMMS
1. Deploy w_ppr_web_comms_cloudflare.zip as a separate Cloudflare Pages Direct Upload project.
2. Start W-PPR and press OPEN COMMS.
3. W-PPR opens a local WebSocket server bound only to 127.0.0.1 and starts a Cloudflare Quick Tunnel.
4. Share the Pages URL, temporary bridge URL, and temporary room password with intended guests.
5. Guests choose any display name and can send to Cozmo, Broadcast, or an active relay node.
6. CLOSE COMMS closes the bridge/tunnel, invalidates the password, and disconnects guests.
7. Closing W-PPR also closes the room.

ARCHIVES AND CONFIGURATION
- New archive folders use the w_ppr_ prefix and version v1.0.
- W-PPR uses w_ppr_config.json, keeping these settings separate from PPR's qs_config.json.
- Existing PPR archives remain untouched.

OPTIONAL KOKORO VOICE
The existing Kokoro integration remains available as before and is loaded lazily.
If you select a Kokoro voice, install the appropriate Kokoro/PyTorch/NumPy/sounddevice packages
for your hardware. They are not installed automatically because PyTorch packages are large and
vary by CPU/GPU configuration. Native browser voices do not require those optional packages.

SECURITY
- The bridge binds to 127.0.0.1 and never exposes CDP port 9222 or the PPR admin UI.
- Guests can send room messages but cannot operate PPR controls.
- Each room uses a newly generated password.
- Guest display names are labels, not verified identities. Use this for invited guests.

TEST STATUS
ZIP entries and CRC values are validated during packaging. This environment cannot launch the
Windows GUI, local browser profile, cloudflared process, or remote guest browser. Those
end-to-end checks must be completed on the host PC. No tunnel is started automatically.
