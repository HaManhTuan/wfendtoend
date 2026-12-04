---
name: bug
description: >-
  Debug and fix a bug or regression: root cause first (diagnose), failing regression check (tdd),
  then verify. Use when something that worked is broken or behaves wrongly.
argument-hint: "[symptom]"
disable-model-invocation: true
---

# /wf:bug

Load each named skill with the Skill tool as `wf:<name>` when you reach its step.

0. If the repo has no `artifacts/` directory, stop and ask the user to run `/wf:setup` first (it turns the gates on and git-ignores `artifacts/.wf/`).
1. Pick a `<slug>`; write it as the only line of `artifacts/.wf/current`. Load `wf:run-log` with **Entry command:** `/wf:bug`.
2. Load `wf:diagnose`. No fix before root cause. Write `artifacts/research/<slug>-bug.md` from `${CLAUDE_PLUGIN_ROOT}/templates/BUG.md`.
3. The edit gate opens when `## Root cause` in that file is filled with the confirmed cause (not a hypothesis).
4. Fix with `wf:tdd`: the regression check named in the bug note goes red first.
5. `wf:verify`. The acceptance row is that regression check. Then `wf:ship` if asked. `/wf:release` only when users should receive the fix.
