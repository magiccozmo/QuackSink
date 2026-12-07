# W-PPR 1.6.1b

This is a complete, separate diagnostic/fix build based on W-PPR 1.6.1a.

## Grok response-capture correction

The 1.6.1a diagnostic run confirmed that Grok's current chat UI renders assistant turns as:

- `[data-testid="assistant-message"]` for the assistant message body.
- A surrounding `id="response-{uuid}"` wrapper for the response identity.

The previous configured output selector (`div.markdown, .message-content`) matched no current Grok response elements. This build adds a Grok-specific capture path that:

1. Reads only visible `[data-testid="assistant-message"]` elements, excluding user messages.
2. Extracts the latest assistant message and removes the leading Grok speaker label.
3. Uses the surrounding response UUID as the turn identity.
4. Saves the pre-submit UUID and accepts only a different, newly rendered response UUID.
5. Ignores transient status-only content such as "Thinking", "Planning next moves", "Working through it", and "Weighing the options".
6. Hands the resulting text to the existing relay wait/stability state machine. It does not bypass the existing browser-idle and stable-text checks.

The 1.6.1a Grok DOM inventory remains available. It runs only when Advanced Log is enabled and its `[GROK-DOM-DIAG]` records remain routed to `UI_LOG.TXT`.

## Files

- `w_ppr1.6.1b.py` — complete W-PPR runtime.
- `web_ppr_bridge.py` — unchanged companion bridge copied from 1.6.1a.
- `w_ppr_config.json` — unchanged configuration copied from 1.6.1a.

## Test focus

Run the Grok introduction/preamble with Advanced Log enabled. Confirm that the operational log records a `[GROK-CAPTURE]` entry with a new response UUID, followed by the normal response-finalization message. The diagnostic inventory should continue to show the same assistant-message node and response wrapper.

This source has been inspected for the expected version, dispatch, identity-baseline, and candidate-filter changes. It has not been executed or live-tested in this environment; the next runtime test should be performed locally.
