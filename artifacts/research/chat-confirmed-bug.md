# Bug: the gate rejects "Confirmed from chat"

- **Slug:** `chat-confirmed`
- **Date:** `2026-12-29`
- **Reported by:** architecture survey (finding D4), fix requested by the user

## Symptom

A task that went through `to-spec` is denied by the edit gate although it followed the skill.

## Repro

1. Write research with a `## Confirmed from chat` section that lists facts, and no Q&A log.
2. Approve the SPEC and edit a file outside `artifacts/`.

- **Expected:** allowed: `discover` accepts "a Q&A or a Confirmed from chat section with bullet facts".
- **Actual:** denied for a missing Q&A log.

## Evidence

- `skills/discover/SKILL.md` and `skills/to-spec/SKILL.md` name the section; `State.qa_answered` in `hooks/wf_hook.py` reads only `Q&A log`.
- `to-spec` never says to write the section to the research file.
- Until `edit-gate-status` was fixed, an untouched RESEARCH template passed as answered and hid this.

## Hypotheses

| # | Hypothesis | Check that falsifies it | Result |
|---|------------|-------------------------|--------|
| H1 | The gate does not know the section | Filled section + approved SPEC; the gate must allow | confirmed by the failing test |

## Root cause

The skills define two records of a grill, a Q&A log and "Confirmed from chat". The gate implements only the first (H1).

## Fix

The gate accepts `## Confirmed from chat` when it has a filled bullet. An empty or placeholder section does not count. `to-spec` says to write it. SPEC approval is still required.

## Regression check

- **Command:** `python3 -m unittest discover -s tests/hooks`
- **Assertion:** `test_confirmed_from_chat_counts` fails before the fix and passes after.
