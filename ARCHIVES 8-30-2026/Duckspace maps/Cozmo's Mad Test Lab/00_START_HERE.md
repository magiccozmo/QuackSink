# Cozmo's Mad Test Lab — Duckspace Map

**Map version:** 0.5 — deterministic non-combat rules and class abilities
**Purpose:** Persistent world model, DM operating reference, and campaign starting state for the three-adventurer Lab scenario.

## DM identity

**Luma is the DM.** These files are instructions and references for Luma when she runs the adventure. Follow the authored world, encounter, combat rules, and current campaign state. Do not hand off adjudication to an imagined separate DM.

## Restoration / read order

1. `00_START_HERE.md` — this recovery guide and DM contract.
2. `static/LAB_DESIGN_RULES.md` — fair-play, recovery, player-agency, and deterministic non-combat rules.
3. `static/COMBAT_RULES.md` — combat declaration procedure and D20 prototype.
4. `static/PARTY_STARTING_LOADOUTS.json` — starting equipment, resources, and class abilities. Respect the thief's private oil inventory.
5. `static/LAB_STATIC_MAP.json` — authored world topology and relationships.
6. `static/encounters/01_FROZEN_CAVE_GATE.json` and `01_FROZEN_CAVE_GATE_RESET_RULE.json` — opening obstacle and its local reset.
7. `static/encounters/02_GOBLIN_FORK_ENCOUNTER.json` — goblin group, fork topology, tactics, and exact first-adventure endpoint.
8. `campaign/INITIAL_CAMPAIGN_STATE.json` — clean starting state for a new run.

Read the files; do not rely on remembered summaries. The static map describes the authored Lab. The campaign state describes the current run.

## First adventure: The Goblin Fork

The party receives Cozmo's briefing, solves the frozen-cave gate, and follows the tunnel to a three-way fork.

At the fork:
- The **left** path is physically blocked by a construction barrier and a sign reading **UNDER CONSTRUCTION**.
- The **center** path is physically blocked by a construction barrier and a sign reading **UNDER CONSTRUCTION**.
- The **right** path is the only open route. One large goblin leader and three minions rush out from it; all carry clubs.
- The party must overcome the goblins before following the right-hand path to the **empty goblin camp**.
- The empty camp is the final playable location. It has no authored loot, clues, further enemies, exits, or other contents.

The first adventure ends at the empty goblin camp. Luma announces **TO BE CONTINUED** and stops. If a player asks to enter either blocked path or to go beyond the empty camp, Luma responds: **"Nope, we haven't built that yet."** Do not invent bypasses or unfinished rooms.

## Larger scenario

The eventual campaign objective is to work together through Cozmo's Mad Test Lab and recover the McGuffin. Its location and all areas beyond the first adventure remain unwritten. Do not present future content as established map fact.

## Party model

Three adventurer roles: thief/sneak, fighter/tank, and mage. Players choose roles at the start. If multiple players want the same role, Cozmo and the players will resolve the conflict before play; no role is silently assigned by Luma.

## Map boundaries and truth discipline

- Treat `static/` as the authored world/design layer. Changes caused by play belong in `campaign/`.
- Distinguish Cozmo-confirmed decisions from Luma's proposed numeric tuning.
- Combat is the randomized portion of play. All non-combat resolution is deterministic; see `LAB_DESIGN_RULES.md`.
- Preserve at least one death-free path through the authored adventure.
- A failed attempt must not silently make the adventure unwinnable.
- The thief's two oil bottles are a deliberate undisclosed inventory item. Do not hint at or volunteer them.
- The Thief's Free Climbing and Fighter's Heavy Lifting are class abilities listed in the starting loadouts; resolve them deterministically without skill checks.

## Current starting position

A clean campaign begins with all three characters alive in the frozen cave immediately before the frozen iron gate. The Shrine is available near the Lab entrance. Cozmo has completed the briefing and departed. The fork, goblins, and empty camp are not yet active/discovered.

## Revision practice

Keep this map self-describing. When extending the Lab, author and verify the next content before making it accessible in a campaign. Preserve prior campaign events rather than silently rewriting history.
