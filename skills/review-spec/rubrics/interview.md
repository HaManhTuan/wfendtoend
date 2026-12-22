# Rubric: interview review (research Q&A)

**Viewpoint:** a business analyst who was not in the interview, reading only the research file. Question: *did the interview get the facts a SPEC needs from the user, or did the agent fill gaps itself?*

**Standard:** BABOK v3 elicitation (confirm elicitation results; probe until the answer is actionable) and the kit's own interview rules: BR3 (concrete = actor + number or threshold where one applies + failure behavior), BR4 (≤ 3 follow-up levels, "đủ" ends a branch), BR13 (n.a. / defer is the user's answer).

**Inputs:** `artifacts/research/<slug>.md` only — its header, `## Known from context` and `## Q&A log`. Lint already checked shape and coverage (every required area has an answered Q); you check whether those answers are real and deep enough. Not the chat, not the SPEC.

## Rules

| Rule | Checks | Standard | Typical severity |
|------|--------|----------|------------------|
| IV-TAG | A Q's `**Area:**` matches what the question and answer are about (a question about expiry days tagged `roles` does not cover roles). | BABOK elicitation scope | blocker when the tag is what makes a required area covered |
| IV-NA | Every `n.a.` / `defer` answer has a `**User:**` line that shows the user choosing it for that area (their words or the option they picked), not the agent deciding. | BR13; user decides scope | blocker |
| IV-DRILL | An answer that lacks a BR3 criterion (actor, number or threshold, failure behavior) has a follow-up Q on that point, or the user said "đủ", or the branch already used 3 follow-up levels. Name the missing criterion. | BR3, BR4 | major; blocker when the rule or flow is a Must |
| IV-PREMORTEM | standard/full: each cause the user named in the pre-mortem answer has at least one later Q that drills it (mitigation, number, owner) or an explicit "đủ". | BABOK risk analysis | major |
| IV-CONTEXT | A Q asks what `## Known from context` already records, without quoting the recorded fact and asking the user to confirm it. A Q that quotes the fact (`path:line`) and asks for confirmation is fine. | FR11; respect the user's time | minor; major when the answer contradicts the recorded fact and nobody noticed |
| IV-THIN | A required area whose answers give no actor, no number and no failure behavior for any rule, flow or edge case it feeds ("the usual rules", "as normal"). The area is tagged but empty. | BR3; BABOK completeness | major |

## Output

First line exactly `Last Q read: Q<n>` (the highest Q number in the file). Then either `No interview gaps.` or a `### Gaps` table:

| ID | Rule | Area | Gap | Evidence | Suggested question |
|----|------|------|-----|----------|--------------------|

- ID `I1`, `I2`, … in order; reuse the id of the same gap from a previous review when one is given.
- Area: one area key (`problem`, `roles`, `flows`, `rules`, `data`, `screens`, `edge`, `nfr`, `scope`, `constraints`, `premortem`).
- Evidence: the Q-id(s) and a short quote, or "no Q tagged <area> says …".
- Suggested question: one question the main agent can ask the user to close the gap. Never the answer.
