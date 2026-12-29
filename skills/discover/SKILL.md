---
name: discover
description: >-
  Grill the user about intent/design before coding; produce research notes and a SPEC.
  Use for any new feature, product idea, or non-trivial behavior change.
---

# Discover (grill → SPEC)

Misalignment is the #1 failure mode. Interview until the design tree is resolved, then write artifacts.

## Entry

1. Append a row via **`run-log`** (`Entry command:` `/wf:feature` or `/wf:greenfield` when that started the work).
2. Propose a kebab-case `<slug>` if missing.

## Rules

- Grill with `wf:grilling`: AskUserQuestion, up to 4 independent questions per call, one call per turn (skip only if the user pasted a full brief).
- Record **every** answer under a **Q&A log** in `artifacts/research/<slug>.md`.
- Do **not** write production code.
- When terms sprawl, invoke `domain-modeling`.
- If the uncertainty is design-shaped, offer `/wf:prototype` before locking SPEC.
- If chat already resolved everything, prefer `to-spec` (it still records a **Q&A log** or `## Confirmed from chat` facts in the research file).

## Waiver (only path to skip grilling)

User must say explicitly, e.g. `skip grill: use assumptions in research` **and** list what may be assumed.

Then in research file:

```markdown
## Waiver

- **User text:** skip grill: <exactly what the user typed>
- **Assumptions accepted:** …
- **Recorded in run log:** yes
```

The gate compares **User text** with what the hook logged from the user's prompt, character for character.

Log the waiver in **`run-log`**. Silent assumption-filling is **forbidden**.

## Interview coverage

Every SPEC section is filled from an answer, never from a guess. Cover until each branch is decided or explicitly deferred:

1. Problem, who is blocked, success metric with a number
2. Roles and who may do what (permissions matrix)
3. Use cases: main flow, alternate flows, error flows
4. Business rules with concrete numbers (limits, expiry, formulas, eligibility)
5. Data: entities, fields shown or checked, lifecycle states
6. Screens and their empty / error / loading states; notifications
7. Edge cases: duplicates, concurrency, limits, dependency down, unauthorized
8. NFRs that apply (performance, security/privacy, accessibility) with thresholds
9. In scope / out of scope with MoSCoW priority
10. Constraints (stack, time, compatibility) and the verification approach

## Profile

Pick one and record why in the research file:

| Profile | When | DESIGN | Reviewers |
|---------|------|--------|-----------|
| `lite` | one route, one rule or one behavior; no new entity, no new screen | none | lint only |
| `standard` | one feature (default) | required | yes |
| `full` | a product, an epic, or a new sensitive surface | required, with STRIDE | yes |

## Outputs (required)

1. `artifacts/research/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/RESEARCH.md` (mode `discover`) — must include **Q&A log** _or_ **Waiver**
2. `artifacts/specs/<slug>.md` (v2): print the skeleton with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --scaffold spec --profile <profile>` instead of reading `${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md`; it holds only the sections that **Profile** needs. Fill them; keep ids (`UC1`, `FR1`, `AC-FR1.1`, `BR1`, `NFR1`, `SCR1`, `EC1`). Every FR's **Source** is a Q-id. Unsure how deep a section goes? Read only that section of `${CLAUDE_PLUGIN_ROOT}/templates/examples/specs/team-invites.md` (Grep `^## ` for its lines), not the whole file.
3. Run-log entries for discover start + SPEC ready

## Before asking approval

1. Lint: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only spec` until `spec-lint: ok`.
2. `standard` / `full`: load `wf:artifact-review` with scope `spec` (independent `wf:requirements-reviewer`, fixes, questions back to the user, hashes). `lite`: lint only.
3. Resolve open questions (or a user-typed waiver), then ask the user to approve the SPEC. On approval set `**Status:** approved` and fill **Approval**; next `lock-scope`.

## Optional

If the source is an authorized app/binary/website, run `evidence-research` first and cite findings in the research file.
