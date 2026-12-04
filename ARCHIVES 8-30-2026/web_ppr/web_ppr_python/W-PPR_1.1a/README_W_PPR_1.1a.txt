W-PPR 1.1a — COMPLETE HOST PACKAGE
====================================

This is a complete new host-side package based on W-PPR 1.1.
W-PPR 1.1 remains untouched. The Cloudflare guest page is NOT changed and does NOT need redeployment.

HOTFIX
- Puppeteer Core discovery checks the W-PPR folder and every ancestor directory for node_modules.
- It can reuse the existing D:\QuackSink\node_modules installation or the existing
  D:\QuackSink\ARCHIVES 8-30-2026\web_ppr\web_ppr_python\node_modules installation.
- The discovered ancestor node_modules folders are passed to the Node process through NODE_PATH.
- If the package is missing, the startup error reports the locations checked.
- No duplicate installation is required when a parent QuackSink installation already exists.

FILES
- w_ppr1.1a.py
- web_ppr_bridge.py
- START_W_PPR_1.1a.bat
- package.json
- w_ppr1.1a_COMPLETE_PYTHON.zip

INSTALL / TEST
1. Pull the new package from GitHub.
2. Use the separate W-PPR_1.1a folder.
3. Activate your existing Python virtual environment in PowerShell.
4. Run:
   python .\w_ppr1.1a.py

The program searches parent folders automatically for Puppeteer Core. The optional BAT launcher also
checks the parent folders before starting.

WEB COMMS
- Keep your existing Cloudflare Worker guest page exactly as it is.
- No guest-page redeployment is required.
- The existing Bridge URL / password dialog, separate copy buttons, persistent SHOW CONNECTION DETAILS
  button, and password-safe join diagnostics are retained from W-PPR 1.1.
- The Quick Tunnel HTTP 429 is a separate Cloudflare provisioning issue. This hotfix does not claim to
  resolve that Cloudflare-side response.

NEXT TUNNEL STEP
After confirming that the browser scan works, test Quick Tunnel once more. If Cloudflare continues
returning 429, the next option is a remotely-managed named Cloudflare Tunnel. It needs a tunnel
configured in the Cloudflare dashboard and a local tunnel token. Keep that token private and never
put it in GitHub or an archive.
