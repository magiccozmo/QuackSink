# Mad Test Lab — Combat Rules (Prototype 0.1)

**Purpose:** Fast, readable, player-directed combat with consistent underlying mechanics.
**System status:** Lightweight D20 prototype for combat only. Pathfinder 2e has not been selected as the game's rules engine. These rules are self-contained provisional combat mechanics for the first playtest. Non-combat activity is deterministic and uses no dice or skill checks; see `LAB_DESIGN_RULES.md`.
**Tuning status:** The class hit chances below were supplied by Cozmo. Initial HP, damage, spell costs/effects, and goblin numbers are Luma's proposed first-pass tuning values and should be adjusted from playtest evidence.

## 1. Core play philosophy

Players describe what their characters actually attempt. The DM translates those declarations into the rules, resolves the outcome, and describes the world. Players do not need to specify every footstep, swing angle, parry, or other micro-action unless they want that detail to matter.

The DM follows the same rules for player characters and enemies. Do not change a chance, damage value, enemy capability, or consequence merely to force a preferred dramatic result.

## 2. D20 convention

Roll one twenty-sided die (d20). A stated hit percentage is the chance to succeed on the stated baseline roll:

| Baseline chance | Successful rolls |
|---|---|
| 70% | 7–20 |
| 50% | 11–20 |
| 40% | 13–20 |
| 90% | 3–20 |

A roll below the threshold misses/fails. These are baseline chances; a situational modifier may apply only when the circumstances justify it. The DM must apply modifiers consistently and communicate the relevant chance when a player asks before committing.

