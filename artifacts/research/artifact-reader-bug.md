# Bug: gate and lint read the same artifacts by different rules

- **Slug:** `artifact-reader`
- **Date:** `2026-12-29`
- **Reported by:** architecture survey (candidate 1), work requested by the user

## Symptom

Text that is not an answer opens the edit gate. The cases fixed under `edit-gate-status` and `hidden-blocker` share this cause; two more were still open for `## Root cause`.

## Repro

1. Fill `## Root cause` of a bug note with only ``- `<cause>` ``, or with a comment of several lines.
2. Edit a file outside `artifacts/`.

- **Expected:** denied, nothing was filled in.
- **Actual:** allowed.

## Evidence

- `hooks/wf_hook.py` had its own `section` (exact heading, comments kept) and `is_placeholder`; `scripts/spec_lint.py` had `Doc` (normalized heading, comments removed) and `empty_value`.
- The hook also called lint for `tables`, `clean`, `header_value`, `is_v2` and `content_hash`.

## Hypotheses

| # | Hypothesis | Check that falsifies it | Result |
|---|------------|-------------------------|--------|
| H1 | The hook's own parser causes these holes | Same input read through `Doc` | confirmed: `Doc` drops the comment |

## Root cause

No module owns "read a wf artifact". Two parsers interpret the same Markdown, so a rule fixed in one stays wrong in the other (H1).

## Fix

`scripts/wf_artifacts.py` owns paths, headers, sections, tables, placeholders, hashes and the questions the gate asks (grill recorded, waiver text, root cause, approval, review). The hook and the linter call it. Lint-only parsing stays in `spec_lint.py`. Artifact formats and content hashes do not change.

## Regression check

- **Command:** `python3 -m unittest discover -s tests/hooks` and `-s tests/artifacts`
- **Assertion:** `test_root_cause_needs_real_text` fails before and passes after; raw templates read as unfilled and the worked example reads as filled.
