W-PPR 1.6.1 ROUTING AND STATE NOTES
======================================

Cloudflare transport and Durable Object protocol are unchanged from W-PPR 1.6.
The Python host connects to /host; browser guests connect to /ws.
The Durable Object continues to own room state, guest presence, public history,
recipient directory, and guest WebSocket identity.

GPT COMPOSER SAFETY
-------------------
W-PPR 1.6.1 changes only how the Python controller identifies the ChatGPT
prompt composer. The previous broad selector included every textarea,
contenteditable element, and role=textbox on the page. This was unsafe when
other editable controls (including WritingBlocks and code editors) were
present in the ChatGPT page.

The new selector requires positive ChatGPT-specific identity:
- #prompt-textarea (contenteditable, textbox, or textarea form)
- textarea[name="prompt-textarea"]
- data-testid="prompt-textarea"
- or an editable control explicitly labelled/placeholder-marked for ChatGPT.

Generic editable controls are never send candidates. The broad inventory is
used only for diagnostics after strict lookup fails. No field contents or
values are collected in that inventory. If no unique, visible, enabled
ChatGPT-specific composer is found, PPR refuses to send.

Relay/FIFO/target routing, WebGuestNode handling, and Cloudflare bridge
methods are carried forward unchanged.
