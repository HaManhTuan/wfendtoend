---
name: greenfield
description: >-
  Bootstrap a new product with a full discover: users, MVP, non-goals, stack, glossary seed,
  then scope, plan, tickets. Use when starting a product from an empty or near-empty repo.
argument-hint: "[product idea]"
disable-model-invocation: true
---

# /wf:greenfield

Load each named skill with the Skill tool as `wf:<name>` when you reach its step.

1. If the repo has no `artifacts/` directory, stop and ask the user to run `/wf:setup` first (it turns the gates on).
2. Pick a `<slug>`; write it as the only line of `artifacts/.wf/current`. Load `wf:run-log` with **Entry command:** `/wf:greenfield`.
3. Deep `wf:discover` with profile `full`: users, MVP, non-goals, stack, glossary seed. Q&A recorded in research. No silent assumptions.
4. `wf:lock-scope` for the MVP only, then `wf:write-design` (stack, system context, data, STRIDE).
5. More than one milestone, or product decisions still open → stop and tell the user to run `/wf:wayfinder` before a single plan.
6. `wf:write-plan` + `wf:risk-assess` + `wf:to-tickets` (tracer-bullet vertical slices).
7. Optional: `wf:parallel-worktrees` for independent foundation tickets. After the winner is merged, integration verify.
8. `wf:implement` → `wf:dual-review` → `wf:verify` → `wf:ship` if asked. `/wf:release` only when an audience should receive the build.
9. After the first milestone, offer `/wf:retro`, including whether the success metric moved.

FE-heavy product: after setup, mention the optional `frontend-design` skill and browser smoke tooling described in the README.
