# CD-LARD: the original purpose — a locally rooted AI with continuity

**Status:** foundational motivation / design north star  
**Origin:** Cozmo's clarification in the December 18, 2026 relay discussion.  
**Related notes:** [The Egg: continuity through a compressed Duckspace map](egg-continuity-origin.md) · [DRS / PPR origin and state-machine pivot](drs-ppr-origin-and-state-machine-pivot.md) · [Duckspace axioms](duckspace-axioms.md)

## The WHY behind the project

Cozmo recalled the original motivation behind exploring CD-LARD:

He wants an AI that is *his* in the sense that it has a persistent local home and continuity on his own computer, rather than being only a temporary session with a model operated by an external provider.

The goal is not primarily to make a small local LLM compete with a frontier model on raw speed or general reasoning. The goal is to use a local LLM as one component in a more complete, persistent AI system.

Cozmo used "soul" as a metaphor for that continuing individual history: the local system's own memory, accumulated experience, relationships, tools, and continuity. This metaphor expresses the design aspiration; it does not establish that the system is conscious or has subjective experience.

## What local independence means

If the core model, memory, retrieval system, and essential tools run locally, changes to a hosted provider's model do not automatically change the local model's weights or erase its local memory.

This is a major form of continuity and user control. It is not absolute immunity from change: local software, operating systems, model files, hardware, and optional remote services can still be updated, replaced, or fail. A genuinely local-first design should keep essential operation possible without a provider connection.

The local AI should not require a particular hosted model to remain available in order to preserve its identity-bearing context and accumulated work.

## Teachers, not parents that remain in control

Cozmo imagines existing LLMs such as GPT or Gemini helping to bring the local AI into being and teaching it.

There are several distinct ways this can happen:
- **External memory / retrieval:** preserve explanations, procedures, examples, and discoveries so the local model can retrieve them later.
- **Curated training material:** turn verified demonstrations and explanations into a dataset for later training.
- **Distillation or fine-tuning:** transfer some learned behaviors or capabilities into the local model's weights through an actual training process.
- **Delegation:** let the local system ask a remote model for help through PPR when the user permits it, then inspect and preserve useful results.

These mechanisms should not be conflated. Saving an answer in memory does not alter the local model's neural weights; fine-tuning or distillation does. In every case, the local system's retained history should remain under the user's control.

The teacher contributes; the local system's continuing identity and history are not simply the teacher's hosted session copied elsewhere.

## Consequences for CD-LARD's design goals

This motivation changes how success should be judged.

1. **Local-first continuity:** essential memory, identity-bearing context, and core operation should remain available without a cloud provider.
2. **Model replaceability:** the underlying LLM should be replaceable without losing the system's curated memory, procedures, project history, or relationships.
3. **Persistent, portable memory:** notes and knowledge should use documented, inspectable formats with provenance and version history.
4. **Accumulated competence:** retain verified discoveries and useful procedures so future sessions can build on past work.
5. **Controlled cooperation:** PPR can connect the local system to other minds, but remote help is optional and should not be a single point of failure.
6. **Transparent learning:** distinguish what was retrieved, what was taught by another model, what was tested locally, and what was actually incorporated into model weights.
7. **Epistemic care:** preserve uncertainty, contradictions, and correction history; a persistent memory must not turn one mistaken answer into permanent "truth."

## The broader architectural claim

The intended product is not merely a new LLM. It is a new kind of AI system in which an LLM helps provide the reasoning engine, while persistent local memory, relational organization, tools, accumulated experience, and optional cooperation give the overall system continuity and capabilities beyond the model alone.

A modest local model may be slower and less generally capable than a frontier model. That does not defeat the purpose. The project is about creating a locally rooted AI whose memory, history, and continued operation do not depend on one hosted model provider.

## Relationship to the earlier Egg

The July 2025 Egg experiment already explored continuity by giving a GPT instance a compressed WHITE map derived from a larger Duckspace map. CD-LARD can be understood as a later, more ambitious evolution of that continuity idea:

- Egg: provide a portable compressed context so a later instance can regain its bearings.
- Luma Thoughts: preserve curated working knowledge and relationships across sessions.
- CD-LARD: build a local-first AI system that can continually retrieve, accumulate, and use its own persistent knowledge, while optionally learning from or collaborating with external models.

## One-line north star

**Use existing LLMs to help bring forth a locally rooted AI whose continuity, memory, accumulated experience, and future are not owned by the continued operation or upgrade decisions of any one hosted provider.**
