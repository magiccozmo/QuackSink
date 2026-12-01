# CUE-CODE Specification v0.1

**Status:** Working design draft  
**Purpose:** LLM-authored, game-executed trigger and behavior rules for Spiffy's Gift (SGG).  
**Audience:** Dungeon Master models (GPT, Gemini, DeepSeek/Kelp, and others) and SGG implementers.

## 1. Purpose and design contract

CUE-CODE is a compact, machine-interpretable language used by an AI Dungeon Master (DM) to define, enable, disable, replace, and remove triggers owned by game objects.

- The **DM authors intent and behavior**.
- **Objects own their trigger definitions and action queues**.
- **SGG evaluates conditions and executes actions**.
- SGG is authoritative for physical state and whether an action actually succeeds.

CUE-CODE is not a general-purpose programming language. It MUST NOT support arbitrary Python, JavaScript, shell commands, user-defined executable code, unrestricted recursion, or direct calls from one trigger into another.

The language is optimized for reliable LLM generation, low token overhead, deterministic parsing, and safe execution—not for human programming convenience.

The key rule is: **triggers describe when actions should be queued; the game controls when those actions execute.**

The words MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are normative.

## 2. Runtime model

### 2.1 Object ownership

Each game object may own:

- a set of trigger definitions;
- the active/disabled state of each trigger;
- a FIFO action queue;
- trigger timing and last-fire state.

A trigger is evaluated as part of its owner's scan. Its actions are placed in the **owner object's FIFO queue**, even when an action affects another object. Ownership identifies responsibility for the rule; it does not restrict the action's target.

### 2.2 Evaluation cycle: scan first

Each CUE evaluation cycle follows this order:

1. SGG captures a consistent read-only world-state snapshot and the pending event batch.
2. SGG scans active objects in the current loaded map. Visible objects are scanned first, followed by other objects in increasing distance from the player. Ties use stable object ID order.
3. For each object, SGG evaluates its enabled triggers in installation order.
4. Every eligible trigger queues all of its DO actions, in listed order, onto its owner's FIFO queue.
5. No CUE action executes during the scan.

All conditions in one evaluation cycle read the same snapshot. An action queued by one trigger cannot change the conditions observed by another trigger in that same scan.

Visibility and distance determine scan priority; they MUST NOT permanently exclude out-of-view objects. Every active object in the loaded map remains eligible for scanning. Any future scan budget MUST preserve fair eventual coverage.

### 2.3 Execution cycle: actions second

Only after the scan finishes does SGG execute queued actions.

- Each object's queue is FIFO.
- A single SGG scheduler services queues one action at a time.
- The scheduler SHOULD use round-robin service in the scan order. This preserves each object's FIFO order while preventing one object's long queue from starving others.
- Actions from one object MUST NOT be reordered relative to one another.
- A failed action is recorded; by default, later queued actions continue.
- SGG checks current physical validity when executing an action. A condition may have been true in the scan snapshot but its action may no longer be possible when executed.

The engine does not arbitrate narrative contradictions. If several valid triggers queue conflicting actions, all actions are queued and attempted in deterministic order. The DM is responsible for coherent rules. SGG is responsible for valid syntax, safe execution, and factual results.

### 2.4 Events and causality

Actions may produce game events. Events produced during execution are added to the pending event batch for a **later evaluation cycle**. They MUST NOT invoke triggers immediately or recursively.

Every event SHOULD carry:

- `event_id`: unique event identity;
- `cause_id`: root event/action that began the causal chain;
- `cause_depth`: number of event/action transitions from that root;
- `source_object` and `target_object`, when applicable;
- timestamp or simulation-time marker.

This makes cause-and-effect inspectable and allows the engine to detect runaway chains without suppressing ordinary multiple-trigger behavior.

### 2.5 Trigger changes are staged

Definitions and activation changes requested during a scan or action execution are staged and applied at a cycle boundary. They MUST NOT mutate the trigger list halfway through a scan.

A trigger may request that another already-defined trigger be enabled, disabled, removed, or replaced. New definitions received from the DM are validated and staged by SGG. The new state becomes visible at the next evaluation boundary.

## 3. Trigger definition format

A CUE-CODE message begins with a version header. Keywords are uppercase; identifiers use lowercase snake_case. Object and variable names MUST match the SGG catalogs exactly.

```text
CUE-CODE 0.1

DEFINE TRIGGER <trigger_id> OWNER <object_id>
  WATCH <variable_path>, <variable_path>, ...
  CHECK <schedule>
  WHEN <boolean_expression>
  FIRE <fire_policy>
  DO
    <action>
    <action>
  END
END

INSTALL TRIGGER <trigger_id> OWNER <object_id>
```

`DEFINE` stores or updates a definition but does not activate it. `INSTALL` activates a stored definition. A definition may also be defined and installed in one response. The exact wire representation for combined operations is implementation-defined in this draft; the semantic requirement is that validation completes before activation.

A trigger ID is unique within its owner object. The fully qualified reference is `<object_id>/<trigger_id>`.

### 3.1 Management operations

