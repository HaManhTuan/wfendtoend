---
name: write-design
description: >-
  Write the technical DESIGN (design doc / arc42 with C4-style context, sequence diagrams, data,
  contracts, security, test strategy) for an approved standard or full SPEC. Use after lock-scope,
  before write-plan.
---

# Write design

Profile `lite` has no DESIGN: go straight to `wf:write-plan`.

## Read first

- `artifacts/specs/<slug>.md` (approved), `artifacts/research/<slug>.md`, `GLOSSARY.md`, `docs/adr/`.
- The code this touches: find the existing modules, tables, endpoints and conventions (Grep/Glob). Load `wf:codebase-design` for seams and module depth. A design that ignores the codebase is a finding (`DS-FIT`).

## Write

`artifacts/designs/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/DESIGN.md`. Depth to aim for: `${CLAUDE_PLUGIN_ROOT}/templates/examples/designs/team-invites.md`.

- **Design drivers:** every Must FR, every NFR, the hard BRs and constraints, each with the design response.
- **Key flows:** one Mermaid `sequenceDiagram` per use case behind a Must FR, with the error branch (`alt`).
- **API & event contracts:** every endpoint/event with auth, request, response, and every error an AC promises.
- **Data design:** schema, constraints and indexes for each query and BR; migration reversible or expand → migrate → contract.
- **Concurrency:** for each BR, say why two concurrent requests cannot break it.
- **Security design:** where each cell of the SPEC permissions matrix is enforced; STRIDE table for the full profile or any sensitive surface.
- **Test strategy:** levels, plus the FR / AC → test mapping (every FR except Won't).
- A hard-to-reverse decision → an ADR in `docs/adr/NNNN-title.md` from `${CLAUDE_PLUGIN_ROOT}/templates/ADR.md` (MADR), linked under **ADR links**.
- A requirement the SPEC does not have → do not add it to the design. Add a SPEC **Amendments** row and ask the user.

## Gate

1. Load `wf:artifact-review` with scope `design` (lint, then `wf:design-reviewer`, fixes, hashes).
2. Ask the user to approve the DESIGN; on approval set `**Status:** approved` and fill **Approval**.
3. Append a `run-log` entry. Next: `wf:write-plan`.

The edit gate stays closed for standard/full until this DESIGN is approved, lint-clean and reviewed.
