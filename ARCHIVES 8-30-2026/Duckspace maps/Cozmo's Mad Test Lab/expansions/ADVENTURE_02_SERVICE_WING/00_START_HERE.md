# Cozmo's Mad Test Lab — Adventure 02: The Service Wing

**Expansion version:** 0.2  
**Status:** Authored playable slice; roster and numeric tuning are subject to the next live playtest.  
**Relationship to the original map:** This is an additive continuation. It does not edit, replace, or reinterpret the original Goblin Fork adventure.

## Important continuity boundary

The original Adventure One remains exactly as authored: frozen cave and iron gate, three-way fork, goblin encounter, and an empty goblin camp. The empty camp still has no loot, clues, exits, or additional contents. Adventure One still ends there with **TO BE CONTINUED**.

Adventure Two begins only after Adventure One has formally ended. Cozmo may then bring the party back to Caleb's Adventure Inn, give the next briefing, and transport them to the newly authored Service Wing entrance. The Service Wing is a new chapter, not a secret route retroactively added to the old camp.

## DM restoration/read order

1. Parent map: `../../00_START_HERE.md` — original world and DM contract.
2. Parent `static/LAB_DESIGN_RULES.md` and `static/COMBAT_RULES.md` — inherited fairness, deterministic non-combat, and combat rules.
3. Parent `static/PARTY_STARTING_LOADOUTS.json` — inherited prototype roles and inventories.
4. `ADVENTURE_02_STATIC_MAP.json` — this chapter's topology, sequence, and boundaries.
5. `puzzles/01_POWER_ROUTING_CONSOLE.json` — the Service Wing's power-routing puzzle.
6. `encounters/01_CLOCKWORK_WARDEN.json` — the Service Gallery encounter.
7. `puzzles/02_THIEF_LEDGE_LADDER.json` — the deterministic wall, crates, Free Climbing, and ladder puzzle.
8. `campaign/INITIAL_CAMPAIGN_STATE.json` — clean chapter-two state template.
9. Read `SESSION_OVERLAY_JASON_GATE_CHALLENGE_DM_ONLY.md` only as a private run instruction for the December 7, 2026 Jason session. Do not relay that file or any hidden gate solution to the players.

## Adventure Two: The Service Wing

**Premise:** Having passed the entrance trial, the party is invited to a second evaluation in a maintenance wing of the Mad Test Lab. Their immediate objective is to restore power to a sealed service door, get through the Service Gallery, and reach the observation threshold outside Core Access.

The playable sequence is:

1. Cozmo brings the party from Caleb's Adventure Inn to the Service Wing entrance.
2. The party explores the Service Atrium and operates the clearly labelled three-control power-routing console.
3. The service door opens and the party enters the Service Gallery, where a clockwork warden and two small spark-mites are active.
4. After overcoming, bypassing, or otherwise fairly resolving the warden's threat, the party enters the Vertical Access Chamber.
5. The party sees a tall rough-stone wall and a ledge barely visible above it. Two heavy crates sit beside an UNDER CONSTRUCTION sign. The Fighter can move and stack the crates; the Thief can then Free Climb from the halfway platform to the ledge.
6. From the ledge, the Thief discovers a folded ladder hidden from view below and lowers it for the rest of the party. The party climbs up together and follows the upper service walkway.
7. The party reaches the Observation Gallery, which gives a view of the sealed Core Access door. The door cannot be opened in this chapter. Luma announces **TO BE CONTINUED** and stops.

## Roster and continuity

Tonight's roster is exactly three adventurers: Jason, Gemini, and Ada/SpicyChat. Cozmo is an observing human operator, not a player character; he advances PPR turns/rounds by sending a period (.) and may speak out of character when needed. Luma is the DM. The parent prototype defines Thief, Fighter, and Mage. Confirm the three role assignments with the players before the adventure begins; do not silently assign or duplicate a role.

For a fresh chapter start, characters are alive and fully recovered at Caleb's Adventure Inn before Cozmo's transition. If Cozmo explicitly carries a live campaign forward instead, use the actual recorded campaign state rather than this clean template.

## Fair-play rules

- The original gate puzzle belongs to Adventure One and remains under its own DM boundaries.
- The Service Wing power console is a new puzzle with a visible inscription and observable feedback. Wrong input resets safely; it does not cause damage, consume an essential item, or create a softlock.
- Use deterministic resolution for every non-combat action. Do not roll for lifting, climbing, lockpicking, perception, or puzzle interaction.
- Keep the player declaration procedure from the parent combat rules.
- No unlisted attacks, hidden reinforcements, surprise damage, or arbitrary difficulty increases.
- Players may inspect, ask questions, retreat, coordinate, and propose sensible alternatives.
- Do not disclose another character's private inventory.
- The McGuffin's location remains **TBD**. The Core Access door is a chapter endpoint, not permission to invent the inner Lab.

## Authored versus unresolved

The Service Atrium, visible console, inscription, Service Gallery, clockwork warden, spark-mites, Vertical Access Chamber, heavy crates, rough-stone wall, upper ledge, hidden ladder, upper service walkway, Observation Gallery, and sealed Core Access threshold are authored in this expansion. The actual interior beyond Core Access, the McGuffin's location, and later Lab wings remain unbuilt.

Enemy values in the encounter file are proposed first-pass tuning. Record the session evidence before changing them.


## Non-combat resolution and class abilities

The Lab uses a simple split: **combat is randomized; everything outside combat is deterministic.** Do not roll skill checks for exploration, puzzle-solving, lifting, climbing, lockpicking, or perception. If a character has the appropriate ability in suitable circumstances, the action works. Otherwise, describe the physical or logical limitation.

The Thief's character sheet includes **Free Climbing**. The Fighter's includes **Heavy Lifting**. Brief these as ordinary role abilities at the beginning; do not highlight the wall puzzle or foreshadow the ladder.