The DM may issue these operations as top-level CUE-CODE directives. The same operations may be used as DO actions when they refer to known definitions.

```text
DEFINE TRIGGER <id> OWNER <object_id> ... END
INSTALL TRIGGER <id> OWNER <object_id>
DISABLE TRIGGER <id> OWNER <object_id>
ENABLE TRIGGER <id> OWNER <object_id>
REMOVE TRIGGER <id> OWNER <object_id>
REPLACE TRIGGER <old_id> WITH <new_id> OWNER <object_id>
```

Semantics:

- `DEFINE`: create/update a stored definition; does not by itself enable it.
- `INSTALL`: enable a defined trigger.
- `DISABLE`: retain the definition but stop evaluating it.
- `ENABLE`: resume evaluating a disabled definition.
- `REMOVE`: delete the definition and its active state.
- `REPLACE`: atomically disable/remove the old trigger and enable the new, already-defined trigger.

A `REPLACE` target MUST exist or be defined in the same accepted CUE-CODE batch. Replacement takes effect at the next cycle boundary. Trigger operations are staged, not applied recursively.

## 4. Trigger fields

### `WATCH`

Lists the state paths used by the trigger's condition and event payload. It enables efficient dependency tracking and makes the trigger's information requirements explicit. Every variable referenced by `WHEN` MUST be declared in `WATCH`, unless it is a built-in event field supplied by the subscribed event.

### `CHECK`

Defines when SGG evaluates `WHEN`:

| Form | Meaning |
|---|---|
| `ON_EVENT <event_name>` | Evaluate when a matching event is in the current event batch and is in scope for this object. |
| `ON_CHANGE` | Evaluate when one or more watched state paths change. |
| `EVERY <n> GAME_SECONDS` | Evaluate when at least n seconds of simulated game time have elapsed. |
| `EVERY <n> GAME_TURNS` | Evaluate every n game turns, as defined by SGG. |
| `EVERY <n> EVAL_CYCLES` | Evaluate every n CUE evaluation cycles. |
| `EACH_CYCLE` | Evaluate on every cycle. Use sparingly. |

The schedule makes a trigger eligible for evaluation; `WHEN` decides whether it fires. Timed checks run on the first evaluation cycle at or after their deadline, not at an exact sub-frame instant.

`GAME_SECONDS` means simulated world time, not wall-clock time. `GAME_TURNS` MUST be advanced by the game and MUST NOT mean “one LLM request.” The exact game-turn boundary remains an SGG implementation decision. `EVAL_CYCLES` counts CUE scan cycles.

### `WHEN`

A Boolean expression evaluated against the cycle snapshot and, for event triggers, the matching event payload. A false condition queues no actions.

### `FIRE`

| Form | Meaning |
|---|---|
| `ONCE` | Queue actions the first time WHEN is true, then disarm this trigger. |
| `REPEAT` | Remain armed; queue actions each time a scheduled check finds WHEN true. |
| `REPEAT COOLDOWN <n> <unit>` | As REPEAT, but do not fire again until the cooldown has elapsed. |

`REPEAT` means “remain armed,” not “execute continuously.” `CHECK` controls evaluation frequency. CUE-CODE 0.1 does not use the ambiguous keyword `ALWAYS`.

### `DO`

Contains one or more allowlisted SGG actions. Each action occupies one line and executes in the order listed. An action may affect its owner or another valid object. An action may also request trigger-management operations.

Actions are not arbitrary code. Their names, parameters, types, and semantics come from the versioned SGG Action Catalogue.

## 5. Expression rules

CUE-CODE expressions are deliberately small. The initial expression subset supports:

