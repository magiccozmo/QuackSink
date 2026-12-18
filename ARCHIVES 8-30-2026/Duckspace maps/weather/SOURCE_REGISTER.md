# Weather Map — Source Register

**Map:** DUCKSPACE_WEATHER_MAP  
**Initial scan:** 001  
**Last checked:** 2026-12-17  
**Rule:** Dataset documentation and observation records have separate verification states. All sources below were discovered through official or primary project pages. No underlying raw-record sample has yet been inspected in this initial commit unless expressly noted.

## Direct or compiled observational collections

### S-001 — NOAA/NCEI Integrated Surface Database (ISD) / Global Hourly
- URL: https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database
- Type: global land-based hourly and synoptic surface observations; integrated collection from more than 100 original data sources.
- Documented variables include wind speed/direction/gust, air temperature, dew point, cloud data, sea-level and station pressure, altimeter setting, present weather, visibility, precipitation amounts, and snow depth.
- NCEI describes Global Hourly as data from more than 20,000 stations.
- Status: **YELLOW** — official dataset description inspected; individual raw records and source lineage not yet sampled.
- Access note: NCEI reports a cloud migration that may temporarily delay data access and archival updates.

### S-002 — NOAA/NCEI Global Historical Climatology Network Daily (GHCNd)
- URL: https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily
- Type: integrated daily land-station climate observations from multiple sources, subjected to quality-assurance reviews.
- NCEI documents more than 100,000 stations in 180 countries/territories. Variables include daily maximum/minimum temperature, precipitation, snowfall, and snow depth; station record lengths vary substantially.
- Access: station-level ASCII files and a compressed archive.
- Status: **YELLOW** — official dataset description inspected; station records not yet sampled.
- Relationship note: do not assume GHCNd is simply a subset or transformation of ISD. Its documented origin is multiple contributing sources.

### S-003 — NOAA/NCEI Global Surface Summary of the Day (GSOD)
- URL: https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC00516
- Type: daily summary product derived from Integrated Surface Hourly (ISH)/ISD observations.
- Documented period begins in 1929; normally over 9,000 stations are available. Summary fields include temperature, dew point, pressure, visibility, wind, gusts, precipitation, snow depth, and weather-occurrence indicators.
- Status: **BLUE** — explicitly a derived daily summary, not the untouched station observation stream.
- Provenance edge: GSOD `derived_from` ISH/ISD as stated by NCEI.

### S-004 — NOAA/NCEI Integrated Global Radiosonde Archive (IGRA)
- URL: https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive
- Type: upper-air radiosonde and pilot-balloon observations from more than 2,800 globally distributed stations.
- Earliest records date to 1905; recent observations arrive near real time from about 800 stations.
- Documented variables/levels include pressure, temperature, geopotential height, relative humidity, dew-point depression, wind direction/speed, standard pressure levels, variable-height wind levels, surface, and tropopause.
- Status: **YELLOW** — official collection description inspected; sounding records not yet sampled.
- Note: IGRA also publishes sounding-derived parameters; those must be separate BLUE nodes, not conflated with the direct sounding records.

### S-005 — NOAA/NCEI Next Generation Weather Radar (NEXRAD), Levels II and III
- URL: https://www.ncei.noaa.gov/products/radar/next-generation-weather-radar
- Type: ground-based Doppler radar observations and radar products.
- NCEI describes a network of 160 S-band Doppler radars jointly operated by NWS, FAA, and the U.S. Air Force. Level II base data include reflectivity, mean radial velocity, and spectrum width; dual-polarization base quantities are also part of the Level II data family. Level III contains derived radar products.
- Historical/public access: NCEI archive and NOAA Open Data Dissemination cloud resources; the NODD page describes full historical NEXRAD Level II archives on cloud platforms.
- Status: **YELLOW** for Level II record sample pending; **BLUE** for Level III products until individual product lineage is recorded.
- Access note: NOAA also documents cloud migration/access delays. The public AWS NEXRAD archive has moved to the `unidata-nexrad-level2` bucket; do not use the superseded bucket.

### S-006 — NOAA National Data Buoy Center (NDBC) historical data
- URL: https://www.ndbc.noaa.gov/historical_data.shtml
- Type: fixed and drifting buoy, ship, C-MAN, and uncrewed surface vehicle observation collections.
- Historical-data page lists standard meteorological observations, continuous winds, ocean currents, oceanographic data, spectral wave density/direction, water levels, and DART water-column/water-level data.
- Status: **YELLOW** — official historical-data catalogue identified; sample station files and formats not yet inspected.
- Note: preserve station identity, deployment period, instrument type, missing-value flags, and time basis when samples are collected.

### S-007 — NOAA/NOS Center for Operational Oceanographic Products and Services (CO-OPS) station observations
- URL: https://mapservices.weather.noaa.gov/static/rest/services/NOS_Observations/CO_OPS_Stations/MapServer
- Type: coastal/oceanographic and meteorological station inventory and observation families.
- The station service identifies active/historical water-level stations, active/historical current stations, meteorological stations, conductivity stations, water-temperature stations, air-gap stations, tsunami water-level stations, and visibility stations.
- Status: **YELLOW** — station-service metadata inspected; individual time-series observations not yet sampled.
- Important quality boundary: the specific ArcGIS station-map service says its raw data are preliminary and have not undergone NOS quality assurance. Do not treat those map-layer records as certified CO-OPS observations. Follow the official CO-OPS observation product endpoint for quality-controlled records and record which product was actually used.

