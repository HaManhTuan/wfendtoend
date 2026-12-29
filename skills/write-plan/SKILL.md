---
name: write-plan
description: >-
  Turn a locked SPEC (and its DESIGN) into a bite-sized implementation PLAN with traceability and
  verification steps. Use after lock-scope / write-design, before tickets or implement.
---

# Write plan

Read the SPEC, the DESIGN (standard/full), research and the scope. Write `artifacts/plans/<slug>.md` (v2) from the skeleton `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --scaffold plan` prints (it takes the profile from the SPEC). Unsure how deep a section goes? Read only that section of `${CLAUDE_PLUGIN_ROOT}/templates/examples/plans/team-invites.md` (Grep `^## ` for its lines), not the whole file. A v1 SPEC (no `Template: v2`) may keep the old plan shape.

## Required content

1. **Objective** and **Inputs** (SPEC, DESIGN, spec review with their status).
2. **Traceability** — every FR (except Won't), NFR and BR → step → ticket → test. No requirement left out.
3. **Work breakdown** — `### S<n>` vertical slices, each with Covers, Kind, Depends on, Files, Change, Tests (written first), Run, Expected, Size (XS/S/M/L; split anything bigger).
4. **Order & critical path** — migration → contract → behavior → UI; what can run in parallel.
5. **Environments & prerequisites**, **Definition of Done**, **Risks** (with rollback), **Won't do**, **Open questions**.

## Quality bar

A skilled developer with **zero** prior chat context could execute the plan.

## Risks

Run `risk-assess` before approval when the change touches data, auth, migrations, or public APIs.

## Gate

Lint `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only plan`. Then `to-tickets`; the plan and tickets are reviewed together there (`wf:artifact-review` scope `plan`) and approved together. Tiny work may go to `implement` after approval. Epics with unresolved decisions → `/wf:wayfinder` first.
