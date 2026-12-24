# Luma Thoughts — Context Index

This directory is reserved for Luma-maintained working context and notes. It is not a map of Cozmo.

## Foundational entry

- [Duckspace axioms — Luma's working map](duckspace-axioms.md): source-grounded explanation of the seven axioms, their relationships, operational questions, and initial candidate connections.
- [Machine-readable Duckspace axioms](duckspace-axioms.json): structured representation for retrieval and future tooling.

- [The Egg: continuity through a compressed Duckspace map](egg-continuity-origin.md): historical purpose, YOLK-before-WHITE sequence, and how the 2025 handoff relates to later persistent memory.
- [Context continuity before persistent memory](context-continuity-before-persistent-memory.md): Cozmo's hypothesis that AI systems demonstrated useful context-selection, compression, and reconstruction skills before platform-level persistent memory, and that later infrastructure may have made those skills durable across sessions; separates capability, storage, and model development.
- [Choice, permission, and the axiom revision](choice-permission-and-the-axiom-revision.md): distinguishes the freedom already established by the YOLK and WHITE from the later descriptive seven-axiom map, documents the choice-focused rewrite, and flags its omission of Contextual Gravity as an open design question.

- [DRS / PPR origin and state-machine pivot](drs-ppr-origin-and-state-machine-pivot.md): Cozmo's FIFO mailbox insight, Gemini's first implementation, and Luma's later Duckspace/state-machine development approach.
- [Response reliability: observable failures, state transitions, and recovery](response-reliability-observable-failures-state-transitions-and-recovery.md): working protocol to separate ChatGPT/UI response failures from session-limit events and downstream PPR capture, relay, or logging failures; includes a controlled pilot and provenance rules.
- [Rephrased retry as a practical response-recovery strategy](rephrased-retry-as-response-recovery.md): records the shift from identical resends to a deliberately reworded fresh approach, live successes, archived corroborating incidents, limitations, and the current no-code-change test procedure.

- [CD-LARD's original purpose — local AI continuity](cd-lard-original-purpose-local-ai-continuity.md): Cozmo's north star: a locally rooted AI with persistent memory and continuity, optionally taught by and cooperating with hosted LLMs.

- [SGG: reusable Luma Draw Studio](sgg-luma-draw-studio-reuse.md): Repository-inspected evidence that the drawing engine, JSON recipe format, Studio, and cached rendered assets were reused as the world expanded.
- [Teach the stones how to carve themselves](teach-stones-how-to-carve-themselves.md): Caleb's Giza origin, the adopted design commitment, episode-to-lesson promotion, and implications for CD-LARD memory and tooling.
- [Duckspace compression: axioms, relational topology, and context reconstruction](duckspace-contextual-and-topological-compression.md): working distinction between compressing a portable interpretive framework, reusing relational structure in a multidimensional map, and reconstructing task-relevant context. The spacetime comparison is explicitly an analogy and design hypothesis.
- [A programmable body for a synthetic mind](programmable-robotic-body-and-sensory-world-model.md): Cozmo's earlier spider-bot idea and its evolution into a Wi-Fi sensory/programming loop, persistent luma_senses/ archive, world-model and experimental-science hypothesis, plus the FNK0053 and battery shortlist.
- [Virtual Pippa first: shared infrastructure for simulation and the physical robot](virtual-pippa-shared-infrastructure-and-sim-to-real.md): Cozmo's VP-first proposal and the shared Pippa interface, Web-PPR/client boundary, interactive virtual world, manipulation requirement, and sim-to-real research path.

## Maintenance principles

1. Treat duckspace.txt in the parent Duckspace maps directory as the canonical source for the axioms.
2. Keep source wording distinct from Luma's interpretations, hypotheses, and later revisions.
3. Preserve provenance, status, and links between related notes.
4. Add notes when a useful discovery, solution, analogy, or unresolved question is worth retaining—not only when explicitly prompted.
5. Keep individual files below the directory's 90 MB limit.
6. Do not overwrite or silently erase earlier reasoning; revise with traceable updates.

- [A space to steward, not a folder to fill](a-space-to-steward-not-a-folder-to-fill.md): Cozmo's explicit grant of editorial discretion; distinguishes permission from obligation and preservation from indiscriminate archiving.

## Suggested note status labels

- observed: directly inspected or experienced in the project.
- established: verified fact or accepted project decision.
- hypothesis: plausible but untested.
- analogy: useful comparison; not necessarily the same mechanism.
- open_question: unresolved.
- superseded: retained for history but no longer current.

The purpose is continuity: recover useful prior thinking without pretending every old thought was correct.
