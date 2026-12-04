W-PPR 1.1 — COMPLETE PYTHON PACKAGE
=====================================

VERSION 1.1 is a complete new copy based on the repository's current W-PPR 1.0 source.
The W-PPR 1.0 files remain untouched.

FILES
- w_ppr1.1.py              Complete W-PPR relay program.
- web_ppr_bridge.py        Local-only WebSocket room and Cloudflare Quick Tunnel manager.
- START_W_PPR_1.1.bat      Optional Windows launcher.
- package.json             Pinned Puppeteer Core dependency.

WHAT CHANGED IN 1.1
- OPEN COMMS now opens a real connection-details window with separate Bridge URL and Room Password fields.
- COPY URL and COPY PASSWORD copy only the selected value.
- OK closes only the details window. The room and tunnel remain open.
- SHOW CONNECTION DETAILS remains available in the main W-PPR window while the room is open.
- CLOSE COMMS is the control that closes the room, disconnects guests, and invalidates the password.
- cloudflared is found through PATH or common Windows installation folders, including:
  C:\Program Files (x86)\cloudflared\cloudflared.exe
  No manual PATH edit is required for that standard installation.
- Guest password input is trimmed only at the beginning and end to remove accidental pasted whitespace.
- The host log now distinguishes a closed room, unavailable room password, password mismatch, and a full room.
- Guest display names and join outcomes are logged; passwords are NEVER logged.

STARTING FROM YOUR EXISTING PYTHON ENVIRONMENT
1. Pull the new files from GitHub.
2. Use this W-PPR_1.1 folder as a separate package.
3. Activate the same Python virtual environment you use for PPR/W-PPR.
4. In PowerShell, change into this folder and run:
   python .\w_ppr1.1.py
5. Puppeteer Core 25.6.0 must be installed. The existing parent-folder node_modules is reused when
   available. Otherwise run npm install --no-audit --no-fund once in this folder.

The optional START_W_PPR_1.1.bat also uses the active 'python' command. When launched by double-click,
it uses the Windows default Python; running from your activated PowerShell environment is recommended
when you need your existing virtual environment.

WEB COMMS TEST
1. Keep using the existing Cloudflare Worker guest-page address that already serves W-PPR WEB COMMS.
2. Start W-PPR 1.1 and press OPEN COMMS.
3. Copy the Bridge URL from the first field in the details window.
4. Copy the Room Password from the second field.
5. On the guest page, paste each value into its matching field and join.
6. Close the details window with OK if desired. The room stays open.
7. SHOW CONNECTION DETAILS can reopen the dialog at any time.
8. Press CLOSE COMMS only when you intend to end the room.

DIAGNOSTICS
- A successful guest connection is recorded in the W-PPR log.
- Failed joins are recorded as room_closed, room_password_unavailable, password_mismatch, or room_full.
- These diagnostics never include the password itself.
- If the guest still cannot join, save the W-PPR LOG.txt and send it for inspection.

SECURITY / SCOPE
- The bridge binds to 127.0.0.1 and does not expose CDP port 9222 or the PPR admin UI.
- Guests can send room messages but cannot operate PPR controls.
- Each OPEN COMMS session gets a new password.
- Guest display names are self-selected labels, not verified identities.
- The host PC and W-PPR must remain running while guests are connected.