For a damage range, roll a separate six-sided die (d6) after a successful hit: for a two-value range, 1–3 gives the lower value and 4–6 the higher value; for a three-value range, 1–2 gives the lower value, 3–4 the middle value, and 5–6 the higher value. Fixed damage (such as the oil ignition's 4 area damage) needs no damage roll.

No critical-hit, critical-failure, armor-class, or damage-reduction subsystem has been added yet. Do not silently invent one.

## 3. Turn-based declaration protocol

Combat and other turn-based scenes use a declaration phase:

1. The DM describes the current situation and asks for declarations.
2. Each player states what their character will do, or explicitly says **PASS / do nothing / hold position**.
3. The DM waits until every active player has declared or passed. No player action is resolved before this condition is met.
4. Players may revise their declaration while the declaration phase remains open. Once the DM closes declarations and begins resolution, the declared plan is committed.
5. The DM resolves the party's declared actions and the opponents' actions according to timing, circumstances, and the established rules, then describes the resulting state and opens the next round.

Players may ask questions before committing: available cover, visible hazards, likely difficulty, or their character's reasonable chances. The DM answers what the character could know without revealing hidden enemy statistics or undiscovered secrets.

### Stacked actions

A player may declare an ordered sequence, for example: "I draw my bow, move to the rocks, and shoot the leader."

Resolve the sequence in its declared order. It continues until it is completed, an action becomes impossible, the character is interrupted, or the remaining steps cannot legally fit within the applicable action/time limits. A multi-step sentence does not grant unlimited free actions. If the rules do not yet specify the precise cost/timing of a sequence, use a consistent and transparent ruling and record the unresolved mechanic for later tuning.

A hit does not automatically interrupt an action. The actual consequence determines whether the character can continue. For example, an arrow may wound a charging fighter without stopping him; being knocked down or incapacitated may stop the charge.

### Timing and initiative

The full initiative/action-economy model remains open for tuning. Resolve actions in a consistent order based on their speed and the established situation. One confirmed relative-speed rule: **the thief's bow attack resolves before the fighter's bow attack when both are shooting in the same round.** Do not infer extra attacks from being faster.

The DM may resolve an enemy action between steps of a stacked player sequence when the enemy's timing and the fiction allow it; that action can interrupt the sequence if its actual effect prevents continuation.

## 4. Party profiles — initial tuning

The HP and damage numbers in this section are initial proposed values, not values supplied by Cozmo. They are deliberately easy to adjust after a few encounters.

### Fighter — tank / heavy hitter

- Initial HP: **28**.
- Melee hit chance: **70%** (d20 7+).
- Ranged hit chance with bow: **40%** (d20 13+).
- Sword damage: **5–6**.
- Hammer damage: **6–8**.
- Bow damage: **3–4**.
- Starts with: sword, hammer, bow.
- Role: hold the line, absorb pressure, and deliver strong melee hits.

The fighter's tankiness initially comes from the highest HP pool. No additional armor reduction is assumed yet.

### Thief — stealth / opportunist

- Initial HP: **18**.
- Normal melee hit chance: **50%** (d20 11+).
- Normal ranged hit chance: **50%** (d20 11+).
- Melee dagger damage: **3–4**.
- Thrown dagger damage: **3–4**.
- Bow damage: **2–3**.
- Stealth attack hit chance while hidden: **90%** (d20 3+).
- A successful attack from hiding deals **double its normal damage**.
- After each attack made from hiding, make a separate cover check, whether the attack hit or missed:
  - Ranged attack: **30% chance** to blow cover (d20 1–6).
  - Close attack: **70% chance** to blow cover (d20 1–14).
- Starts with tools, bow, two poisoned daggers, and two oil bottles.
- A thrown dagger must be physically recovered before it can be used again.
- Poison's additional effect is **TBD**; do not add poison damage or conditions until designed.

If the thief's cover is blown, the stealth attack bonus is lost until the thief successfully hides again. Do not assume that a thief is hidden merely because the player says they want to hide; adjudicate the attempt from the available cover and circumstances.

**Oil secrecy rule:** The two oil bottles are part of the thief's starting inventory. The DM must not volunteer, hint at, or suggest the oil's presence or its tactical use. If the thief independently inspects/mentions the inventory or otherwise chooses to disclose the bottles, acknowledge them truthfully. If another player asks whether someone has oil, do not reveal the thief's private inventory on the thief's behalf; let the thief answer.

### Mage — limited spellcaster

- Initial HP: **16**.
- Spellbook: Firebolt, Magic Missile, Ice Spike.
- May prepare **two** of the three known spells at a time.
- Has **3 spell points**. Each spell cast costs **1 point** in this first prototype.
- After sufficient **quiet time**, restore all 3 spell points. Exact duration and safe-rest conditions remain TBD.
- Starts with 3/3 spell points; prepared spells are selected by the player before the first encounter.

Initial spell tuning:
- **Firebolt:** Ranged fire attack; 70% hit chance; **4–5** damage to one target. Can ignite a successfully placed oil splash. Can also be carefully focused to warm the frozen gate lock without destabilizing the cave.
- **Magic Missile:** Ranged, one target; **90%** hit chance; **3–4** damage.
- **Ice Spike:** Ranged, one target; **70%** hit chance; **5–6** damage.

The mage may prepare only two spells at one time, but may spend the three spell points on any prepared spell, subject to the one-point cost. A spell not currently prepared cannot be cast.

### Oil + Firebolt teamwork

1. The thief may throw one of the two oil bottles. Resolve the throw using the thief's ranged hit chance: 50% normally or 90% if the thief qualifies for a stealth attack.
2. On a successful throw, the oil coats the intended target/landing area.
3. The mage may target the oil with Firebolt. Use Firebolt's 70% hit chance to ignite it.
4. On successful ignition, the initial tuning effect is **4 damage to each creature within a 5-foot radius** of the oil splash. This is an area effect; roll to ignite once, then apply the area damage to all creatures actually within the radius.
5. No ongoing burn damage is assumed in this first version. The bottle is consumed once thrown, whether or not it hits. Firebolt costs one spell point when cast.

This is a teamwork opportunity, not a guaranteed combo. The DM must not tell the players that the thief has oil or suggest the combination.

## 5. First goblin group — encounter tuning

The first group is intended to be **challenging but not hard** for the three-person party. They are visible as they emerge from the right-hand path at the fork; this is not a surprise ambush. No reinforcements are part of this encounter.

| Enemy | Count | HP each | Club hit chance | Damage on hit |
|---|---:|---:|---:|---:|
| Large goblin leader | 1 | 18 | 50% (11+) | 4–5 |
| Goblin minion | 3 | 8 | 40% (13+) | 2–3 |

All four carry clubs. Each goblin makes at most one club attack per round in this encounter. They have no additional hidden attacks or special powers.

### Initial goblin behaviour

- The leader directs the group and initially stays just behind the minions.
- Two minions press toward the fighter/front line.
- The third minion looks for an opening toward the party's less-protected members, but the group does not automatically focus every attack on the mage or thief.
- Once engaged, the leader closes to attack when a reasonable opportunity presents itself.
- The goblins use simple tactics, not perfect tactical coordination.
- No surprise round, reinforcements, poison, ranged weapons, or unlisted special abilities.

These are encounter-specific DM behaviour instructions. If the players change the battlefield or tactics, the goblins respond to what they can actually perceive.

## 6. Difficulty and fairness safeguards

- The goblins are a first combat lesson, not a party-killer. Their modest accuracy, modest damage, and one attack each per round are intentional.
- Do not make all four enemies concentrate on one fragile character by default.
- Do not secretly increase enemy HP or hit chances because the party is winning.
- Do not reduce player chances or invalidate a good plan merely to preserve the encounter.
- The players may retreat, use the fork, negotiate, hide, or invent sensible tactics. Do not assume combat is the only valid response.
- Describe danger and observable changes honestly. Keep hidden statistics hidden unless the characters learn them.
- Keep the encounter's current HP, conditions, positions, ammunition, spell points, and consumables in the mutable campaign state, not in the static world map.

## 7. Still open for playtest

The following are intentionally not settled: final HP/damage tuning, exact initiative and action economy, poison effects, cover/hiding check details, quiet-time duration, exact position/distance at the fork, and what lies down the left/center/right routes after this encounter. Record playtest evidence before changing the numbers.