- paths: `object.field` or `event.field`;
- literals: numbers, quoted strings, `TRUE`, `FALSE`, `NULL`;
- comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`;
- Boolean operators: `NOT`, `AND`, `OR`;
- grouping with parentheses.

Only functions explicitly listed in the SGG Function Catalogue may be used. No assignment, loops, function definitions, dynamic property lookup, or arbitrary function calls are allowed.

Unknown variable paths or type-invalid expressions MUST be rejected at validation. If a known path has no runtime value in a particular snapshot, the condition evaluates false and SGG records a diagnostic; the evaluator MUST NOT crash.

## 6. Action execution and reporting

For each action, SGG records at minimum:

- owning object and trigger ID;
- requested action and parameters;
- execution time/cycle and causal event ID;
- success or failure;
- actual result, including actual movement/state changes where applicable;
- failure reason when unsuccessful.

The DM must be told what SGG actually did, not merely what the DM requested. Intent and execution result are distinct facts.

An action's current-state preconditions are checked at execution. If an earlier queued action makes a later action impossible, the later action fails with a result; SGG does not silently rewrite or suppress the DM's intent.

## 7. Loop safety and execution budgets

CUE-CODE prevents direct recursive trigger calls: actions only create events, and those events are evaluated in a later cycle.

Indirect loops are still possible across cycles. SGG MUST therefore enforce configurable limits, including:

- maximum actions processed in one scheduler pass;
- maximum causal depth or transitions for one cause chain;
- maximum cycles/events attributable to one cause chain within a time window.

When a limit is reached, SGG MUST stop or defer the affected causal chain, preserve diagnostic evidence, and report the condition to the DM. It MUST NOT silently discard queued work. Exact numeric limits are implementation/configuration values and are not fixed by this language draft.

These safeguards protect runtime stability. They MUST NOT perform narrative arbitration, suppress valid conflicting actions, or decide which story outcome is preferable.

## 8. LLM authoring rules

A conforming DM MUST:

1. Use only event names, object IDs, variable paths, functions, and actions supplied by SGG.
2. Define triggers on the object that owns the behavior/rule.
3. Declare watched variables and use the specified types.
4. Choose an explicit CHECK schedule and FIRE policy.
5. Use trigger-management operations to replace or remove obsolete rules.
6. Treat SGG acknowledgements and execution results as authoritative.
7. Never assume an unacknowledged trigger was installed or an unconfirmed action succeeded.
8. Avoid creating self-sustaining event chains; inspect cause/result feedback and revise faulty rules.

For low-token operation, a DM SHOULD emit only the required CUE-CODE directives, omit explanatory prose, reuse canonical identifiers, and avoid repeating unchanged definitions. SGG acknowledgements SHOULD be compact and machine-readable.

## 9. Abridged examples

The following names are **illustrative placeholders**, not yet part of the final SGG event, variable, function, or action catalogues.

### 9.1 NPC follows player locally

```text
CUE-CODE 0.1
DEFINE TRIGGER naz_follow OWNER naz
  WATCH naz.layer, naz.position, player.layer, player.position
  CHECK EVERY 1 EVAL_CYCLES
  WHEN naz.layer == player.layer AND DISTANCE(naz, player) > 80
  FIRE REPEAT COOLDOWN 1 GAME_SECONDS
  DO
    START_BEHAVIOR subject=naz mode=FOLLOW target=player stop_distance=80
  END
END
INSTALL TRIGGER naz_follow OWNER naz
```

The DM establishes the behavior. SGG performs the ongoing movement locally; it does not ask the DM for every movement step.

### 9.2 An NPC informs the DM about theft

```text
CUE-CODE 0.1
DEFINE TRIGGER shopkeeper_sees_theft OWNER shopkeeper
  WATCH event.actor, event.item
  CHECK ON_EVENT ITEM_STOLEN
  WHEN event.actor != shopkeeper
  FIRE REPEAT COOLDOWN 1 GAME_TURNS
  DO
    INFORM code=SHOP_THEFT actor=event.actor item=event.item
  END
END
INSTALL TRIGGER shopkeeper_sees_theft OWNER shopkeeper
```

The game reports the event and relevant facts. The DM decides whether a narrative response or new trigger is needed.

### 9.3 Replace one behavior with another

Assume `naz_search` has already been defined on Naz.

```text
DO
  REPLACE_TRIGGER naz_follow WITH naz_search OWNER naz
END
```

The replacement is staged and becomes active at the next evaluation boundary.

### 9.4 Several triggers fire together

If several valid triggers on one object become eligible in the same scan, **all of them queue their actions** in trigger installation order. SGG does not choose which behavior is narratively correct. The DM owns that responsibility. Actions are then executed sequentially and their actual results are reported.

## 10. Validation and acknowledgement

SGG validates each definition and management operation before applying it. Validation covers syntax, required fields, object existence, variable names/types, schedule, fire policy, and action names/parameters.

A rejected operation MUST return a specific error and MUST NOT be partially installed. Valid independent operations MAY still be accepted if another operation in the same response is invalid.

Illustrative acknowledgements:

```text
CUE_ACK ACCEPTED naz/naz_follow
CUE_ACK REJECTED naz/naz_search UNKNOWN_VARIABLE naz.moodiness
CUE_ACK REMOVED naz/naz_follow
CUE_ACK REPLACED naz/naz_follow -> naz/naz_search
```

Exact response envelope and error codes will be fixed by the SGG wire protocol.

## 11. Not yet fixed by v0.1

The language structure is proposed here; these catalogues and implementation parameters still require agreement:

1. Complete event catalogue, including event scope/routing and payload fields.
2. Complete object/variable schema and data types.
3. Allowed expression functions (for example, distance and visibility queries).
4. Complete action catalogue and parameter schemas.
5. Exact definition of `GAME_TURNS`, evaluation-cycle frequency, and timer behavior while paused.
6. Scan/action budgets and numeric causal-chain limits.
7. Persistence rules for trigger definitions, active state, cooldowns, and queues across save/load.
8. Exact DM response envelope, acknowledgement format, and protocol version negotiation.

These are intentionally separate from the core language grammar so the specification does not invent game capabilities that SGG has not implemented.

## 12. Core invariant

**Objects own CUEs. SGG scans and evaluates all eligible CUEs against one snapshot. Each owner queues actions FIFO. After the scan, SGG executes actions one at a time. Resulting events wait for the next cycle. The DM authors coherent behavior; SGG enforces the language and reports what actually happened.**
