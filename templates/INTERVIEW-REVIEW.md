# Interview review: `<feature name>`

- **Slug:** `<slug>`
- **Research:** `artifacts/research/<slug>.md`
- **Last Q at review:** Q`<n>`
- **Date:** `<YYYY-MM-DD>`

<!--
Written by the main agent from the `interview-reviewer` agent's reply. The reviewer runs once per task.
Lint rules (spec_lint.py, rule `interview-review`), for standard/full discover research without a typed waiver:
- `Last Q at review` is the last Q in the research when the reviewer ran; it equals the `Last Q read: Q<n>` line in
  `## Reviewer output`.
- Every gap is `closed`, or `accepted` by the user. A gap is closed only by a new Q, numbered after `Last Q at review`,
  that exists in the research Q&A log. Write that Q-id in `Closed by`.
- `accepted` counts only when the user typed `accept finding: I<n> <reason>` (the hook logs it, bound to the gap's
  Area and Gap text). Never set `accepted` yourself, and never reword Area or Gap after the user accepted it.
- Every `I<n>` in `## Reviewer output` has a row in `## Gaps`.
-->

## Gaps

| ID | Rule | Area | Gap | Evidence | Suggested question | Closed by | Status |
|----|------|------|-----|----------|--------------------|-----------|--------|
| I1 | `<IV-…>` | `<area>` | `<what is missing>` | `<Q-id or quote>` | `<question to ask the user>` | `<Q-id>` | open |

## Accepted gaps

| ID | User text |
|----|-----------|

## Reviewer output

<!-- The reviewer's reply, verbatim: the `Last Q read: Q<n>` line, then its `### Gaps` table or `No interview gaps.` -->
