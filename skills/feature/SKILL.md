---
name: feature
description: >-
  Run the feature pipeline: discover (grill) → SPEC → scope → design → plan → risks → tickets → implement →
  review → verify → ship. Use when the user wants a new feature or a behavior change.
argument-hint: "[what to build]"
disable-model-invocation: true
---

# /wf:feature

This slash is the audit-trail entry point. Load each named skill with the Skill tool as `wf:<name>` when you reach its step. Do not paraphrase a skill from memory.

0. If the repo has no `artifacts/` directory, stop and ask the user to run `/wf:setup` first (it turns the gates on and git-ignores `artifacts/.wf/`).
1. Read `GLOSSARY.md` and any artifact for a matching slug under `artifacts/`.
2. Pick a kebab-case `<slug>` (propose one if none). Write it as the only line of `artifacts/.wf/current`.
3. Load `wf:run-log`: create or append `artifacts/reviews/<slug>-run-log.md` with **Entry command:** `/wf:feature`.
4. Load `wf:discover`: grill → pick the profile (lite / standard / full) → `artifacts/research/<slug>.md` (Q&A log) → `artifacts/specs/<slug>.md` (SPEC v2) → lint → `wf:artifact-review` (standard/full). Do not skip grilling unless the user typed `skip grill: …`.
5. After the user approves the SPEC, set its `**Status:** approved`. Then load in order, logging each: `wf:lock-scope` → `wf:write-design` (standard/full; lint, review, approval) → `wf:write-plan` → `wf:risk-assess` → `wf:to-tickets` (lint, review, approval of plan + tickets).
6. On the user's go-ahead: `wf:implement` (or `wf:implement-spec` for a multi-ticket SPEC), which uses `wf:tdd` and `wf:tidy-refactor`; then `wf:dual-review` → `wf:verify`.
7. Commit or PR only if asked: `wf:ship`. Ship does not release.
8. Suggest `/wf:release` only when an audience should receive the build. Offer `/wf:retro`, and ask whether the success metric moved.

The edit gate blocks code edits until the SPEC is approved and lint-clean — for standard/full also the DESIGN, and a current spec review with no open blocker. `/wf:review-spec` re-runs the review on demand. If an edit is denied, finish the missing artifact; do not work around the gate with shell writes.
