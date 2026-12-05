W-PPR 1.4.1 — NAMED CLOUDFLARE TUNNEL HOST PACKAGE
==================================================
Built from the complete W-PPR 1.3 source and bridge. Earlier versions remain untouched.
This corrected 1.4.1 package supersedes the initial 1.4 named-tunnel draft.

WHAT CHANGED
------------
- Replaces ephemeral Cloudflare Quick Tunnel creation with a persistent,
  remotely-managed Cloudflare Tunnel.
- Uses the stable public hostname assigned in Cloudflare.
- Uses a fixed local bridge origin: http://127.0.0.1:8765
- Adds a TUNNEL SETUP button to save the public hostname and tunnel token.
- Stores the tunnel token outside the repository and outside session archives:
  %LOCALAPPDATA%\QuackSink\W-PPR\cloudflare_named_tunnel.json
- Does not write the token to the PPR log, Python config, source archive, or ZIP.
- W-PPR starts and stops its cloudflared connector with OPEN COMMS / CLOSE COMMS.
- The deployed W-PPR 1.3 browser guest page remains compatible; no browser-page
  redeployment is required for the tunnel change.

ONE-TIME CLOUDFLARE SETUP
-------------------------
A domain zone active in your Cloudflare account is required for a stable public
hostname.

1. In Cloudflare Dashboard, open Networking > Tunnels (some dashboards show
   Networks > Connectors > Cloudflare Tunnels).
2. Create a new tunnel using the Cloudflared connector. Suggested tunnel name:
   w-ppr-bridge
3. Open the new tunnel and add a Published Application route / public hostname:
   - Hostname: choose a free hostname in one of your Cloudflare-managed domains,
     for example ppr.yourdomain.com
   - Service type: HTTP
   - URL: 127.0.0.1:8765
4. Save the route.
5. On the tunnel Overview page, reveal and copy the complete Tunnel Token.
   Copy the token itself, not the whole cloudflared install command.
6. Do NOT install cloudflared as a separate Windows service for this setup.
   W-PPR starts the connector itself when OPEN COMMS is pressed.

W-PPR SETUP
-----------
1. Start this version with START_W_PPR_1.4.1.bat inside the usual PW venv.
2. Click TUNNEL SETUP.
3. Enter the public hostname you configured in Cloudflare.
4. Paste the complete tunnel token. It is stored locally outside this folder.
5. Click OPEN COMMS. W-PPR starts its local WebSocket bridge on port 8765,
   starts cloudflared tunnel run with the saved token, and waits for a registered
   Cloudflare connection.
6. Copy the stable https hostname and room password from the PPR dialog.
7. Guests open the already-deployed W-PPR browser page, paste the stable bridge
   hostname and password, and join.

TEST / DIAGNOSTICS
------------------
- The tunnel is considered ready only after cloudflared reports
  "Registered tunnel connection".
- Recent cloudflared output is shown when registration fails or times out.
  The tunnel token is redacted from captured lines.
- If port 8765 is already in use, W-PPR reports that directly.
- Closing Web Comms closes guest sockets, the local bridge, and the connector
  process. The named tunnel and its public hostname remain configured
  in Cloudflare for the next session.

IMPORTANT
---------
- The tunnel token is a credential. Never paste it into chat, GitHub, the session
  log, or a repository config. W-PPR's local settings file is outside the repo.
- A named Tunnel avoids requesting a new trycloudflare.com hostname every time.
  It does not guarantee Cloudflare's edge service can never have an outage.
- W-PPR 1.3 remains available and untouched as a reference/rollback version.
