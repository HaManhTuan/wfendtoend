---
name: lock-scope
description: >-
  After discover/research, lock inclusion/exclusion boundaries and assumptions before planning.
  Use when SPEC exists but plan must not start without clear edges.
---

# Lock scope

Read `artifacts/research/<slug>.md` and `artifacts/specs/<slug>.md` first.

## Produce

A v2 SPEC (`- **Template:** v2`) carries scope in **Scope** (MoSCoW, out of scope), **Constraints & assumptions** and **Open questions**; a v1 SPEC in **In scope**, **Out of scope**, **Assumptions**, **Open questions**. If those are filled (not left as `<prompts>`), do not write a second file. Confirm them with the user.

A section the profile does not require (e.g. **Constraints & assumptions** in lite) is not missing. If a required one is empty, fill it in the SPEC itself (a change after approval goes to **Amendments**). Write `artifacts/specs/<slug>-scope.md` only for a v1 SPEC that has no scope sections at all.

## Gate

Ask the user to confirm the edges. On approval, next skill is `write-design` for a standard/full SPEC, `write-plan` for lite or v1.

Do not draft a full implementation plan here.
