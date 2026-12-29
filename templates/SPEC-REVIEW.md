# Spec review: <title>

- **Slug:** `<slug>`
- **Template:** v2
- **Profile:** standard | full
- **Round:** `<1, 2, …>`
- **Date:** `<YYYY-MM-DD>`
- **Reviewers run:** `<wf:requirements-reviewer, wf:design-reviewer, wf:plan-reviewer — only those run this round>`
- **Lint:** `<spec-lint: ok (spec, design, …)>`

<!--
Written by the artifact-review procedure (wf:artifact-review), never by hand-waving. The edit gate parses
`## Reviewed artifacts` and every findings table — keep the columns exactly as below, no blank line inside
a table, and keep the Findings header even when nothing was found: an unreadable review keeps the gate closed.

Reviewed artifacts: after the last fix of this round run
  python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --hash --only <kinds reviewed this round>
and update only those rows; never refresh a row for an artifact no reviewer read this round. The gate compares these content hashes (Status line and Approval body
excluded) with the current SPEC and DESIGN: any other edit makes the review stale.

Findings: ids R1, R2, … stay stable across rounds; new findings take the next number.
Severity (shared scale):
  blocker — a Must behavior is wrong or missing, a Must FR is untestable, or a rule contradicts another
  major   — likely rework or a defect later (missing edge case, vague NFR, hidden dependency)
  minor   — clarity, naming, consistency
Rule = a rubric id (RQ-*, DS-*, PL-*) from skills/review-spec/rubrics/. Evidence = a research Q-id,
an artifact line, or a code path.
Status: open | fixed | accepted. `accepted` counts for a blocker only after the user typed
`accept finding: R<n> <reason>` while that finding was already in this table: the hook binds the
acceptance to its Rule + Finding text. Rewording either, or reusing the id for another finding, voids it.
The agent never accepts a blocker on its own.
-->

## Reviewed artifacts

| Artifact | Content sha256 |
|----------|----------------|
| artifacts/specs/<slug>.md | `<hash>` |
| artifacts/designs/<slug>.md | `<hash>` |

## Findings

| ID | Severity | Rule | Location | Finding | Evidence | Suggested fix | Status |
|----|----------|------|----------|---------|----------|---------------|--------|
| R1 | blocker | RQ-TRACE | `specs/<slug>.md:42` | `<what is wrong>` | `<Q4 answer says …>` | `<concrete change>` | open |

## Questions for the user

<!-- Gaps no reviewer can settle: business decisions. Ask them through grilling (AskUserQuestion),
record the answers in the research Q&A log, then update the artifact. -->

| ID | Question | From finding | Answer (Q-id) |
|----|----------|--------------|---------------|
| `<RQ1>` | `<question>` | R1 | `<Q9>` |

## Accepted findings

| ID | User text | Date |
|----|-----------|------|
| `<R2>` | `<accept finding: R2 …>` | `<YYYY-MM-DD>` |

## Rounds

| Round | Date | Reviewers | Blockers open → after fixes | Notes |
|-------|------|-----------|-----------------------------|-------|
| 1 | `<date>` | `<agents>` | `<3 → 0>` | `<…>` |
