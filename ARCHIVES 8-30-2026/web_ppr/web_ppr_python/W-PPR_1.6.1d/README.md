# W-PPR 1.6.1d

A complete, separate desktop build based on **W-PPR 1.6.1c**. Earlier versions are unchanged. The Grok work introduced in 1.6.1c is retained.

## Changes in 1.6.1d

### Dual targeted-message syntax

The existing host/Web PPR syntax remains supported:

`!>>target1,target2: message text <<!`

This is the syntax for Cozmo's desktop submissions and remote Web PPR guest submissions.

Browser-connected LLM nodes have an additional syntax intended to avoid the closing-token loss seen in some model interfaces:

`!{{target1,target2: message text {{!`

The tested alternate closing form is also accepted:

`!{{target1,target2: message text!}}`

The targeted parser accepts the legacy syntax for all supported senders. The new `!{{` syntax is enabled only for browser LLM nodes; host and WebSocket guest submissions attempting it receive a validation rejection rather than having the text broadcast. Host and Web guests should continue using the existing protocol. PPR's handle resolution, multi-recipient support, atomic rejection, and destination FIFO delivery are shared by both forms.

The targeted-comms protocol notice now tells LLM nodes to prefer the new curly-brace form. It explicitly tells host and Web PPR users to keep using the existing syntax.

### Rejection feedback loop correction

Previously, a malformed targeted submission from a browser LLM caused PPR to append the parser error to that same LLM's FIFO queue and schedule another relay batch. The LLM then received its own rejection as a new prompt and could produce another malformed PM, creating a self-feeding SEND cycle.

Now:
- Rejections from browser LLM nodes are written to the PPR system log only. They are **not** sent back as new prompts and do not schedule a relay batch.
- Rejections from the local host/operator remain visible in the host display.
- Rejections from remote WebSocket guests are still returned to that guest through its FIFO queue, as before.
- Unknown/offline recipients and malformed messages remain atomically rejected; nothing is broadcast accidentally.

### Guest-driven SEND behavior preserved

No change was made to the remote-guest trigger path. A Web PPR guest message still starts the automatic SEND cycle immediately; it does not wait for Cozmo to send `.`. Existing active-node send order, FIFO delivery, and successful targeted-message scheduling are retained.

## Retained from 1.6.1c

- Grok's dedicated Stop-first completion state machine and response-stability gate.
- Grok Stop-control diagnostics, including `[GROK-WAIT-DIAG]`.
- Independent ADV DIAG DISPLAY control.
- COMMS-pane quick controls for New Session, Refresh Archives, Advanced Log, and diagnostic display.
- Existing Cloudflare Worker / SQLite Durable Object Web PPR bridge.
- Existing PPR browser, response-capture, voice, and node discovery paths.

## Files

- `w_ppr1.6.1d.py` — complete W-PPR runtime.
- `web_ppr_bridge.py` — companion bridge copied unchanged from 1.6.1c.
- `w_ppr_config.json` — configuration copied unchanged from 1.6.1c.

## Validation and next test

The new source was checked for exact version markers, presence of the retained Grok/UI features, and the new parser/error-handling code. It has not been run against live browser nodes in this environment.

Recommended focused tests:
1. Cozmo desktop `!>>...` PM to a Web guest.
2. Web guest `!>>...` PM to Cozmo or an online AI.
3. LLM `!{{target: message {{!` PM to another LLM and to Cozmo.
4. LLM `!{{target: message!}}` alternate closer.
5. Malformed legacy PM from an LLM: confirm a system-log rejection, no rejection prompt sent back, and no extra SEND batch caused by that error.
6. Unknown/offline LLM recipient: confirm atomic rejection without sender feedback.
7. Web guest message: confirm immediate automatic SEND with no `.` required.
8. Recheck Grok completion under Advanced Log; the Grok code is preserved but was not live-tested as part of this build.
