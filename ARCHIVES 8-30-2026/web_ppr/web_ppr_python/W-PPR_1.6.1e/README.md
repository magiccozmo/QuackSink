# W-PPR 1.6.1e — GPT Voice Discovery

A separate, diagnostic-only build based on W-PPR 1.6.1d.

## Purpose

Determine what the current ChatGPT page exposes around a completed, exact GPT response that could represent a native Read Aloud route. The diagnostic records the response match, its local action controls, surrounding containers, page-wide voice/action-labelled controls, currently rendered menu structures, and any elements referenced by aria-controls/aria-owns.

This build observes the page as it exists. It does not assume that Read Aloud still exists or that a control has merely moved.

## Strict diagnostic contract

- **No voice playback.** All per-node and global voice toggles are forced off/ignored. Existing voice backends are not called.
- **No clicking.** No Read Aloud, More Actions, menu, or other control is clicked.
- **No menu opening.** Only menu structures already present in the DOM are inspected.
- **No page manipulation.** The diagnostic does not focus, scroll, mutate, or navigate the ChatGPT page.
- **Read-only browser inspection.** The GPT response is matched by its captured text; visible and hidden control metadata is inspected without changing the DOM.
- **Unconditional log writes.** Every `[GPT-VOICE-RECON]` record is written directly to the active operational file handler, bypassing the UI display and Advanced Log filters. These records go to the current archive's `LOG.txt`, irrespective of UI logging toggles. They are not routed to `UI_LOG.TXT`.
- **No automatic repository push.** This build does not upload logs or modify remote files. Any later remote log push must preserve every existing line and must refuse when append-only safety cannot be verified.

## When discovery runs

After PPR captures a completed GPT response and passes it to the normal response-display path, the diagnostic inspects the current GPT page against that exact response. It runs regardless of the GPT voice toggle. The usual relay submission/capture flow remains; the speech phase is replaced by observation only.

## Log records

The active `LOG.txt` receives records such as:

- `BEGIN`, `SUMMARY`, and `RESPONSE_MATCH`
- selector counts and response parent/scope descriptions
- local controls, including otherwise unlabeled buttons
- page-wide controls with voice, audio, playback, More, menu, and related labels
- existing menu/menuitem DOM structures, including hidden nodes
- targets referenced by `aria-controls` or `aria-owns`
- `COMPLETE` or a diagnostic failure record

Response text itself is not copied into the diagnostic payload; the log records response length and DOM identity/metadata.

## Files

- `w_ppr1.6.1e.py` — complete runtime source.
- `web_ppr_bridge.py` — unchanged companion bridge copied from 1.6.1d.
- `w_ppr_config.json` — unchanged starting configuration copied from 1.6.1d.

## Scope

This version adds a new directory and new files only. It does not edit 1.6.1d or any other existing repository file. The discovery build is intended to gather evidence for a later, separately reviewed activation change; no activation behavior is included here.
