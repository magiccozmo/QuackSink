W-PPR 1.2 — COMPLETE HOST PACKAGE
==================================

WHAT CHANGED
------------
W-PPR 1.2 makes Web Comms guests first-class relay nodes.

- An accepted guest WebSocket connection creates an active virtual node immediately.
- The connection itself is the guest activation/handshake. No Library introduction or LLM tab is required.
- Each connected guest is shown separately in the Active Nodes panel.
- Guest nodes use their own WebSocket transport. They do not go through Puppeteer.
- The shared relay works with Cozmo and one or more Web guests even when ZERO LLM tabs are active.
- Host messages travel to connected guests through the normal relay cycle.
- Human guests do not block the relay waiting for an automated response; their replies arrive asynchronously.
- Guest disconnect removes that guest's node. Closing Web Comms removes all guest nodes.
- CLEAR removes browser LLM nodes but preserves guests that are still connected.
- Browser LLMs are processed before Web guests so guests receive the host message and LLM replies from that relay pass.

FILES
-----
- w_ppr1.2.py
- web_ppr_bridge.py
- START_W_PPR_1.2.bat
- package.json
- w_ppr1.2_COMPLETE_PYTHON.zip

INSTALL / TEST
--------------
1. Pull the new W-PPR_1.2 folder from GitHub.
2. Use this as a separate version; W-PPR 1.1a remains untouched.
3. Activate the same Python virtual environment you use for W-PPR.
4. Start with START_W_PPR_1.2.bat, or run:
   python .\w_ppr1.2.py

PUPPETEER
---------
The launcher and Python source retain the 1.1a dependency-path discovery. They reuse an
existing puppeteer-core installation from this folder or a parent QuackSink folder.
No duplicate npm installation is needed when the existing parent installation is found.

WEB COMMS
---------
Keep the existing Cloudflare Worker guest page exactly as it is. No Worker or guest-page
redeployment is required for W-PPR 1.2.

Open COMMS, copy the Bridge URL and room password, and give those to the guest. When the
guest connects, a 🌐 guest node should appear in Active Nodes. With only Cozmo and that
guest connected, type a normal message in the W-PPR input and press SEND. The guest
receives it; a guest reply addressed to Cozmo appears in the W-PPR conversation; Cozmo
can then reply through the same input.

The Cloudflare Quick Tunnel remains the same 1.1a mechanism. A Cloudflare 429 is a
tunnel-provisioning issue, separate from the relay-node architecture.

SECURITY
--------
Room passwords and tunnel credentials are not written to source or logs. The local
WebSocket server remains bound to 127.0.0.1; only the temporary Cloudflare tunnel exposes
the room endpoint.
