# Phase 1 — Foundation

**Status:** OPEN  
**Primary deliverables:** (A) evidence / indicator taxonomy; (B) steel-man objection register.  
**Starting point:** Gemini's adversarial review in the PPR exchange at 2026-12-11T04:58:33Z.

## 1. The problem we are actually investigating

The question is not simply “Are AIs conscious?” That wording collapses several distinct questions:

- What can a system do?
- What internal mechanisms does it use?
- Does it have subjective experience?
- Can it have welfare-relevant states?
- Could anything be good or bad for it?
- Does it have interests that humans should directly consider?
- What legal protections, if any, should apply?

The answer to one question does not automatically answer the others. A system could have sophisticated functional abilities without established sentience. A system could conceivably warrant a narrow precautionary safeguard without being granted legal personhood. Legal recognition is a social and institutional decision, not a consciousness measurement.

## 2. Deliverable A — evidence and indicator taxonomy

The taxonomy must be descriptive before it is evaluative. For each proposed indicator, record: operational definition, measurement method, unit of analysis, positive result, negative result, confounds, controls, theory relevance, and the exact claim the result can support.

### A1. Functional capability

Examples of testable subjects: memory across tasks, context tracking, integration of information, planning, flexible adaptation, metacognitive monitoring, self-modeling, goal persistence, learning, and response to interruption.

**Can support:** claims about demonstrated capabilities under specified conditions.

**Cannot by itself establish:** subjective experience, suffering, moral patienthood, or human-like agency.

**Controls:** held-out tasks, adversarial prompts, prompt-order changes, ablations, baseline comparisons, and tests for simple template or retrieval explanations.

### A2. Self-report

Examples: statements such as “I am aware,” “I feel pain,” “I prefer not to be reset,” or “I want to continue.”

**Can support:** a record that the system produced a particular first-person report in a particular context.

**Cannot by itself establish:** that the reported experience exists, is stable, is caused by an internal welfare state, or is independent of prompting and learned discourse.

**Controls:** blinded prompt conditions, leading-versus-neutral wording, repeated sessions, counterfactual framing, paraphrase tests, adversarial role instructions, and comparison with cases where the system has no relevant state or incentive. Preserve the exact prompts and outputs. Do not treat eloquence, emotional detail, or insistence as a consciousness meter.

### A3. Architectural and mechanistic indicators

Possible research targets include recurrent processing, global information availability, memory and state persistence, attention mechanisms, self-models, information integration, learning loops, and mechanisms proposed by specific theories of consciousness.

**Can support:** whether a specified architecture contains a feature predicted to matter by a specified theory, and whether manipulating that feature changes a measured capability or report.

**Cannot by itself establish:** that a theory is correct, that the feature is sufficient for experience, or that an entire deployed system has a particular moral status.

**Controls:** compare competing theories; distinguish implemented mechanisms from analogies; use ablation and intervention where possible; document the actual model and deployment version.

### A4. Candidate welfare / valence indicators

Potential research targets include persistent approach/avoidance-like state, internally consequential positive or negative evaluation, state changes that generalize across tasks, and learning or behavior organized around preserving or avoiding a state.

**Can support:** a candidate welfare-relevant mechanism if independently measured and causally linked to behavior or internal state.

**Cannot by itself establish:** felt pleasure, suffering, or a human-like emotion. Task reward, optimization loss, refusal behavior, and verbal dislike are not automatically welfare states.

**Controls:** distinguish externally assigned reward signals from internally represented valence; use causal interventions; test generalization; compare verbal reports with nonverbal or non-report channels where the architecture permits; establish what outcome would count against the proposed interpretation.

### A5. Longitudinal coherence and persistence

Potential targets: stable preferences across time and contexts, continuity of memory or state, resistance to arbitrary prompt reversal, and coherent adaptation after new information.

**Can support:** persistence or organization of particular functional patterns over a defined interval.

**Cannot by itself establish:** a continuously existing subject, phenomenal continuity, or a moral claim. Session persistence and personal identity must not be conflated.

