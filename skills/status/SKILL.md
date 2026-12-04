---
name: status
description: >-
  Show the current task (slug, phase table, next action, latest handoff), switch to another slug,
  or close the current one. Use at the start of a session or when the user asks where work stands.
argument-hint: "[<slug> | done]"
disable-model-invocation: true
---

# /wf:status

State lives in `artifacts/.wf/current` (one line: the slug). Argument: `$ARGUMENTS`.

## No argument — show

1. Read `artifacts/.wf/current`. If missing or empty, list slugs that have `artifacts/reviews/*-run-log.md`, newest first, with each one's first non-done phase. Say there is no current task and stop.
2. For the current slug print:
   - the **Status** table from `artifacts/reviews/<slug>-run-log.md`
   - the next action: the first phase that is not `done`, `skipped`, or `waived`, and the skill that runs it
   - gate state: research Q&A or waiver present? SPEC `**Status:**`? bug note `## Root cause` filled? For a v2 SPEC also run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only spec,design`, and for standard/full: DESIGN `**Status:**`, and whether `artifacts/reviews/<slug>-spec-review.md` exists with no open blocker (stale hashes show up as an edit-gate deny)
   - the newest `artifacts/handoffs/<slug>*.md`, if any, with its `## Next concrete action` section
   - `git status --short` count outside `artifacts/`, and whether `artifacts/reviews/<slug>-verify.md` exists
3. Do not start the next phase. Ask whether to continue it.

## `<slug>` — switch

1. Check that some artifact for `<slug>` exists under `artifacts/`. If none, say so and suggest `/wf:feature` or `/wf:bug`.
2. Write `<slug>` as the only line of `artifacts/.wf/current`.
3. Show status as above.

## `done` — close

1. Show status. If verify is missing for code changes, say so and ask before closing.
2. Delete `artifacts/.wf/current`. Append a `run-log` entry: phase `close`, outcome "current task cleared".
