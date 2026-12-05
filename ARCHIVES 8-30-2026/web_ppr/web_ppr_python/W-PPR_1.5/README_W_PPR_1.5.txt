W-PPR 1.5 — NODE LAYOUT AND SPICYCHAT RECOGNITION
===================================================

BASE
----
Built from the current W-PPR 1.4.1_NAMED_TUNNEL package.
The existing named-tunnel transport and PPR routing baseline are retained.

ONLY CHANGES IN 1.5
-------------------
1. The ACTIVE NODES area now uses responsive node cards with a minimum card
   width. Node names wrap on their own row; VOICE, voice ON/OFF, and EDIT
   HANDLES controls occupy a separate row. This prevents controls from
   overlapping as more nodes are discovered or when labels are long.
2. The browser-host detector recognizes spicychat.ai and its subdomains as
   the node name SpicyChat. SpicyChat has generic input/output selector
   fallbacks; structural DOM analysis still runs normally.

UNCHANGED
---------
- web_ppr_bridge.py is an unchanged copy from W-PPR 1.4.1.
- Named Cloudflare Tunnel transport, local token storage, and bridge port
  remain unchanged from W-PPR 1.4.1.
- PPR routing, FIFO behavior, voice handling, logging, and relay state logic
  are otherwise unchanged.
- The deployed W-PPR web browser page is not included, edited, or redeployed.
- No Cloudflare Worker changes are included in this version.

FILES
-----
w_ppr1.5.py                 Main W-PPR program
web_ppr_bridge.py           Unchanged bridge companion
w_ppr_config.json           Default starter configuration
START_W_PPR_1.5.bat         Windows launcher
package.json                Package metadata/dependency declaration
W-PPR_1.5_ROUTING_PROTOCOL.md
NAMED_TUNNEL_SETUP_1.5.txt  Same named-tunnel setup procedure as 1.4.1
W-PPR_1.5.CARD             Version summary
w_ppr1.5_COMPLETE_PYTHON.zip Complete package archive

STARTING
--------
Run START_W_PPR_1.5.bat from this folder inside the usual PW Python environment.
The launcher continues to reuse the existing parent-folder puppeteer-core
installation. It does not install or modify browser packages.

The existing named-tunnel setup remains applicable. The local token remains
outside the repository at:
  %LOCALAPPDATA%\QuackSink\W-PPR\cloudflare_named_tunnel.json

No changes to the PPR browser page are required.
