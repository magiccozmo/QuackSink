# W-PPR 1.6.1a

Diagnostic development build based on the tracked W-PPR 1.6.1 source.

## Files

- `w_ppr1.6.1a.py` — complete 1.6.1a runtime.
- `web_ppr_bridge.py` — unchanged bridge dependency copied from 1.6.1.
- `w_ppr_config.json` — tracked default configuration copied from 1.6.1.

## Grok diagnostics

This build adds a read-only Grok DOM inventory. It does not change Grok's
input selector, submission logic, response extraction, relay routing, or
state transitions.

Turn **ADVANCED LOG** ON before enabling Grok. When enabled, the new
`[GROK-DOM-DIAG]` records are written to `UI_LOG.TXT` only. They are
filtered out of the normal `LOG.txt`.

Snapshots are taken before submission and at selected response-wait polls
(approximately 0.5, 2, 5, 10, 20, 40, 60, and 80 seconds), plus at timeout
if the wait reaches its timeout. Each snapshot is bounded to the newest 24
visible candidate elements and includes selector match counts, relevant
attributes, ancestor context, text previews, and a short tail of visible
page text.

The Grok response-capture behavior remains unchanged in this diagnostic
build. The purpose of 1.6.1a is to collect evidence for the next targeted fix.

Use the same Python environment/dependencies as W-PPR 1.6.1. Keep this folder
self-contained when running it so the bridge and configuration are found
beside the runtime. Replace the copied default config with your current local
config only if you need to carry over local settings.
