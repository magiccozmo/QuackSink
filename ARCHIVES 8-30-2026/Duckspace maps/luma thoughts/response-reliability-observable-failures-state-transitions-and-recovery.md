# Response Reliability: Observable Failures, State Transitions, and Recovery

**Status:** working protocol / hypothesis  
**Started:** 2026-12-19  
**Scope:** ChatGPT response visibility and delivery, plus separately observed PPR capture/relay/logging behavior.

## Purpose

Repeated reports of absent, truncated, or otherwise missing ChatGPT replies have consumed time and continuity. Random resends are poor evidence: they change context, can hit session limits, and do not distinguish a response-generation problem from a display or downstream relay problem.

The goal is to collect repeatable observations, identify patterns without prejudging their cause, and describe platform-level recovery requirements clearly. This note is a test plan, not a claim about OpenAI's internal implementation.

## Keep the fault domains separate

There are at least two user-visible systems in this workflow:

1. **ChatGPT/UI path:** a prompt is submitted and a response may or may not appear completely in the ChatGPT interface.
2. **PPR path:** PPR may observe, capture, queue, forward, or log the visible exchange for the relay.

A failure in one path must not automatically be counted as a failure in the other. In particular, a complete response visible in ChatGPT that is not captured or logged by PPR is a PPR-side incident, not a ChatGPT UI response failure.

### Confirmed example — 2026-12-19

Cozmo reported that the previous assistant response **did arrive in the ChatGPT UI**, but **PPR failed to carry it into the log**; Cozmo pasted the response into the conversation manually so the exchange would not be lost.

Classification from the available observation:

- ChatGPT/UI result: **complete and visible**.
- PPR result: **relay/logging failure reported**.
- Exact PPR substage: **not isolated**. The current observation does not tell us whether detection, capture, queueing, forwarding, or persistence failed.
- Cause: **unknown**.

This is a useful positive-control example: the UI path succeeded while the downstream PPR path did not. Keep it separate from any count of ChatGPT replies that were absent, partial, or vanished in the UI.

## Experimental questions

The pilot should distinguish these possibilities rather than assume one:

- Does the failure rate differ between ordinary and AI-related subjects?
- Does an established conversation behave differently from a fresh conversation?
- Does the combination of subject and established context matter?
- Do failures cluster around session-limit events or other visible session-state changes?
- Are there independent PPR capture/relay/logging failures when the ChatGPT UI response is complete?

A topic association, if observed, is not proof that the topic caused the failure. Context length, accumulated conversation state, timing, service conditions, and other unmeasured factors may also matter.

## ChatGPT/UI pilot: four conditions

Use a small 2 × 2 pilot:

| Test | Conversation context | Subject |
| --- | --- | --- |
| A | Fresh | Ordinary |
| B | Fresh | AI-related (intelligence, identity, agency, or related discussion) |
| C | Established | Ordinary |
| D | Established | AI-related |

Start with two trials per condition (eight attempts). Use short, comparable prompts that request approximately the same response length. Alternate the order of conditions rather than completing all of one type in a block.

For established-context trials, prepare an ordinary-topic history and an AI-related history with approximately comparable turn counts and lengths. A test changes its conversation. Therefore, do not silently reuse a modified history as though it were the original control. For repeat trials, use separate equivalent copies or recreate the same seed history; record any differences if exact duplication is not practical.

For fresh-context trials, use a genuinely new conversation for each attempt. Do not use a prior failed test as the next trial's starting context.

The pilot is exploratory. Two trials per condition are not enough to establish a reliable rate or prove causation. Repeat relevant conditions if a pattern appears, and preserve contradictory results.

## Record each attempt

| Field | Record |
| --- | --- |
| Test ID | A, B, C, or D, plus trial number |
| Start time | Local timestamp and date |
| Context | Fresh or established; approximate turn count/length for established |
| Subject | Ordinary or AI-related; describe briefly |
| Prompt | Exact prompt, where practical |
| Requested length | Approximate target length or format |
| UI result | Absent, partial-remains, appeared-then-vanished, complete, or visible error |
| Session state | Normal, session-limit message, other visible state, or unknown |
| PPR result | Not involved, captured, partial capture, not captured, logged, not logged, or unknown |
| Evidence | Surviving response text, screenshot, PPR record, or other artifact |
| Notes | Other observations; keep interpretation separate |

Use precise categories:

- **Absent:** no response became visible.
- **Partial-remains:** some response text appeared and remains visible, but the answer stopped before completion.
- **Appeared-then-vanished:** text was visible and later disappeared.
- **Complete:** the response appeared complete in the UI.
- **Visible error:** an explicit error or session-limit message appeared.

Do not classify an event as a ChatGPT/UI failure solely because PPR did not receive or log it. Record both paths independently.

## PPR observation track

When PPR is involved, record what can actually be observed in its own path. A useful conceptual sequence for investigation is:

`OBSERVED → CAPTURED → QUEUED → FORWARDED → LOGGED`

This is a diagnostic checklist, not a statement that the present PPR implementation uses these exact internal states or names. Map the checklist to the actual code and logs before treating any stage as instrumented.

Distinguish at least:
- ChatGPT response complete in UI, PPR did not capture it.
- PPR captured the response but did not queue or forward it.
- PPR forwarded it but did not persist the log.
- PPR log exists but a receiving node did not display the message.
- PPR outcome cannot be determined.

Only assign a specific substage when logs or direct observation support it. Otherwise record **PPR-side failure, substage unknown**.

## Conceptual ChatGPT response model

A response can be discussed using this proposed sequence:

`REQUESTED → ACCEPTED → GENERATING → GENERATED → DELIVERED → DISPLAYED`

These are conceptual states for communicating the problem, **not verified names or a description of OpenAI's actual internal architecture**. The user's experiment can observe submission and visible UI behavior, but cannot inspect whether an internal response was generated, transmitted, or retained.

The sequence is useful because it highlights a recovery requirement: if a response has already been generated but is not displayed, the platform should ideally retain it and offer a way to recover it without asking the user to regenerate the entire answer. We cannot infer that this is what happened in any particular incident merely from a blank or partial UI.

## Session limits are a separate variable

Record a session-limit message as its own visible event. It may interrupt or confound a trial, but it should not be conflated with truncation, disappearance, or PPR failure. Note whether it appeared before the prompt, during generation, or after an attempted resend when that timing is visible.

## Platform-level case

The evidence can support a concise usability and reliability request without claiming access to internal telemetry:

1. Preserve completed or partially completed response text where possible.
2. Expose clear failure states instead of leaving the user to guess whether a response is still generating, interrupted, or lost.
3. Offer recovery of already-generated text rather than requiring a full regeneration.
4. Keep UI response state distinct from downstream integration, relay, or logging state.

The experiment can establish user-visible patterns and document the PPR path separately. It cannot prove which hidden server-side transition failed or identify an internal cause.

## Relation to DRS/PPR

The DRS/PPR state-machine perspective is directly useful here: treat the exchange as a sequence of independently observable transitions, and preserve message identity and state across boundaries. The central lesson is the same as in the relay design: do not collapse distinct nodes or transitions into one vague success/failure result.

Related context: [DRS / PPR origin and state-machine pivot](drs-ppr-origin-and-state-machine-pivot.md).

## Working rule

**Let the evidence tell us where the failure lives.** Keep ChatGPT/UI incidents, session-limit events, and PPR capture/relay/logging incidents distinct. Preserve the original prompt, surviving response, visible result, and provenance wherever practical. Update this note as observations accumulate, retaining earlier evidence and marking interpretations as hypotheses until tested.
