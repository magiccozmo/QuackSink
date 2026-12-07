W-PPR WEB COMMS — CLOUDFLARE PAGES PACKAGE 1.4
================================================

VERSION
- Browser guest page: W-PPR WEB v1.4
- Base: latest archived browser page v1.3.
- Browser-page-only release.

WHAT CHANGED IN 1.4
- After joining, the connection panel collapses and the chat takes the available width.
- The connected header shows connection status and LEAVE ROOM.
- SEND ALL sends ordinary public text.
- PM uses selectable checkboxes for currently listed PPR nodes.
- On join, the page requests the current PPR node list. The checkbox list also refreshes when PPR announces node-list changes.
- PM builds the existing targeted-message syntax automatically: !>>target1,target2: message text<<!
- Guests do not need to type or know the targeting syntax.
- The visible version appears in the page header and footer.

DEPLOYMENT
1. Download w_ppr_web_comms_cloudflare_1.4.zip from this folder.
2. In Cloudflare Workers & Pages, open the existing W-PPR guest Pages project.
3. Deploy this ZIP as a new Direct Upload deployment. For an isolated test, use a separate Pages project.
4. Keep the existing Pages URL; guests continue using that same page URL.
5. Join with the Bridge URL and temporary room password supplied by the W-PPR host.

NO BACKEND CHANGES
- Only the browser guest page changes.
- No W-PPR Python files, Worker, Durable Object, WebSocket envelope, or bridge protocol are changed.
- SEND ALL sends {type:"message", text:<plain text>}.
- PM sends {type:"message", text:<PPR targeted segment>}.
- The existing PPR host validates recipients and performs message routing.

RECIPIENT LIST DETAILS
- Node entries are populated from PPR's "Node ID's Changed" announcement.
- One checkbox represents one node. The first handle listed for that node is used as its PM destination; all handles are displayed for reference.
- Newly listed nodes are unchecked by default. Selections remain while the selected nodes stay online.
- PM stays disabled until at least one node is selected.

PACKAGE CONTENTS
- index.html
- _headers
- README_DEPLOY_CLOUDFLARE_1.4.txt

U B U / We Be We
