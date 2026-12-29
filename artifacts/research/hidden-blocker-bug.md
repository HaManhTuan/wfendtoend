# Bug: the edit gate misses an open blocker

- **Slug:** `hidden-blocker`
- **Date:** `2026-12-29`
- **Reported by:** architecture survey (finding D3), fix requested by the user

## Symptom

An artifact review with an open blocker opens the edit gate when the blocker is not in the first table under a heading spelled exactly `## Findings`.

## Repro

1. Take a standard task that passes the gate.
2. In its `-spec-review.md`, add an open blocker under `## Findings (round 2)`, or in a second table under `## Findings`, or after a blank line inside the table.
3. Edit a file outside `artifacts/`.

- **Expected:** the edit is denied and the blocker is named.
- **Actual:** the edit is allowed.

## Evidence

- `hooks/wf_hook.py`, `section`: matches the heading text exactly and returns "" otherwise.
- `hooks/wf_hook.py`, `table_rows`: reads `found[0]` only and returns `[]` when there is no table.
- `v2_problems` loops over those rows, so "nothing found" and "no findings" give the same result.

## Hypotheses

| # | Hypothesis | Check that falsifies it | Result |
|---|------------|-------------------------|--------|
| H1 | Findings the parser cannot locate are treated as no findings | Each layout in Repro; the gate must deny | confirmed by the failing tests |

## Root cause

The gate looks for findings in one exact place and treats an empty result as a clean review. A findings table that is missing, moved, repeated or broken therefore fails open (H1).

## Fix

`review_findings` reads every findings table in the file, whatever its heading. A review with no findings table, or with a finding row outside a table, is reported as unreadable and keeps the gate closed. `accept finding:` uses the same function, so a blocker the gate reports can also be accepted.

## Regression check

- **Command:** `python3 -m unittest discover -s tests/hooks`
- **Assertion:** the `test_hidden_blocker_*` and `test_review_without_findings_table_denies` tests fail before the fix and pass after.
