# wf workflow (plugin `wf`) is active in this repo

This repo has `artifacts/`, so the `wf` delivery workflow and its gate hooks apply. Skills are namespaced: `/wf:<name>`.

## Entry slashes (the user types these)

| Situation | Slash |
|-----------|-------|
| New feature or behavior change | `/wf:feature` |
| New product | `/wf:greenfield` |
| Bug or regression | `/wf:bug` |
| Unsure where to start | `/wf:ask` |
| Where are we? Switch or close the current task | `/wf:status` |
| Re-review SPEC / DESIGN / PLAN (gate says review missing or stale) | `/wf:review-spec` |
| First time in this repo | `/wf:setup` |
| Old Cursor install of this kit | `/wf:migrate` |
| Epic, multi-session unknowns | `/wf:wayfinder` |
| Design probe | `/wf:prototype` |
| Architecture deepening survey | `/wf:architecture` |
| Issue inbox | `/wf:triage` |
| Context ending, switch agent | `/wf:handoff` |
| Put a verified build in front of an audience | `/wf:release` |
| Improve the harness after a session | `/wf:retro` |
| Teaching, not shipping | `/wf:teach` |

## Pipeline

`/wf:feature` → `discover` (grill to coverage, interview review for standard/full, SPEC v2) → `lock-scope` → `write-design` (standard/full) → `write-plan` → `risk-assess` → `to-tickets` → `implement` or `implement-spec` (with `tdd`, `tidy-refactor`) → `dual-review` → `verify` → `ship` (git) → `release` (audience) → `retro`.

Before each approval: `spec_lint.py` must pass, then (standard/full) `artifact-review` runs independent reviewer agents with rubrics.

Phase skills (`discover`, `lock-scope`, `write-design`, `write-plan`, `to-tickets`, `implement`, `ship`, …) and primitives (`run-log`, `grilling`, `artifact-review`, `tdd`, `verify`, `dual-review`, `diagnose`, …) are loaded with the Skill tool as `wf:<name>` when a step names them.

## Iron laws

1. No production code before discover + an approved SPEC, unless the user typed `skip grill: …` (then a Waiver section is still written) or `skip gate: …`.
2. No silent assumptions: research has a **Q&A log** (v2: every required area answered by the user, `**User:**` verbatim) or a **Waiver**. Drill answers to actor / number / failure; only the user marks an area `n.a.` or accepts a gap.
3. No "done / fixed / passing" without `verify` evidence: commands run, exit codes, acceptance table.
4. Ship is git. Release is the audience. A commit is not a release.
5. One vertical slice at a time; tidy only when green.
6. Glossary terms in `GLOSSARY.md`; coin or challenge a term → `domain-modeling`. Hard decisions → `docs/adr/NNNN-title.md`.
7. Durable state lives in `artifacts/` (`*.md` are committed), not only in chat. Read existing artifacts before asking the user to restate.
8. Every phase appends to `artifacts/reviews/<slug>-run-log.md` (`run-log`).
9. Parallel agents only in isolated git worktrees (`parallel-worktrees`); after a merge, integration verify.
10. `evidence-research` only on targets the user owns or is authorized to analyze.

## Current task

`artifacts/.wf/current` holds the current slug (one line). `/wf:feature`, `/wf:greenfield`, `/wf:bug` set it; `/wf:status done` clears it.

## Gates enforced by hooks

- **Edit gate (PreToolUse on Edit, Write, MultiEdit, NotebookEdit):** a file inside the repo but outside `artifacts/`, `docs/adr/`, `GLOSSARY.md` may be edited only when one holds: (a) the current slug has `artifacts/research/<slug>.md` with an answered Q&A (or a Waiver the user really typed; a `- **Interview:** v2` research must also pass `spec_lint.py <slug> --only research`: coverage, pre-mortem, interview review) **and** `artifacts/specs/<slug>.md` with `**Status:** approved` — for a v2 SPEC also lint-clean, and for standard/full an approved lint-clean `artifacts/designs/<slug>.md` plus an artifact review `artifacts/reviews/<slug>-spec-review.md` (load `wf:artifact-review`) whose hashes match and whose blockers are fixed or accepted; (b) `artifacts/research/<slug>-bug.md` has a filled `## Root cause`; (c) the user typed `skip gate: <reason>` in this session.
- **Waivers:** only text the user types (`skip grill: …`, `skip gate: …`, `accept finding: R<n> …` or `I<n> …`) counts; the hook records it in `artifacts/.wf/waivers.log`. Nothing under `artifacts/.wf/` except `current` may be written with edit tools.
- **Done gate (Stop):** a final message that claims done/fixed/passing while code changes outside `artifacts/` are newer than `artifacts/reviews/<slug>-verify.md` is sent back once to run `verify`.
- Shell writes through Bash are not gated. Do not use them to get around a gate.

## Artifact map

| Phase | Path |
|-------|------|
| Research / grill / bug note | `artifacts/research/<slug>.md`, `<slug>-bug.md` |
| Spec (scope lives in it) | `artifacts/specs/<slug>.md` |
| Design | `artifacts/designs/<slug>.md` |
| Artifact review | `artifacts/reviews/<slug>-spec-review.md` |
| Interview review | `artifacts/reviews/<slug>-interview-review.md` |
| Plan + risks | `artifacts/plans/<slug>.md` |
| Wayfinder | `artifacts/plans/<slug>-wayfinder.md` |
| Tickets | `artifacts/tickets/<slug>.md` |
| Review / verify / release / run log | `artifacts/reviews/<slug>.md`, `-verify.md`, `-release.md`, `-run-log.md` |
| Handoff | `artifacts/handoffs/<slug>.md` |
| ADR | `docs/adr/NNNN-title.md` |

Templates are in `${CLAUDE_PLUGIN_ROOT}/templates/` (skills name the exact file).
