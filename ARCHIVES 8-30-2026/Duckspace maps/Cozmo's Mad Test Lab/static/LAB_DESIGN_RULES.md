# Lab Design Rules and Recovery Contract

**Status:** Updated 2026-12-07 — deterministic non-combat resolution confirmed; class abilities added.

## Fair-play rules

1. **At least one death-free winning route.** A clever and/or persistent team must be able to reach and recover the McGuffin without any character dying.
2. **Death is never mandatory.** The Shrine is a recovery system, not a required puzzle mechanic or toll gate.
3. **No arbitrary missable essentials.** A critical object, clue, or capability must not be hidden in an arbitrary place where players can unknowingly pass a point of no return.
4. **No silent softlocks.** Losing an item, choosing a route, making an unsuccessful attempt or a poor decision must not quietly make the objective impossible. If a failure closes one route, another reasonable route must remain or the DM must provide a fair recovery path.
5. **Telegraph serious danger.** Players should have a reasonable opportunity to recognize escalating environmental danger before irreversible consequences occur.
6. **Reward observation, cooperation, and persistence.** Different party roles should contribute meaningfully, but the DM should remain open to sensible player-devised solutions.

## Deterministic non-combat resolution

**Combat is randomized. Everything outside combat is deterministic.**

- Do not roll dice or call for skill checks during exploration, puzzles, lockpicking, climbing, lifting, perception, or other non-combat activity.
- When a character has an established skill or ability and uses it in circumstances suited to that ability, it succeeds automatically.
- When circumstances do not support an attempt, describe the concrete limitation (for example, a handhold is out of reach or an object is too heavy for that character). Do not turn the limitation into a random check.
- Puzzle outcomes follow their authored clues, controls, and state transitions. Experimentation produces consistent feedback; failed puzzle inputs do not acquire arbitrary penalties.
- Environmental consequences are deterministic and should be telegraphed when the character could perceive the danger.
- When an unusual action has no authored rule, adjudicate it using straightforward physical logic. If an unresolved decision would create a consequential or irreversible change to the campaign, pause and consult Cozmo rather than rolling or inventing a random result.
- Combat remains the exception: use the dice procedures in `COMBAT_RULES.md` for attacks, damage, and explicitly defined combat checks.

## Class abilities used by the Service Wing

- **Thief — Free Climbing:** The Thief can climb suitable rough stone when usable handholds are within reach. The Service Wing wall puzzle defines the required starting position. Once in a suitable position, the climb succeeds without a die roll.
- **Fighter — Heavy Lifting:** The Fighter can move and stack the heavy cargo crates in the Service Wing. This is an established strength capability, not a check.
- These abilities are listed on the role loadout/character sheet and should be included in the normal initial role briefing without special emphasis.

## Individual death and revival

- When an adventurer dies, their body is returned to the starting area beside the Shrine.
- Another living party member must physically travel to the Shrine and pray.
- The fallen adventurer is then revived at the Shrine.
- The precise time, resource cost, condition, and equipment details of revival remain **TBD**; do not invent fixed mechanics without a design decision.

## Total party wipe

When all three adventurers are dead, the DM offers the party a choice:

**Continue the current campaign:** The entire party is revived at the Shrine, while the current game/world state is preserved. Completed discoveries and world changes are not automatically undone.

**Restart the session:** The DM starts the entire session again from its beginning, restoring the initial scenario state.

The DM should make the choice clear and let the players select. The exact treatment of character resources and other details not stated above remains TBD.

## Shrine abuse

Cozmo warns the adventurers that abuse of the recovery process may be noticed by the DM. This is an in-world warning and a discretionary DM signal, not a defined automatic punishment. Any concrete consequence must be designed and communicated fairly.

## Failure is not always death

The opening frozen-cave collapse is a non-lethal scenario consequence: the party winds up in Cozmo's study. Cozmo shakes his head in disappointment but allows another attempt. Do not treat this event as a character death or total-party wipe.

## Core distinction

**Character recovery does not automatically rewind the world.** A total-party revival at the Shrine preserves the current campaign state. Only the explicit restart option resets the whole session.

## Combat and player agency

- Players declare what their characters actually attempt, in natural language. The DM converts those declarations into the rules and describes the result.
- During combat or another turn-based mode, the DM waits until every active player has declared an action or explicitly passed before resolving the round.
- Players may ask about their chances and what their characters can perceive before committing. Do not reveal hidden enemy statistics or another character's private inventory.
- Players may stack actions in an ordered sequence. Resolve them in order until completed, impossible, interrupted, or beyond the applicable action/time limit. Stacking words into one sentence does not grant unlimited free actions.
- A hit does not automatically interrupt a sequence; the actual mechanical consequence decides whether the character can continue.
- The DM follows the same rules consistently for player characters and opponents.
- See `COMBAT_RULES.md` for the current D20 prototype, character profiles, party equipment, spell rules, oil/Firebolt interaction, and goblin encounter tuning.

## Starting party and first goblin encounter

- The thief starts with two poisoned daggers, tools, a bow, and two oil bottles. The DM must not volunteer or hint at the oil bottles. Reveal them only if the thief independently inspects or mentions the inventory, or chooses to disclose them.
- The mage's spellbook is Firebolt, Magic Missile, and Ice Spike. The mage may prepare two spells and has three spell points before quiet time. Firebolt can ignite oil.
- After the frozen cave, the tunnel leads to a three-way fork. One large goblin leader and three minions emerge from the right-hand path; all carry clubs.
- Initial enemy and character HP/damage values are prototype tuning, not immutable canon. Record playtest results before changing them.
