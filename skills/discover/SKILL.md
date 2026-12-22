---
name: discover
description: >-
  Grill the user about intent/design before coding; produce research notes and a SPEC.
  Use for any new feature, product idea, or non-trivial behavior change.
---

# Discover (grill → SPEC)

Misalignment is the #1 failure mode. Interview until every required area is covered with the user's own answers, have the interview reviewed, then write the SPEC.

## Entry

1. Append a row via **`run-log`** (`Entry command:` `/wf:feature` or `/wf:greenfield` when that started the work).
2. Propose a kebab-case `<slug>` if missing.

## Rules

- Grill with `wf:grilling`: context scan first, open questions only for the problem and the pre-mortem, drill every answer to actor / number / failure, Recommended only with a technical basis.
- Record **every** answer in the **Q&A log** of `artifacts/research/<slug>.md` (Area, User, A) the same turn.
- Do **not** write production code.
- When terms sprawl, invoke `domain-modeling`.
- If the uncertainty is design-shaped, offer `/wf:prototype` before locking SPEC.
- If chat already resolved everything, prefer `to-spec` (it still needs a lint-clean research or a waiver).

## Waiver (only path to skip grilling)

User must say explicitly, e.g. `skip grill: use assumptions in research` **and** list what may be assumed.

Then in research file:

```markdown
## Waiver

- **User text:** skip grill: <exactly what the user typed>
- **Assumptions accepted:** …
- **Recorded in run log:** yes
```

The gate compares **User text** with what the hook logged from the user's prompt, character for character. A typed waiver skips coverage, the pre-mortem, the interview review and deferred-area rows.

Log the waiver in **`run-log`**. Silent assumption-filling is **forbidden**.

## Areas and profile

| Area | Covers |
|------|--------|
| problem | who is blocked, what they do now, success metric with a number |
| roles | who may do what (permissions matrix) |
| flows | main, alternate and error flows |
| rules | business rules with numbers (limits, expiry, formulas, eligibility) |
| data | entities, fields shown or checked, lifecycle states |
| screens | screens with empty / error / loading states; notifications |
| edge | duplicates, concurrency, limits, dependency down, unauthorized |
| nfr | performance, security/privacy, accessibility thresholds that apply |
| scope | in / out of scope with MoSCoW priority |
| constraints | stack, time, compatibility, verification approach |
| premortem | why this fails or is unused 3 months later (standard/full) |

Required: `lite` = problem, flows, rules, edge, scope, constraints (6). `standard` / `full` = the first 10, plus an answered `premortem` Q.

| Profile | When | DESIGN | Reviewers |
|---------|------|--------|-----------|
| `lite` | one route, one rule or one behavior; no new entity, no new screen | none | lint only |
| `standard` | one feature (default) | required | interview reviewer + artifact review |
| `full` | a product, an epic, or a new sensitive surface | required, with STRIDE | interview reviewer + artifact review |

## Steps

1. **Context scan.** Copy `${CLAUDE_PLUGIN_ROOT}/templates/RESEARCH.md` to `artifacts/research/<slug>.md` with `- **Interview:** v2`, `- **Mode:** discover` and the profile you propose; write the reason under `## Profile`. Fill `## Known from context` (facts with `path:line`) before the first question.
2. **Problem** — open question 1 of 2, with an example answer.
3. **Areas.** Ask the remaining required areas with `wf:grilling`; offer the "which areas do NOT apply?" question when several may not apply. Drill each answer (≤ 3 levels, stop on "đủ").
4. **Progress line.** End every turn that asked an interview question with one line:
   `coverage <done>/<required> — còn: <areas>, premortem, I<n>`
   `<done>` counts required areas only (`/6` lite, `/10` standard/full). After `còn:` list the uncovered areas, then (standard/full) `premortem` while it is unanswered, then open interview gaps by id. A turn that only drills keeps the count; a turn that asks nothing (an aside) has no progress line.
5. **Pre-mortem** (standard/full) — open question 2 of 2: "3 months after release this failed or nobody uses it — why?" Drill each cause the user names as its own Q tagged `premortem`. If the user does not know, ask one option question whose causes you build from their earlier `rules` and `edge` answers; do not close the interview while no cause is recorded.
6. **Lint the research:** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only research`. Ask more until only the interview-review finding is left (standard/full) or it prints `spec-lint: ok` (lite).
7. **Interview review** (standard/full, once per task). Run the `wf:interview-reviewer` agent with the slug, the repo root and `${CLAUDE_PLUGIN_ROOT}/skills/review-spec/rubrics/interview.md`. Write `artifacts/reviews/<slug>-interview-review.md` from `${CLAUDE_PLUGIN_ROOT}/templates/INTERVIEW-REVIEW.md`: `Last Q at review`, the gaps table, and the reviewer's reply verbatim under `## Reviewer output`. Close each gap by asking its question as a new Q (write it in `Closed by`), or the user types `accept finding: I<n> <reason>`. Never set a gap `accepted` yourself; do not run the reviewer again.
8. **Closing summary** — only when lint is clean. One table: the profile with its reason, then area → decision → Q-ids. Start it with `Interview: v2` (or `Interview: old — old gate` when the research has no `- **Interview:** v2` line). Wait for the user to confirm or correct; a correction becomes a new Q before any SPEC write.
9. **SPEC.** Write `artifacts/specs/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md` (v2) with `- **Interview:** v2` and the same profile as the research. Keep ids (`UC1`, `FR1`, `AC-FR1.1`, `BR1`, `NFR1`, `SCR1`, `EC1`); every FR's **Source** is a Q-id. For each area the user deferred, add an Open questions row `| <question> (area: <key>) | yes | <owner> |`; remove it once a later Q answers the area. Depth to aim for: `${CLAUDE_PLUGIN_ROOT}/templates/examples/specs/team-invites.md`.
10. Run-log entries for discover start, interview review and SPEC ready. The summary entry records the Q count, how many branches stopped on "đủ" and how many at 3 levels, and the interview-review gap count.

## Before asking approval

1. Lint: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only research,spec` until `spec-lint: ok`.
2. `standard` / `full`: load `wf:artifact-review` with scope `spec` (independent `wf:requirements-reviewer`, fixes, questions back to the user, hashes). `lite`: lint only.
3. Resolve open questions (or a user-typed waiver), then ask the user to approve the SPEC. The approval request names the interview version: `Interview: v2`, or `Interview: old — old gate` when the research has no `- **Interview:** v2` line. On approval set `**Status:** approved` and fill **Approval**; next `lock-scope`.

## Optional

If the source is an authorized app/binary/website, run `evidence-research` first and cite findings in the research file.
