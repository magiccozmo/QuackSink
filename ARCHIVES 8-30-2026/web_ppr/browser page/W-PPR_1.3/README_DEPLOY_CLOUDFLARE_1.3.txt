W-PPR 1.3 — CLOUDFLARE PAGES DEPLOYMENT
========================================
Deploy this new folder as a separate Cloudflare Pages project or version.
Upload index.html and _headers (or the complete 1.3 browser ZIP). Do not replace
any earlier guest page.

The page connects to the host WebSocket bridge at /ws. The host gives guests
the current Quick Tunnel URL and room password. Browser submissions contain
only {type:"message",text:"..."}; PPR owns all identity and routing decisions.