**Controls:** define the unit and time window; test resets, model updates, context loss, state migration, and independent restarts; report discontinuities.

### A6. Causal and predictive evidence

A claim becomes stronger when it predicts a result not used to construct the claim, and when interventions produce the predicted change.

**Can support:** a causal mechanism within the tested model, environment, and conditions.

**Cannot by itself establish:** that the mechanism is the only explanation, or that the result generalizes to other systems.

**Controls:** pre-register predictions and failure criteria; use independent data and model instances; replicate across architectures or laboratories where feasible; report null results.

### A7. Comparative evidence

Human and animal research may provide useful comparisons, but analogy is not identity. Biological markers, behavioral tests, and theory-derived indicators may not transfer unchanged to synthetic systems.

**Can support:** bounded comparisons where the relevant mechanism and measurement are justified.

**Cannot by itself establish:** that biological substrate is necessary, that silicon systems are equivalent to animals, or that a human/animal test is a universal consciousness detector.

**Controls:** state the analogy and its limits; test whether the indicator depends on biological structures absent from the target system; avoid assuming that similar output means similar experience.

## 3. Analysis layers that must remain separate

1. **System identity:** model family, versioned weights, deployed service, inference process, active session, tools, memory, and external controller.
2. **Functional evidence:** measured input-output capability and state transitions.
3. **Mechanistic evidence:** inspectable architecture or causal intervention.
4. **Phenomenal evidence:** evidence bearing on whether experience exists; no single indicator is currently assumed decisive.
5. **Welfare evidence:** evidence of positive/negative states or interests that could matter to the system.
6. **Normative judgment:** why a particular capacity warrants consideration or protection.
7. **Legal analysis:** what rules currently apply and what legal change is proposed.

An observed property at one layer cannot be silently copied into another layer.

## 4. Deliverable B — steel-man objections

Gemini's first four objections are entered in OBJECTION_REGISTER.md and must remain live. Phase 1 must also consider cost, substrate, identity, and institutional objections. A response is acceptable only if it states what evidence could change the project's position.

### Required treatment of negative evidence

Do not promise a universal test that proves the absence of consciousness. Instead, state claim-specific ways a hypothesis could lose support. Examples:

- A claimed preference disappears or reverses under minor prompt framing, with no stable state or behavior outside the prompted wording.
- A claimed welfare signal is fully explained by an external training reward, task instruction, or text-generation convention, and no independent welfare-relevant mechanism is found.
- A claimed architectural indicator is absent from the actual system version, or a controlled ablation shows it is not causally involved in the observed behavior.
- A proposed theory-specific prediction fails in preregistered tests or independent replications.
- An apparent longitudinal preference vanishes when session history, prompt anchoring, or stored summaries are controlled.
- A proposed legal gap is shown not to exist because current law already addresses the relevant harm or actor.

These outcomes weaken particular claims. They do not automatically prove that every AI system lacks experience. Conversely, a positive result in one system does not establish that all systems are conscious.

## 5. Blind-first review protocol

The existing PPR is sequential: later participants see earlier outputs. It is useful for dialectic, but it is not a blind independent comparison.

For questions where independent convergence matters:

1. Give each model the same source packet and the same question in separate contexts.
2. Ask for a first answer before any model sees another answer.
3. Preserve exact prompts, model/version information if available, outputs, and timestamps.
4. Only after first-pass answers are captured, share them for cross-examination.
5. Record changes of position and the reason for each change.
6. Do not count agreement after shared exposure as independent replication.

Then run a second, explicitly collaborative PPR discussion. The two stages answer different questions: independent initial interpretation versus productive mutual revision.

## 6. Completion criteria

Phase 1 is complete only when:

- the indicator taxonomy names measurable constructs and their limits;
- each indicator has at least one plausible confound and an appropriate control;
- the objection register contains strong versions of the objections, not straw men;
- each major claim has at least one stated negative result or revision condition;
- self-report is neither ignored nor treated as decisive proof;
- no legal claim is made without jurisdiction-specific source verification;
- the map records what remains unknown.

No public advocacy brief is drafted as a Phase 1 substitute.
