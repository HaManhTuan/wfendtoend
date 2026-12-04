---
name: to-spec
description: >-
  Turn the current conversation into a formal SPEC without a new interview — synthesize what was
  already discussed. Use after grilling when enough is known; prefer discover when still vague.
---

# To spec

## When

- Grill/`discover` Q&A already happened in this chat, **or**
- User pasted a solid brief and wants it formalized

## When not

- Still vague → `discover` / `grill-me` first

## Steps

1. Read chat + any research notes.
2. Pick the profile (`lite` / `standard` / `full`, see `discover`) and write `artifacts/specs/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md` (v2). Each FR's **Source** cites a Q-id or a "Confirmed from chat" bullet.
3. Mark assumptions explicitly; do not invent requirements. A section the chat never covered is a question, not a guess: ask it with `wf:grilling`.
4. Lint (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only spec`), then for standard/full load `wf:artifact-review` with scope `spec`.
5. Ask for approval → then `lock-scope`.