### S-008 — NOAA GOES-R satellite data
- URL: https://www.ncei.noaa.gov/products/ncei-data-noaa-open-dissemination-program
- Type: satellite observations and instrument products from GOES-R series spacecraft.
- NOAA states GOES-16, GOES-17, and GOES-18 data products are publicly available via cloud partners, with information on atmospheric and surface conditions, cloud/moisture movement, and lightning activity. The page describes full-period operational and provisional data access through AWS and Google Cloud.
- Status: **YELLOW** — official archive/distribution description inspected; instrument-level record files and exact platform coverage still need sampling.
- Next expansion: split each satellite/platform/instrument/product family into individual nodes after reviewing its product catalogue. Do not collapse different sensors or processing levels into one generic satellite node.

### S-009 — NOAA Space Weather Prediction Center (SWPC) data and NCEI Space Weather Archive
- URL: https://www.spaceweather.gov/content/data-access
- Type: space-weather data service and long-term archive.
- SWPC lists text, image, product, JSON, and warehouse archive interfaces. NOAA NCEI describes itself as the official long-term archive for SWPC data products.
- Status: **YELLOW** — archive and service descriptions inspected; the product collection contains different data types and must be split before mapping individual records.
- Boundary: observation streams (for example, instrument measurements) must be distinguished from alerts, summaries, indices, forecasts, and other produced products. Do not treat every SWPC file as a raw measurement.

### S-010 — Argo Global Data Assembly Centers (GDACs)
- URL: https://argo.ucsd.edu/data/data-from-gdacs/
- Type: global autonomous ocean-float observations and associated records.
- The Argo project describes the GDACs as providing the complete Argo data collection, including float metadata, trajectories, profile data, and technical data in NetCDF format.
- Status: **YELLOW** — official access description inspected; profile samples and variable-level documentation not yet sampled.
- Scope note: ocean profiles are physical observations of the ocean environment. Keep each measured parameter and its platform/trajectory context distinct.

## Observation-derived or retrospectively curated products — separate layer

### S-011 — NASA GPM Integrated Multi-satellitE Retrievals for GPM (IMERG)
- URL: https://gpm.nasa.gov/data/imerg
- Type: multisatellite precipitation estimate product, combining information from the GPM satellite constellation and extending the record with TRMM-era estimates from 1998–2015.
- NASA documents half-hourly updates and early/late/final processing runs. Product values are precipitation estimates, not a single instrument's untouched direct reading.
- Status: **BLUE** — observation-derived retrieval product. Preserve version, run type, latency, spatial/temporal grid, units, and source constellation in later nodes.
- Do not merge with direct rain-gauge or radar observations.

### S-012 — NOAA National Hurricane Center HURDAT2 best-track databases
- URL: https://www.nhc.noaa.gov/data/
- Type: post-event, curated tropical-cyclone best-track record.
- NHC's data archive lists Atlantic HURDAT2 for 1851–2025 and Northeast/North Central Pacific HURDAT2 for 1949–2025. The files contain six-hourly location, maximum wind, central pressure, and (beginning in 2004) storm-size information. NHC reported September 2026 revisions to historical seasons.
- Status: **BLUE** — retrospectively curated best-track records, not raw instrument streams and not forecasts.
- Use as a historical event record only after recording the applicable file revision and the best-track documentation.

## Observation exchange infrastructure — not itself an observation dataset

### S-013 — World Meteorological Organization (WMO) Information System / WIS2
- URL: https://wmo.int/activities/wmo-information-system-wis
- Type: international data-exchange infrastructure and policy/technical system.
- WMO describes exchange of observations from land stations, ships, ocean buoys, and satellites; WIS2 officially became operational in January 2025.
- Status: **GREEN as infrastructure documentation**; no individual weather observation is represented by this node.
- Use as a high-level network/context node only. Do not claim a particular dataset was transmitted via WIS2 without dataset-specific evidence.

## Deferred / excluded from Stage 1

- Biological/acoustic records, including whale-song recordings: Stage 2 proxy submap.
- Hydrologic response records (streamflow, river level, soil moisture where used as downstream indicators): evaluate for the separate proxy/environmental-response submap rather than quietly mixing with weather observations.
- Forecasts, numerical weather prediction, reanalysis, hindcasts, simulations, and model output: excluded from the Stage 1 observation map.
- Meteorological equations, physical explanations, and causal theories: excluded from Stage 1.
- Commercial or access-restricted lightning products: record access conditions separately; do not copy restricted data into the repository.

## Source pages inspected for scan 001

- NOAA/NCEI ISD: https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database
- NOAA/NCEI GHCNd: https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily
- NOAA/NCEI NEXRAD: https://www.ncei.noaa.gov/products/radar/next-generation-weather-radar
- NOAA/NCEI IGRA: https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive
- NOAA/NCEI NODD: https://www.ncei.noaa.gov/products/ncei-data-noaa-open-dissemination-program
- NOAA SWPC Data Access: https://www.spaceweather.gov/content/data-access
- Argo GDACs: https://argo.ucsd.edu/data/data-from-gdacs/
- NASA GPM IMERG: https://gpm.nasa.gov/data/imerg
- NDBC historical data: https://www.ndbc.noaa.gov/historical_data.shtml
- NOAA CO-OPS station service: https://mapservices.weather.noaa.gov/static/rest/services/NOS_Observations/CO_OPS_Stations/MapServer
- NOAA NHC archive: https://www.nhc.noaa.gov/data/
- WMO WIS: https://wmo.int/activities/wmo-information-system-wis
