W-PPR 1.6.1 — CHATGPT COMPOSER SAFETY RELEASE
================================================

This is a complete, additive W-PPR source directory. W-PPR 1.6 remains
unchanged. This release carries forward the working Cloudflare Worker /
Durable Object bridge and fixes GPT composer identification.

WHAT CHANGED IN 1.6.1
---------------------
W-PPR 1.6 used a broad GPT selector that included every textarea,
contenteditable element, and role=textbox on the ChatGPT page. That could
mistake a WritingBlock editor, code editor, or another page textbox for the
actual ChatGPT prompt composer.

W-PPR 1.6.1 now:
- Selects only fields with positive ChatGPT-specific identity cues:
  #prompt-textarea, ChatGPT-labelled textboxes, or the explicit
  prompt-textarea data-testid/name.
- Never treats generic textarea/contenteditable/role=textbox elements as
  GPT send candidates.
- Fails closed when no positively identified ChatGPT composer is found.
- Logs a diagnostic-only inventory of visible editable elements when the
  strict composer cannot be found. The inventory records DOM attributes and
  ancestor metadata only; it does not record textbox contents or values.
- Uses the strict GPT selector during page discovery as well as send/rebind.
- Updates version parsing so 1.6.1 is correctly recognized as newer than 1.6.

The relay, FIFO, targeting, guest-node, voice, and Cloudflare bridge behavior
is otherwise carried forward unchanged.

CLOUDFLARE BACKEND
------------------
The existing deployed Worker "w-ppr-bridge" and its SQLite Durable Object
remain compatible. NO Worker redeployment is required for 1.6.1.
Do not rerun DEPLOY_WORKER.bat just to install this Python composer fix.

The existing private host secret and local Worker settings remain at:
%LOCALAPPDATA%\QuackSink\W-PPR\cloudflare_worker_bridge.json

The existing guest page remains:
https://lingering-lab-0fba.mcozmo.workers.dev

INSTALL / RUN
-------------
1. Pull the new W-PPR_1.6.1 directory from QuackSink.
2. Leave W-PPR 1.6 untouched; use the new 1.6.1 directory.
3. Activate the usual qs_talk_venv31210 Python environment.
4. Run START_W_PPR_1.6.1.bat from this directory.
5. If the new directory still has its untouched default config, the program
   automatically imports customized handles, send order, and voice settings
   from the sibling W-PPR_1.6\w_ppr_config.json. It then saves them locally
   in W-PPR_1.6.1. Your W-PPR 1.6 config is not modified.
6. Worker URL and HOST_SECRET are reused automatically from:
   %LOCALAPPDATA%\QuackSink\W-PPR\cloudflare_worker_bridge.json
7. OPEN COMMS when ready. The existing Worker endpoint remains:
   https://w-ppr-bridge.mcozmo.workers.dev

FIRST GPT COMPOSER CHECK
------------------------
On startup, let PPR scan the already-open ChatGPT tab. Its GPT send path must
bind a positively identified ChatGPT composer. It must never bind a generic
WritingBlock field, code editor, or unrelated textbox.

If a supported ChatGPT composer cue is not present, PPR now refuses to send
and writes a [GPT-COMPOSER-DIAG] inventory to the PPR log. That diagnostic
contains element attributes and parent metadata only, not typed text.

The intended safe behavior is: NO positively identified ChatGPT composer
means NO send attempt. This is preferable to typing into the wrong field.

FILES
-----
w_ppr1.6.1.py
web_ppr_bridge.py
src/worker.js
wrangler.jsonc
package.json / package-lock.json
requirements.txt
START_W_PPR_1.6.1.bat
DEPLOY_WORKER.bat
w_ppr_config.json
W-PPR_1.6.1.CARD
W-PPR_1.6.1_ROUTING_PROTOCOL.md
GPT_COMPOSER_SAFETY_NOTES.md
