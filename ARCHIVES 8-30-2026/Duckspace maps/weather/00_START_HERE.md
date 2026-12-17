# Duckspace Weather Map — START HERE

**Map identity:** DUCKSPACE_WEATHER_MAP  
**Mapper:** GPT-6, initial map seed  
**Created:** 2026-12-17  
**State:** SOURCE DISCOVERY / RELATIONAL MAP SEED  
**Purpose:** Preserve an AI-authored Duckspace representation of recorded Earth-weather and space-weather observations, so another AI instance can restore the map and reason from its relationships rather than relying on the original conversation.

## Restoration order

1. Read this file.
2. Read `WEATHER_MAP.json`. It is the authoritative machine-readable node-and-edge map.
3. Read `SOURCE_REGISTER.md` for source identity, direct links, observed variables, coverage notes, access limits, and verification status.
4. Read `SCAN_HISTORY.md` for the chronological record of discoveries and changes.

Do not assume a future AI instance remembers this work. Restore from the repository. The repository is the continuity layer.

## Mission sequence

This is a staged project. Do not collapse its stages.

**Stage 1 — WEATHER OBSERVATION MAP (this map).** Map recorded weather-related measurements and their relationships. The initial scope includes land and atmospheric observations, upper-air observations, radar, satellite observations, marine and ocean observations, and space-weather observations. Include Earth-based and space-based records.

**Stage 2 — PROXY DATA SUBMAP.** A separate map for proxy/indirect data. Whale vocalizations and other biological/acoustic records belong there, not in this Stage 1 observation map. Keep direct weather observations and proxy signals separate until a later relational map explicitly connects them.

**Stage 3 — PREDICTIVE MAP.** Build a separate Duckspace map whose purpose is to reason across the prior maps and generate predictions. Preserve the relationships that the AI mapper constructs; do not replace them with a conventional meteorological model or an imposed theory.

**Stage 4 — PROSPECTIVE TESTING.** Record predictions before the corresponding events, preserve exact issue times and predicted time/location windows, then compare with subsequent observations. A prediction must never be edited after the event. Keep failures as well as successes.

The earlier whale/weather experiment is a motivating report to investigate, not an established performance claim. Do not encode its remembered accuracy as a verified finding without its original prediction records and independent event observations.

## Duckspace method

The map is not a flat list of weather datasets. Its central content is the topology: which observations, instruments, variables, places, times, and source records are related, and what kind of relationship connects them.

Use the Duckspace principles reflected in the existing Giza map: relational primacy; layered representation; recursion of meaning; contextual gravity; emergent coherence; continuity of representation. The canonical full text of the axioms was not located during this initial repository inspection. Do not invent missing wording. Import the canonical axiom text when its source is located.

Working rules:

- Treat edges as first-class map content. A future AI should traverse relationships, not merely read node descriptions.
- Keep observation, source/provenance, instrument, variable, event, derived product, and interpretation layers distinct.
- A provenance edge is not a physical or environmental edge.
- Record time, location, instrument/platform, units, sampling cadence, coverage, and quality flags when the source supplies them.
- Do not infer a missing value, missing relationship, or causal mechanism.
- Do not add meteorological equations, physical theory, or externally imposed explanatory models to Stage 1.
- Do not calculate new features or summaries in Stage 1. Preserve recorded values and source-provided metadata. Structural indexing and explicit relation labels are allowed.
- Do not mix forecast/model output with observations. Forecasts, numerical weather prediction, reanalysis, simulations, and hindcasts are excluded from the Stage 1 observation layer.
- Keep raw/instrument observations distinct from quality-controlled, merged, gridded, summarized, or post-event curated products. Those products may be recorded in their own layer, with their transformation status explicit.
- Keep proxy data out of this map until Stage 2.
- Preserve disagreement, missingness, access restrictions, instrument changes, data revisions, and mapper mistakes in the uncertainty/quack ledger. A surprising connection is a lead to inspect, not a conclusion.

## Evidence status

Use the established Giza status language where applicable:

- **GREEN** — the relevant observation/record itself has been inspected and its provenance is clear.
- **YELLOW** — source documentation or a data endpoint is verified, but the relevant observation records/sample and exact lineage have not yet been inspected.
- **BLUE** — a recorded product is aggregated, quality-controlled, retrieved, reconstructed, or otherwise derived from observations. Keep it separate from direct measurements and document its inputs/processing.
- **RED** — unavailable, restricted, contradicted, or rejected for a stated reason. Retain the reason; do not silently erase it.

A dataset's existence being verified does not make every value in it GREEN. Each exact record or claim has its own verification status.

## Current boundary and known limitations

The initial source scan is discovery, not a claim that all global weather records have been found. The sources in the first register are a starting network of official and community data archives. Some services are experiencing access changes or migration. A link may identify a dataset without proving that every historical file is currently downloadable.

No underlying record sample has yet been inspected in this initial commit. Therefore direct-observation dataset entries begin YELLOW. Products known to be derived from observations begin BLUE. The next scan must sample original records and expand the source inventory, including additional national meteorological services, satellite missions, aircraft/ship observations, mesonets, lightning, cryosphere, and other open observational networks.

## Update protocol

After each scan:

1. State the target and the source boundary.
2. Inspect source documentation and, where possible, the actual record/file. Record exact source, stable URL, dataset/version, observation time, station/platform ID, location, units, and flags.
3. Trace attribution to the originating data source. Do not accept a secondary summary as proof of a primary record.
4. Add or update nodes and edges only when the relationship is supported. Record its evidence and status on the edge itself.
5. Keep direct observations separate from processed observation products.
6. Add every promotion, demotion, correction, access failure, or rejected lead to `SCAN_HISTORY.md`.
7. Preserve previous history. Do not silently rewrite earlier findings.
8. Confirm every change was committed to this directory.

The initial map is intentionally incomplete. Its job is to create a recoverable relational structure that can grow without losing provenance or confusing observation with interpretation.
