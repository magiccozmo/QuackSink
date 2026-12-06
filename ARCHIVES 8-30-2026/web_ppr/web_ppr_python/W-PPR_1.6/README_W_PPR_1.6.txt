W-PPR 1.6 — CLOUDFLARE WORKER + DURABLE OBJECT
================================================

The W-PPR 1.5.1 directory is not modified.

ARCHITECTURE
------------
Guest browser -> existing static guest page (lingering-lab-0fba.mcozmo.workers.dev)
              -> WSS to new backend Worker /ws
              -> SQLite-backed WPPRoom Durable Object

Host PC      -> W-PPR 1.6 Python process
              -> authenticated outbound WSS to new backend Worker /host
              -> same Durable Object
              -> existing PPR WebGuestNode / FIFO / relay machinery

There is no local listening server, inbound port, cloudflared process, custom
domain, or named Tunnel.

TWO CLOUDFLARE WORKERS
----------------------
1. Existing guest-page Worker: lingering-lab-0fba.mcozmo.workers.dev
   Leave it alone. It continues serving the guest webpage.
2. New backend Worker: w-ppr-bridge.<your-workers-dev-subdomain>.workers.dev
   Deploy this package as a NEW Worker. Do not overwrite the static page Worker.

The guest webpage is unchanged. Guests receive the existing page URL, the
Bridge URL displayed by W-PPR, and the room password displayed by W-PPR.

PREREQUISITES
-------------
- Cloudflare account with Workers & Pages access.
- Node.js 22.12.0 or newer and npm.
- This package pins Wrangler 4.171.0 for repeatable deployment.
- Cloudflare currently lists Windows 11 as its supported Windows environment
  for Wrangler. The deployment helper checks the Node.js version before work.

DEPLOY THE BACKEND
------------------
1. Extract this ZIP to a new folder, separate from W-PPR 1.5.1.
2. Open CMD in the folder containing wrangler.jsonc.
3. Run DEPLOY_WORKER.bat, or run:
      npm install
      npx wrangler login
      npx wrangler deploy
4. Wrangler reports a URL similar to:
      https://w-ppr-bridge.<your-workers-dev-subdomain>.workers.dev
5. Generate a strong secret:
      python -c "import secrets; print(secrets.token_urlsafe(48))"
   Keep it private and copy it temporarily.
6. Run:
      npx wrangler secret put HOST_SECRET
   Paste the generated value when prompted. This sets the Cloudflare secret.
7. Open the Worker health endpoint:
      https://w-ppr-bridge.<your-workers-dev-subdomain>.workers.dev/health
   It should return JSON with ok:true and service w-ppr-worker-durable-object.
   room_active will be false until PPR opens a room.

CONFIGURE PPR
-------------
1. Activate the usual PW Python environment.
2. Run START_W_PPR_1.6.bat.
3. Click WORKER SETUP.
4. Enter the backend Worker HTTPS origin.
5. Paste the exact HOST_SECRET configured with Wrangler.
6. These settings are stored only on this PC, outside the repository/archive:
   %LOCALAPPDATA%\QuackSink\W-PPR\cloudflare_worker_bridge.json

OPEN A ROOM
-----------
1. Start the existing guest page:
      https://lingering-lab-0fba.mcozmo.workers.dev
2. Start W-PPR 1.6 and press OPEN COMMS.
3. W-PPR opens an authenticated outbound WebSocket to the backend Worker.
4. Give guests the existing guest page URL, Bridge URL, and room password.
5. CLOSE COMMS invalidates the password and disconnects guests.

PROTOCOL
--------
Guest /ws sends {type:"join",name,password} and {type:"message",text}.
Guest receives joined, message, presence, recipients, error, and closed.
Python host receives guest_joined, guest_left, join_rejected, and guest_message.
PPR alone routes guest submissions through its existing FIFO and targeting rules.

SECURITY
--------
HOST_SECRET is a Cloudflare secret and a local-only PPR setting. Never add it
to GitHub, chat logs, PPR session archives, or screenshots. The short-lived
room password is newly generated every OPEN COMMS. The Worker never exposes
the PPR browser-control/CDP port. The host opens no inbound listener.

FIRST-BUILD LIMITATION
----------------------
If the host's outbound WebSocket ends unexpectedly, this build closes the
room, invalidates its password, reports the disconnect and removes
WebGuestNodes. Reopen the room to create a new password. Reconnection/recovery
can be added after the basic round trip is verified.

FILES
-----
w_ppr1.6.py, web_ppr_bridge.py, src/worker.js, wrangler.jsonc, package.json,
requirements.txt, START_W_PPR_1.6.bat, DEPLOY_WORKER.bat, w_ppr_config.json,
W-PPR_1.6.CARD and W-PPR_1.6_ROUTING_PROTOCOL.md.
The existing browser guest page is not modified or redeployed.
