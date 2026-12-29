# Bug: a draft SPEC opens the edit gate

- **Slug:** `edit-gate-status`
- **Date:** `2026-12-29`
- **Reported by:** architecture survey (`improve-codebase-architecture`), fix requested by the user

## Symptom

A SPEC whose header says `- **Status:** draft` opens the edit gate when the text `**Status:** approved` appears anywhere else in the file, for example in a sentence about the approval step.

A second hole with the same cause: an untouched `templates/RESEARCH.md` counts as an answered Q&A log.

## Repro

1. Set a current task whose research has an answered Q&A log and whose SPEC header is `- **Status:** draft`.
2. Add the line `Later we set **Status:** approved` to the SPEC body.
3. Edit a file outside `artifacts/`.

- **Expected:** the edit is denied: the SPEC is a draft.
- **Actual:** the edit is allowed. Reproduced with a v1 SPEC and with the v2 worked example.

## Evidence

- `hooks/wf_hook.py`, `State.spec_approved`: `re.search(r"\*\*Status:\*\*\s*`?approved", <whole file>)`, not anchored to a line or to the header.
- `hooks/wf_hook.py`, `v2_problems`: the same unanchored search decides whether the DESIGN is approved.
- `scripts/spec_lint.py`, `header_value`: reads the first `- **Status:**` line, so lint sees `draft`, which is a legal value, and reports nothing.

- `State.qa_answered`: ``\*\*A:\*\*`` also matches inside a code span, so it matches the template's own instruction sentence ("Keep every answer on an `**A:**` line").

## Hypotheses

| # | Hypothesis | Check that falsifies it | Result |
|---|------------|-------------------------|--------|
| H1 | The gate searches the whole file, not the header | Draft header + the phrase in prose; the gate must deny | confirmed: the gate allowed the edit |
| H2 | The Q&A search has the same flaw | Raw RESEARCH template + approved SPEC; the gate must deny | confirmed: the gate allowed the edit |

## Root cause

Approval has two definitions. The linter reads the header line; the hook searches the whole document for the phrase. Any mention of `**Status:** approved` in the body therefore counts as approval (H1). The Q&A search likewise counts text that only quotes the format (H2).

## Fix

One definition, `is_approved(text)` in `scripts/spec_lint.py`: only the first Status line before the first `## ` heading counts, HTML comments excluded. The hook uses it for SPEC and DESIGN. The Q&A search skips a backticked `**A:**`, as the waiver search already does.

## Regression check

- **Command:** `python3 -m unittest discover -s tests/hooks`
- **Assertion:** `test_status_in_body_is_not_approval` (v1 SPEC, v2 SPEC, DESIGN) and `test_untouched_research_template_is_not_answered` fail before the fix and pass after.
