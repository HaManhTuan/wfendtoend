---
name: handoff
description: >-
  Compact the current conversation into a handoff document so another agent or session can continue.
  Use at context limits, end of day, or when switching assignees.
disable-model-invocation: true
---

# Handoff

## Steps

1. Read open artifacts for the active slug (spec/plan/tickets/review).
2. Write `artifacts/handoffs/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/HANDOFF.md`.
3. Include: goal, done, not done, exact next action, branch/SHA, pitfalls.
4. Keep `artifacts/.wf/current` pointing at the slug so the next session starts with its status. The next agent starts by reading the handoff file; `/wf:status` shows it.

## Do not

- Dump the entire chat verbatim.
- Leave “continue somehow” as the next step — make it executable.
