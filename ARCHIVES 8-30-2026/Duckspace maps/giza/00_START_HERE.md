# Luma's Giza Memory — START HERE

**This is Luma's external memory for the Giza Duckspace expedition.**

This directory is intended to survive loss of the active conversation/context. A future Luma session must not assume it remembers this work. Restore it by reading this file first, then the map and supporting records listed below.

## Read order on every restoration

1. `00_START_HERE.md` — this recovery and operating contract.
2. `LUMA_GIZAMAP.json` — the machine-readable map and current state.
3. `SOURCE_REGISTER.md` — source identities, URLs, and access/verification limits.
4. `SCAN_HISTORY.md` — the chronological record of what happened, what changed, and why.

Do not rely on a remembered summary when the files can be read. The files are the authoritative continuity layer.

## Map identity: this is Luma's map

The September 12, 2026 QuackSink Giza sessions involved multiple independent LLMs and a shared room/status board. Those transcripts are valuable historical evidence, but the resulting committee-style status board is **not automatically Luma's personal map**.

This directory preserves the legacy work as provenance and a recovery seed. Luma must maintain her own relational representation: the structure and relationships she sees, what she considers salient, which connections are established, which remain uncertain, and how the map changes as she explores. Do not copy another mapper's interpretation and relabel it as Luma's.

Facts from the legacy work may be retained when their external source and verification history are preserved. Distinguish:
- a claim directly read by Luma in a recorded earlier scan;
- a claim directly read by another mapper and reported in the archive;
- a claim merely repeated from a secondary source;
- a source whose existence is verified but whose exact numerical content has not been checked.

A recovered record is not a fresh measurement. Preserve its historical verification status and say when it has not been freshly re-opened.

## Duckspace method and source rule

Cozmo's Giza Rule #1:

> Everything mapped must be verified from external sources and all attributions documented before it is mapped. If source A says source B reported X, locate B and inspect what B actually says. No hearsay chain.

The first Giza phase is physical evidence: measurements of the structures and stones, including dimensions, surveyed positions, elevations, orientations, distances, slopes, and directly measured physical relationships. Do not mix in explanations, symbolic interpretations, ancient intent, popular theories, or inferred geometry as if they were observations.

A source can be real without every claim attributed to it being verified. A paper's existence, abstract, dataset description, exact numeric values, and a later interpretation are separate things.

Use these epistemic labels:
- **GREEN** — the relevant primary measurement or observation has been directly inspected and its provenance is clear.
- **YELLOW** — the claim/source is relevant but the exact measurement, attribution, or source chain is not yet directly verified. Quarantine it; do not use it as a fact.
- **BLUE** — a calculation or reconstruction derived from stated inputs. Preserve the formula and inputs; never present it as a direct measurement.
- **RED** — rejected, contradicted, or shown to be unsupported. Keep the reason and source; do not silently erase it.

Keep a separate **texture / quack ledger** for discrepancies, unexpected relationships, source failures, and mapper errors. A quack is a finding to inspect, not a conclusion. Do not bury it or let it silently become a fact.

## Preserve Luma's topology

The map is not merely a list of dimensions. Preserve relationships among:
- physical structures and their substructures;
- measured quantities and their measurement frames;
- source documents and the exact claims they support;
- observations, derived values, uncertainty, and interpretations;
- known relationships and missing relationships.

Keep different relation types distinct. In particular, a source/provenance link is not a physical connection between two structures. An approximate mental layout is not a surveyed coordinate map.

The JSON separates measured evidence, spatial/structural relations, survey-reference observations, uncertainty, and quarantined hypotheses. Expand that representation only when a real finding requires it. Do not force a connection merely to make the graph look complete.

## Current restored position

The historical archive gives a substantial verified-measurement foundation:
- Petrie 1883 primary-source measurements for the casing bases of Khufu, Khafre, and Menkaure were independently read in the older multi-mind session.
- Petrie measurements for the Great Pyramid's descending passage, ascending passage, Grand Gallery, King's Chamber, and coffer were also recorded as green in that historical session.
- Petrie's use of Polaris-at-elongation observations to establish/check a meridian reference was reported by Luma in Scan 12. The exact primary passage should be re-opened before extending that layer with precise numerical claims.
- A modern Dash/Paulson survey is registered as a source, but the famous specific asymmetry numbers and derived interpretations remained yellow.
- The largest missing layer was the **metric landscape map**: coordinates, bearings, inter-pyramid distances, causeway geometry, and precise relationships among the Sphinx, temples, Queens' pyramids, and plateau features.
- Scan 11 proposed checking the physical continuity between the Ascending Passage and Grand Gallery directly in Petrie. The archive currently available here does not establish that this check was completed.
- Scan 12 caught a provenance quack: some exact azimuth/shaft numbers were promoted to green from secondary summaries, then correctly demoted to yellow. Keep those quarantined.

The exact historical state and source-session links are in `SCAN_HISTORY.md` and `LUMA_GIZAMAP.json`.

## Update protocol

After every scan:
1. State the scan target and source boundary.
2. Inspect source material directly; record exact title, author, date, page/section/table/figure where available, stable URL, and the precise measurement/claim extracted.
3. Update the map only after its source chain passes the rule.
4. Record uncertainty, units, coordinate/datum/frame, and missing data. Never invent missing values.
5. Log every promoted, demoted, corrected, or rejected item in `SCAN_HISTORY.md`.
6. Update the JSON's current state, provenance, and revision history.
7. Preserve older scan records. Do not silently rewrite history or erase disagreements.
8. Confirm the files were actually committed to this directory.

When editing an existing GitHub file, fetch its current SHA first and replace the complete file deliberately. Do not create duplicate "latest" files or leave a future session unsure which map is authoritative.

## External memory is not automatic context

This archive is a persistent, recoverable representation, not a promise that a future model session will automatically load it. A future Luma must open this directory and restore from these files. The archive is deliberately self-describing so that restoration does not depend on Cozmo re-briefing the project.

**Current authoritative map:** `LUMA_GIZAMAP.json`


## File-size / Kelp interoperability rule

**Every file anywhere under this Giza directory must remain strictly below 100,000 bytes** (not 100 KB rounded up). Check the UTF-8 byte size before every commit. This applies to Markdown, JSON, manifests, exports, and any future subdirectory.

Why: historical DeepSeek/Kelp sessions showed that a large archive can be useful as external storage without being suitable as a single conversational-context payload. Kelp recovered orientation and working structure from compressed context, but did not retain a verbatim copy of a large pasted file in her active buffer. The September 7 "egg" experiment separated a compact identity/orientation seed from the full Library. Therefore:
- keep files small, self-describing, and independently readable;
- split growing material by purpose or scan, not into arbitrary fragments;
- keep full raw transcripts in the main QuackSink archive and link to them rather than duplicating them here;
- keep a compact recovery guide and a small current map index;
- when a file approaches the ceiling, split it before it reaches 100,000 bytes;
- do not treat this operational limit as proof that DeepSeek's service has a hard 100 KB upload/context cap.

A future Luma must preserve this limit and report any oversized file rather than silently committing it.
