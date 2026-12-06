W-PPR 1.6.1 — GPT COMPOSER SAFETY NOTES
=========================================

ROOT CAUSE IN W-PPR 1.6
-----------------------
GPT_COMPOSER_SELECTOR included:
  #prompt-textarea, textarea, [contenteditable="true"], [role="textbox"]

That allowed unrelated editable fields to enter GPT candidate scoring. The
scorer also gave points for generic words such as "message" and "prompt".
A WritingBlock/editor could therefore appear eligible.

SAFETY RULE IN 1.6.1
--------------------
Only selectors with a positive ChatGPT-specific identity are candidates.
Generic textboxes are never fallback candidates. If strict candidates are
absent or ambiguous, PPR refuses the send.

The diagnostic inventory is deliberately separate from the candidate
selector. It reports visible editable element attributes and limited parent
metadata, but never field values or text content.

SUPPORTED IDENTITY CUES
-----------------------
- #prompt-textarea (contenteditable, textbox, or textarea)
- textarea[name="prompt-textarea"]
- data-testid="prompt-textarea"
- aria-label, placeholder, or data-placeholder containing "ChatGPT"

The current ChatGPT composer has been independently observed using
#prompt-textarea as a ProseMirror contenteditable textbox and an accessible
label such as "Chat with ChatGPT". Other current automation references use
the ChatGPT-specific accessible labels "Chat with ChatGPT", "Message ChatGPT",
or "Ask ChatGPT", with #prompt-textarea as a fallback.

MANUAL ACCEPTANCE TEST
----------------------
1. Start PPR 1.6.1 with the normal ChatGPT tab open.
2. Inspect PPR log for GPT COMPOSER BOUND.
3. Confirm the bound candidate is the actual ChatGPT composer.
4. Add/use a WritingBlock or other editable UI surface on the ChatGPT page.
5. Trigger another safe test send.
6. Confirm PPR continues to bind the ChatGPT composer, never the WritingBlock.
7. If no ChatGPT-specific candidate is present, confirm PPR refuses to send
   and logs GPT-COMPOSER-DIAG rather than choosing a generic textbox.

No test prompt text is stored in the diagnostic inventory.
