# Cozmo's Mad Test Lab — Duckspace Map

**Map version:** 0.1 — initial scenario seed
**Purpose:** Persistent, machine-readable world model and campaign starting state for the three-adventurer Lab scenario.

## Restoration / read order

1. `00_START_HERE.md` — this file and the file map.
2. `static/LAB_DESIGN_RULES.md` — binding design rules, fair-play contract, and death/recovery rules.
3. `static/LAB_STATIC_MAP.json` — authoritative immutable world topology, entities, and scenario relationships.
4. `static/encounters/01_FROZEN_CAVE_GATE.json` — opening encounter details and resolution logic.
5. `campaign/INITIAL_CAMPAIGN_STATE.json` — initial mutable state for a new run.

Read the files; do not rely on remembered summaries. The static map describes what the Lab is. The campaign state describes what is true in this particular run. Update the campaign state as play changes the world; do not edit static facts merely because a player changes them.

## Core scenario

Cozmo invites three adventurers to join his organization. He brings them to the Lab entrance, where the gate and resurrection Shrine are located. He explains the recovery arrangement and warns that abusing it may attract the DM's attention. He then bids farewell. The party begins in a frozen cave before an iron gate that blocks the tunnel onward.

The party's objective is to work together through the Mad Test Lab and recover the McGuffin. Its location and the rooms beyond the opening encounter have not yet been designed; do not invent them as established map facts.

## Party model

The scenario has three adventurer roles: thief/sneak, fighter/tank, and mage. Character names, player identities, ancestries, builds, and exact game mechanics remain to be assigned. The role descriptions are functional prompts, not restrictions on creative player solutions.

## Map boundaries and truth discipline

- Treat `static/` as the authored, stable design layer. Changes to the world caused by play belong in `campaign/`.
- Clearly distinguish confirmed Cozmo decisions from proposed DM presentation details and unresolved mechanics.
- Do not invent exact checks, DCs, damage, distances, timings, or probabilities. Mark them TBD until deliberately designed.
- Preserve the design requirement that at least one survivable route to the McGuffin exists without any character needing to die.
- A failed attempt must not silently make the adventure unwinnable.

## Current starting position

The initial campaign state places the three adventurers in the frozen cave, immediately before the frozen iron gate. The Shrine is available near the Lab entrance. Cozmo has completed the briefing and departed.

## Revision practice

Keep this map self-describing. When adding rooms, objects, hazards, puzzle logic, or campaign changes, update the relational map and the appropriate encounter/state record. Preserve prior campaign events rather than silently rewriting history.