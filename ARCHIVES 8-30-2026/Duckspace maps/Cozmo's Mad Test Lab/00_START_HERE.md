# Cozmo's Mad Test Lab — Duckspace Map

**Map version:** 0.3 — first WIP adventure scope and endpoint
**Purpose:** Persistent, machine-readable world model and campaign starting state for the three-adventurer Lab scenario.

## Restoration / read order

1. `00_START_HERE.md` — this recovery guide and file map.
2. `static/LAB_DESIGN_RULES.md` — binding Lab fair-play, recovery, and player-agency rules.
3. `static/COMBAT_RULES.md` — combat declaration procedure, D20 prototype, party profiles, spellcasting, and oil teamwork.
4. `static/PARTY_STARTING_LOADOUTS.json` — DM reference for initial character equipment and resources. Respect the thief's oil secrecy instruction.
5. `static/LAB_STATIC_MAP.json` — immutable world topology, entities, and relationships.
6. `static/encounters/01_FROZEN_CAVE_GATE.json` and `01_FROZEN_CAVE_GATE_RESET_RULE.json` — opening gate obstacle and its local reset.
7. `static/encounters/02_GOBLIN_FORK_ENCOUNTER.json` — the first goblin team, tactics, and initial balance.
8. `campaign/INITIAL_CAMPAIGN_STATE.json` — initial mutable state for a new run.

Read the files; do not rely on remembered summaries. The static map describes what the Lab is. The campaign state describes what is true in this particular run. Update campaign state as play changes the world; do not edit static facts merely because a player changes them.

## Core scenario

Cozmo invites three adventurers to join his organization. He brings them to the Lab entrance, where the gate and resurrection Shrine are located. He explains the recovery arrangement and warns that abusing it may attract the DM's attention. He then bids farewell. The party begins in a frozen cave before an iron gate that blocks the tunnel onward.

After the gate, a tunnel leads to a three-way fork. One large goblin leader and three minions emerge from the right-hand path. All four carry clubs.

The larger campaign objective is to work together through the Mad Test Lab and recover the McGuffin. The first playable adventure is deliberately smaller: Cozmo's briefing, the frozen cave/gate, the tunnel and three-way fork, and the goblin encounter. The first adventure ends when the goblin group is overcome. At that point announce **TO BE CONTINUED** and stop; later Lab areas are unwritten.

## Party model

The scenario has three adventurer roles: thief/sneak, fighter/tank, and mage. Character names, player identities, ancestries, and exact game-system builds remain to be assigned. Current prototype profiles and loadouts are in the combat/loadout files.

## Map boundaries and truth discipline

- Treat `static/` as the authored, stable world/design layer. Changes caused by play belong in `campaign/`.
- Distinguish decisions confirmed by Cozmo from initial numerical tuning proposed by Luma.
- Do not invent exact details for unknown rooms or the McGuffin location.
- Preserve at least one survivable route to the goal without any character dying.
- A failed attempt must not silently make the adventure unwinnable.
- The thief's two oil bottles are a deliberate undisclosed inventory item. Do not hint at or volunteer them.

## Current starting position

The initial campaign state places the three adventurers in the frozen cave, immediately before the frozen iron gate. The Shrine is available near the Lab entrance. Cozmo has completed the briefing and departed. The goblin encounter is the first adventure's endpoint. At campaign start, it is not yet active.

## Revision practice

Keep this map self-describing. When adding rooms, objects, hazards, puzzle logic, or campaign changes, update the relational map and the appropriate encounter/state record. Preserve prior campaign events rather than silently rewriting history.
