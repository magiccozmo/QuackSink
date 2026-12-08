# W-PPR 1.6.1c

This is a complete, separate desktop build based on W-PPR 1.6.1b. The 1.6.1b source and archive remain unchanged.

## Grok completion-state correction

The 1.6.1b archive captured a reproducible premature-completion event:

- At 05:23:57–05:23:58, the shared browser-state probe reported Grok idle.
- At 05:24:07, the fresh assistant response contained only 62 characters.
- At 05:24:19, the same response had grown to 966 characters and still ended mid-thought.
- At 05:24:24, PPR finalized and relayed the partial text ending at "Floor is"; Grok's UI later showed "Floor is open."

This build gives Grok a dedicated Stop-first completion state machine:

1. Probe the visible Grok composer and its nearby controls for Stop/Cancel signals, including accessible labels, titles, test IDs, classes, and nested icon attributes.
2. Require positive observation of a Stop control for the current submission.
3. Wait for that Stop control to disappear and remain absent for a stabilization interval.
4. Only then capture the fresh UUID-bound assistant response and require four consecutive identical reads (or four stable handshake-frame reads).
5. If Stop cannot be positively identified, fail closed and do not relay a possibly partial response. Detailed per-poll control inventories are written to UI_LOG.TXT when Advanced Log is enabled.

The Grok wait diagnostics use the `[GROK-WAIT-DIAG]` marker. They are filtered out of the compact operational LOG.txt and routed to UI_LOG.TXT when Advanced Log is enabled.

## Independent diagnostic display control

The desktop UI now has a separate **ADV DIAG DISPLAY** toggle. It hides or shows verbose diagnostic records in the PPR conversation display without enabling or disabling diagnostic collection. Advanced Log still controls whether diagnostics are written to UI_LOG.TXT.

The diagnostic display defaults to OFF to keep the conversation view readable.

## Comms-pane quick controls

The screenshot in the 1.6.1b archive shows the Control pane's lower Archive row below the visible PanedWindow divider. The New Session control was therefore unavailable in the visible area, even though the Control pane itself was present.

This build adds quick controls to the COMMS pane for:

- NEW SESSION
- REFRESH ARCHIVES
- ADVANCED LOG on/off
- ADV DIAG DISPLAY on/off

They remain accessible even when the lower Control-pane content is outside the visible area.

## Files

- `w_ppr1.6.1c.py` — complete W-PPR runtime.
- `web_ppr_bridge.py` — unchanged companion bridge copied from 1.6.1b.
- `w_ppr_config.json` — unchanged configuration copied from 1.6.1b.

## Test focus

Enable Advanced Log, connect Grok, and send a message that produces a substantive response. Inspect UI_LOG.TXT for `[GROK-WAIT-DIAG]` records. Confirm that Stop is observed, then disappears, and that response extraction begins only after the Stop-absence gate. If the UI exposes Stop using an unrecognized control signature, this version should time out without relaying partial text; the control inventory will provide the evidence needed to refine detection.

This source has been inspected for its version, dispatch, diagnostic filtering, Stop-first wait, UI toggle, and Comms quick-control changes. It has not been executed or live-tested in this environment.
