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
2. Make sure `artifacts/research/<slug>.md` records what the chat settled as v2 Q entries (`**Area:**`, `**User:**` with the user's words, `**A:**`), with `- **Mode:** discover` and the profile. Then run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only research`: it must pass (coverage, pre-mortem and interview review for standard/full), or the user typed a `skip grill:` waiver. An uncovered area is a question, not a guess: ask it with `wf:grilling`.
3. Write `artifacts/specs/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md` (v2) with `- **Interview:** v2` and the research's profile. Each FR's **Source** cites a Q-id.
4. Mark assumptions explicitly; do not invent requirements.
5. Lint (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only research,spec`), then for standard/full load `wf:artifact-review` with scope `spec`.
6. Ask for approval, naming the interview version (`Interview: v2`) → then `lock-scope`.
