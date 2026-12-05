W-PPR 1.5.1 — VERIFIED SPICYCHAT RESPONSE CAPTURE
====================================================

BASE
----
Built from the complete W-PPR 1.5 package. The responsive node-card layout,
SpicyChat host recognition, named-tunnel transport, routing baseline, and
existing UI are retained.

CHANGES IN 1.5.1
----------------
1. Adds a SpicyChat-specific passive network-response capture adapter.
2. Before each SpicyChat submission, W-PPR installs observers for page
   fetch() and XMLHttpRequest traffic.
3. It watches successful POST requests to chat/story-chat endpoints, clones
   the response for inspection, and captures response.message.id and
   nonempty response.message.content.
4. A response is accepted only when its request began after the current
   submission's capture cursor and its message ID is new.
5. SpicyChat's wait and handshake paths use that verified network payload.
   Generic visible DOM text is not accepted as a SpicyChat response fallback.
6. The existing Enter submission fallback is unchanged.

IMPORTANT
---------
The response observer is read-only. It does not rewrite requests, modify
responses, alter page DOM, or install/modify a browser extension. It only
observes the response returned to the SpicyChat page and clones successful
chat responses for local extraction.

The S.AI Toolkit source used for research confirms the SpicyChat chat
response exposes message.id and message.content and that the extension's
interceptors identify the generated message as role 'bot'. The extension's
source does not send the reply text to its own content script; W-PPR performs
its own capture.

UNCHANGED
---------
- web_ppr_bridge.py is byte-for-byte unchanged from W-PPR 1.5.
- Named Cloudflare Tunnel transport, local token storage, and bridge port
  are unchanged.
- Responsive node-card layout and spicychat.ai recognition from 1.5 remain.
- PPR routing, FIFO behavior, voice handling, logging, and other provider
  response-capture paths are otherwise unchanged.
- The deployed W-PPR web browser page is not included, edited, or redeployed.
- No Cloudflare Worker changes are included.

FILES
-----
w_ppr1.5.1.py                    Main W-PPR program
web_ppr_bridge.py                Unchanged bridge companion
w_ppr_config.json                Default starter configuration
START_W_PPR_1.5.1.bat             Windows launcher
package.json                     Package metadata/dependency declaration
W-PPR_1.5.1_ROUTING_PROTOCOL.md  Routing and capture notes
NAMED_TUNNEL_SETUP_1.5.1.txt     Named-tunnel setup procedure
W-PPR_1.5.1.CARD                 Version summary
w_ppr1.5.1_COMPLETE_PYTHON.zip   Complete package archive

STARTING
--------
Run START_W_PPR_1.5.1.bat from this folder inside the usual PW Python
environment. It reuses the existing parent-folder puppeteer-core installation.
It does not install or modify browser packages.

The existing named-tunnel setup remains applicable. The local token remains
outside the repository at:
  %LOCALAPPDATA%\QuackSink\W-PPR\cloudflare_named_tunnel.json

No changes to the PPR browser page are required.
