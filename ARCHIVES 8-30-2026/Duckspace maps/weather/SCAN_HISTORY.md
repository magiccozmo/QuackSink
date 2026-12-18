# Weather Map — Scan History

## Scan 001 — 2026-12-17 — Source discovery and relational seed

**Scope:** Find and register documented recorded weather/space-weather observation collections for Stage 1. Inspect the existing Duckspace map conventions. Do not use forecasts, numerical weather models, reanalysis, simulations, or physics as inputs. Do not introduce whale-song or other proxy data; those belong in Stage 2.

### Existing Duckspace conventions inspected

- Existing map: `Duckspace maps/giza`.
- Giza's restoration guide requires the map itself to be durable and self-describing, preserves the mapper's own relational representation, distinguishes source/provenance edges from physical relationships, preserves uncertainty/quacks, and uses GREEN/YELLOW/BLUE/RED verification states.
- Giza's map JSON names the Duckspace Axioms 1–8 and identifies relational primacy, layered representation, recursion of meaning, contextual gravity, emergent coherence, and continuity of representation. The canonical full axiom text was not located during this scan; no missing wording was invented.
- The existing `Cozmo's Mad Test Lab` map also uses a read-order/start-here guide and machine-readable world topology.

### Source discovery

Registered initial source nodes for:
- NOAA/NCEI ISD / Global Hourly surface observations.
- NOAA/NCEI GHCNd daily station observations.
- NOAA/NCEI GSOD daily summaries (derived from ISH/ISD).
- NOAA/NCEI IGRA upper-air radiosonde/pilot-balloon observations.
- NOAA/NCEI NEXRAD Level II and Level III radar records/products.
- NOAA NDBC historical buoy/ship/C-MAN/USV observations.
- NOAA/NOS CO-OPS observation families and station inventory.
- NOAA GOES-R satellite data.
- NOAA SWPC / NCEI Space Weather archive.
- Argo GDAC float profiles, trajectories, metadata, and technical records.
- NASA GPM IMERG multisatellite precipitation retrieval product.
- NOAA NHC HURDAT2 retrospective best-track databases.
- WMO WIS/WIS2 global observation exchange infrastructure.

### Verification and uncertainty

- Documentation pages were inspected for ISD, GHCNd, IGRA, NEXRAD, NOAA NODD, SWPC, Argo, IMERG, CO-OPS, WMO WIS, and official NHC/NDBC archive listings.
- No underlying sample observation file was inspected in this scan. Direct/compiled observation collections remain YELLOW.
- GSOD, IMERG, NEXRAD Level III, and HURDAT2 are identified as processed/derived/curated products and kept separate from direct measurement streams.
- The CO-OPS station-map service explicitly warns that its raw map layers are preliminary and not NOS quality-controlled. A later scan must inspect the relevant official time-series product endpoint instead of treating that map layer as certified data.
- NDBC's historical archive was discovered, but the page did not open in the web inspection; its source entry remains YELLOW.
- NCEI reports an ongoing cloud migration that may cause access delays and slower archive updates.
- The source list is a starting inventory, not an exhaustive census of global weather observations.

### Map changes

Created this new, additive directory:
`ARCHIVES 8-30-2026/Duckspace maps/weather/`

Created:
- `00_START_HERE.md`
- `WEATHER_MAP.json`
- `SOURCE_REGISTER.md`
- `SCAN_HISTORY.md`

No existing map, archive, source file, or QuackSink application file was changed.

### Next scan

Sample original records from core observation collections. Extend the map by adding record/platform/time/location/variable nodes and evidence-backed edges. Continue expanding global sources before constructing the predictive map.
