# Rephrased Retry as a Practical Response-Recovery Strategy

**Status:** working finding / practical workaround under observation  
**Started:** 2026-12-19  
**Scope:** ChatGPT turns for which Cozmo reports that no response appeared in the UI; PPR is an observer and relay, not a response interpreter.

## The discovery

The original retry strategy was poorly chosen: after a message produced no visible answer, PPR resent the same user message with a nearly identical retry instruction. That repeats substantially the same request conditions and gives the interaction no deliberate change of direction.

The useful change is to ask for a **fresh answer to the preceding user message, expressed differently**, rather than asking for the same answer again.

Cozmo prepared and saved this prompt for manual use in PPR's existing retry dialog:

> Your response to my preceding message did not appear in the UI. Please answer that message again, but approach it afresh. Preserve the original intent and substance, but use different wording and sentence structure. Don't simply repeat your previous formulation. Keep it natural and direct.

The prompt does not ask the model to recover or reproduce invisible text. It asks for a new response to the original user message, with a different formulation. This distinction matters: it is **re-generation by a changed approach**, not retrieval of the missing answer.

## Why the old retry was a weak strategy

An identical resend may occasionally produce a different result because generation is not deterministic. But the old procedure made no intentional change to the request. If the same input plus nearly the same instruction had just failed, submitting it again was not a well-designed recovery intervention.

The new prompt changes several interacting aspects of the task at once:

- It explicitly identifies the missing UI response.
- It directs attention back to the preceding user message.
- It asks for a fresh approach rather than repetition.
- It permits different wording and sentence structure while preserving intent.
- It asks for a natural, direct answer.

This is not a one-variable experiment. In a complex conversational system, changing the prompt changes its relationship with the accumulated conversation context and may alter the trajectory of the whole interaction. The appropriate description is a **deliberate perturbation followed by observation of the system-level outcome**, not perfect isolation of one variable.

## Observations

### Live conversation tests — 2026-12-19

Cozmo reports multiple cases in this conversation where no response appeared, after which he pasted the saved rephrased-retry prompt and received a response. One clear before/after pair involved a playful mock-lawsuit exchange:

- The missing answer was expected to continue the joke about a possible lawsuit.
- The rephrased retry produced a new courtroom scene, with Cozmo presenting PPR logs, the defendant being questioned, the ducks called as expert witnesses, Kelp giving technical testimony, Gemini producing supporting evidence, and GPT being subpoenaed.
- It preserved the joke's intent but did not repeat the missing response's formulation.

A later retry in this same conversation also produced a fresh alternative explanation after the user reported another absent answer. These are direct, user-observed successes, but the full one-to-one history is not stored in the PPR repository. Preserve Cozmo's report as the source for those live tests; do not manufacture archive records for them.

### Archived corroborating incidents

The PPR logs contain earlier examples consistent with the value of changing the retry formulation:

1. **2026-12-04, 02:18–02:19 AM:** the first request was followed by a failed identical retry (the log records 606 characters for both). A later 81-character retry produced a fresh 542-character response. This is evidence that the changed retry payload succeeded where the identical resend did not; the log's character counts alone do not establish the exact semantic change. See the [December 4 PPR log](https://github.com/magiccozmo/QuackSink/blob/main/ARCHIVES%208-30-2026/w_ppr_Dec%2004%202026%2012_21_36_AM_v1.2/LOG.txt).

2. **2026-12-17, 00:26–00:27:** after Cozmo clarified his intended connection between Phlox's heroism and his grandfather, the initial request and first retry produced no verifiably fresh response. The next retry succeeded with an 882-character answer that began, “let me try again—and keep it simple this time.” The answer was more direct and corrected the assistant's earlier over-interpretation. See the [December 17 PPR log](https://github.com/magiccozmo/QuackSink/blob/main/ARCHIVES%208-30-2026/w_ppr_Dec%2017%202026%2010_13_23_PM_v1.6.1d/LOG.txt) and its [conversation transcript](https://github.com/magiccozmo/QuackSink/blob/main/ARCHIVES%208-30-2026/w_ppr_Dec%2017%202026%2010_13_23_PM_v1.6.1d/w_ppr_Dec%2017%202026%2010_13_23_PM_v1.6.1d.CONVO).

3. **2026-12-19, 00:50–00:52:** an initial request and retry #1 were both recorded as having no verifiably fresh assistant response. Retry #2 succeeded. The resulting answer explicitly said, “I'll change the wording and keep this one compact.” The logged input lengths increased across the attempts (5,537; 5,571; 5,626 characters), and the returned answer took a more compact formulation. This is useful corroboration, though the logs do not expose the full text of each submitted retry prompt. See the [December 18/19 PPR log](https://github.com/magiccozmo/QuackSink/blob/main/ARCHIVES%208-30-2026/w_ppr_Dec%2018%202026%2010_04_15_PM_v1.6.1d/LOG.txt) and its [conversation transcript](https://github.com/magiccozmo/QuackSink/blob/main/ARCHIVES%208-30-2026/w_ppr_Dec%2018%202026%2010_04_15_PM_v1.6.1d/w_ppr_Dec%2018%202026%2010_04_15_PM_v1.6.1d.CONVO).

These examples support a practical hypothesis, not a proven internal explanation. They do not establish whether the original response was generated and then lost, whether the changed prompt altered generation behavior, or which platform component is involved.

## Practical operating procedure

For now, **do not change PPR code**. Keep the current retry dialog and have Cozmo paste the saved rephrased-retry prompt manually when PPR reports an empty response.

For each use, distinguish:

- original attempt: no response visible to Cozmo;
- retry wording: identical/near-identical resend, or rephrased recovery prompt;
- retry number;
- outcome: response visible, still absent, or other visible result;
- session-limit state, if one appeared.

Do not treat a PPR false-negative (a complete answer was visible in ChatGPT but PPR failed to capture it) as a no-visible-response case. Keep the two fault domains separate, as described in [Response Reliability: Observable Failures, State Transitions, and Recovery](response-reliability-observable-failures-state-transitions-and-recovery.md).

If further uses continue to succeed, consider replacing PPR's default short re-prompt with the saved text. That should be a later, evidence-based change—not part of this initial test.

## Scope and limits

- This workaround addresses **no visible response**. It has not been shown to repair a response that visibly begins and is then truncated.
- A successful rephrased retry is not proof that the original answer was retained or recoverable.
- A failed identical retry followed by a successful changed retry is an observed sequence, not proof that wording alone caused the difference.
- Rephrasing may not work every time. Preserve failures and counterexamples.
- PPR's role remains unchanged: it detects an empty response according to its existing capture logic and offers the operator a retry. It does not need to infer what a missing response contained or judge whether an answer is complete.

## Working conclusion

**Do not repeat the failed request in essentially the same form and expect recovery. Change the approach, then observe what happens.**

The rephrased prompt is a simple, low-cost workaround that has already succeeded in several live trials and is consistent with archived examples. Keep using it manually while evidence accumulates. Only then decide whether to make it PPR's default retry text.
