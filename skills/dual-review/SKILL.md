---
name: dual-review
description: >-
  Two-axis review of the diff: Standards (smells/conventions) and Spec (faithful to tickets).
  Use after implement slices and before ship; prefer parallel sub-agents.
user-invocable: false
---

# Dual review

Review the diff since a fixed point (ticket start commit, branch base, or `main`).

## Axis A — Standards

- Repo conventions, naming, error handling, security hygiene
- Fowler-style smells: long method, feature envy, shotgun surgery, etc.
- No secrets in diff

## Axis B — Spec

- Read originating `artifacts/specs/<slug>.md`, `artifacts/designs/<slug>.md` (if any) + tickets
- Every AC id (v2) or Done-when covered? Contracts and flows match the DESIGN?
- Out-of-scope creep?
- Missing tests for claimed behavior?

## Method

1. Launch both plugin agents **in one message** so they run in parallel and neither sees the other's verdict:
   - `wf:standards-reviewer` — give it the base ref only.
   - `wf:spec-reviewer` — give it the slug and the base ref.
   Do not hand either agent your own conclusions. If agents are unavailable, do two separate passes, Standards first, and do not let one pass's notes into the other.
2. Merge results into `artifacts/reviews/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/REVIEW.md`.
3. Severity: blocker / should-fix / nit.
4. Fix blockers before `ship`.

## Do not

- Rubber-stamp “LGTM” without reading the Spec.
- Expand into unrelated refactors during review fixes unless user asks.
- Treat the security-hygiene bullet as an audit. Sensitive surfaces are gated in `verify` and `/wf:release`.
