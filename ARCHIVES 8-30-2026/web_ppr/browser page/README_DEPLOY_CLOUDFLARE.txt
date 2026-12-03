W-PPR WEB COMMS — CLOUDFLARE PAGES PACKAGE
==========================================

CONTENTS
- index.html   Complete browser guest page.
- _headers     Basic browser security headers.

DEPLOYMENT
1. Open Workers & Pages in Cloudflare.
2. Create a NEW Pages project and choose Direct Upload / drag and drop.
3. Upload this ZIP as-is and deploy. Keep it separate from any unrelated Worker or site.
4. Save the Pages URL. Guests need this page URL plus the live Bridge URL and room password shown by W-PPR.

JOINING
1. Start w_ppr1.0.py on the host PC.
2. Press OPEN COMMS. W-PPR starts its local WebSocket bridge and cloudflared Quick Tunnel.
3. W-PPR displays a temporary https://....trycloudflare.com bridge URL and room password.
4. Give guests the Pages URL, the bridge URL, and the password.
5. Guests enter the bridge URL, select a display name, enter the password, then choose Cozmo, Broadcast, or an active relay node.
6. CLOSE COMMS disconnects guests, invalidates the password, and stops the tunnel.

IMPORTANT
- The Pages URL is the guest page. The Quick Tunnel URL is the live bridge endpoint. They are different URLs.
- A Quick Tunnel hostname is temporary and changes when a new tunnel is opened.
- The host PC must remain on and W-PPR must remain open while guests are connected.
- The host must install cloudflared separately; it is not included in this browser ZIP.
- Web Comms uses WSS through the HTTPS tunnel. It does not expose PPR's browser-control port.
- A room password is generated per OPEN COMMS session. Share it only with intended guests.
- Display names are self-selected labels, not verified identities.

Official Cloudflare references:
https://developers.cloudflare.com/pages/get-started/direct-upload/
https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/
https://developers.cloudflare.com/network/websockets/

This is the Cloudflare Pages package. The host-side program is in the separate Python ZIP.
