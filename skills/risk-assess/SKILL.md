---
name: risk-assess
description: >-
  While drafting or refining a plan, identify dependencies, breaking changes, performance and
  security impacts. Use during write-plan or before implement-spec.
user-invocable: false
---

# Risk assess

## Steps

1. Read SPEC + draft PLAN.
2. Fill the plan's **Risks** section (a core section of PLAN v2 — never a separate file):

| Risk | Likelihood | Impact | Mitigation | Owner | Plan step |
|------|------------|--------|------------|-------|-----------|
| | L/M/H | L/M/H | | | S1 or waiver |

3. Cover at least: data migrations, authz, backwards compatibility, perf hotspots, third-party outages, rollback.
4. Rollback names a command or an accepted “no rollback” waiver. Mark **sensitive surface** as none or list it.
5. Feed mitigations back into plan steps / tickets (don’t leave risks orphaned). Migration and contract risks become tickets of those kinds.

## Gate

Blocky risks (H/H) need an explicit plan step or an accepted waiver from the user.
