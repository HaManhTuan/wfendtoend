---
name: review-spec
description: >-
  Re-review the current task's SPEC, DESIGN and PLAN/TICKETS on demand: lint, then independent
  rubric-bound reviewer agents in parallel, then the spec review file the edit gate reads. Use after
  editing an approved artifact, when the gate says the review is missing or stale, or for a second opinion.
argument-hint: "[spec|design|plan|all] [slug]"
disable-model-invocation: true
---

# /wf:review-spec

1. Slug: from the arguments, else the only line of `artifacts/.wf/current`. None → ask the user which task.
2. Scope: `spec`, `design`, `plan` or `all` from the arguments; default `all` (every kind that exists for the slug).
3. Load `wf:run-log`: append an entry with **Entry command:** `/wf:review-spec <scope>`.
4. Load `wf:artifact-review` and follow it for that slug and scope.
5. If an artifact changed because of a finding and it was already approved, its scope changed: add a row to the SPEC **Amendments** (or tell the user the DESIGN changed) and ask for approval again before code continues.

Profile `lite` runs lint only; say so.

The rubrics the reviewers apply live in `${CLAUDE_PLUGIN_ROOT}/skills/review-spec/rubrics/` (`requirements.md`, `design.md`, `plan.md`).
