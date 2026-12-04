W-PPR WEB COMMS 1.1 — CLOUDFLARE WORKER / PAGES PACKAGE
==========================================================

This package contains the updated guest page for W-PPR 1.1.

CONTENTS
- index.html
- _headers

DEPLOYMENT
You already have the guest page running at your Cloudflare Worker address:
https://lingering-lab-0fba.mcozmo.workers.dev/

Keep that existing Worker and hostname. Do not delete it or create another project for this test.
Replace the currently served static page with the contents of w_ppr_web_comms_cloudflare_1.1.zip, using
the same Cloudflare deployment method you used for the existing page. The ZIP has index.html and
_headers at its root.

This page is also compatible with a Cloudflare Pages static-site deployment, but Pages is not required.
A workers.dev URL is a valid guest-page address for this setup.

TESTING
1. Open the existing Worker guest-page URL.
2. Start W-PPR 1.1 on the host PC and press OPEN COMMS.
3. Copy the Bridge URL and Room Password from the W-PPR details window.
4. Paste them into the matching guest-page fields and join.

The guest page removes accidental whitespace at the beginning/end of pasted passwords. It does not
alter any characters inside a password.

The Bridge URL is a temporary Quick Tunnel address. It is NOT the same as the guest-page URL.
The room password changes every time OPEN COMMS creates a new room.

CLOSE COMMS in W-PPR ends the room, disconnects guests, and invalidates the password.
