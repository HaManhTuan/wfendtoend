---
name: grilling
description: >-
  Reusable interview primitive — ask relentless clarifying questions until the design tree is resolved.
  Model-invoked by grill-me, discover, triage, wayfinder, architecture.
user-invocable: false
---

# Grilling (primitive)

## Algorithm

1. Identify the decision tree (options + unknowns).
2. Ask the highest-leverage unresolved question(s) with the **AskUserQuestion** tool:
   - Up to 4 questions per call, only when they are **independent** (no answer changes another question). A question that depends on an earlier answer waits for the next call.
   - 2–4 options each; put the recommended option first with "(Recommended)" and say why in its description.
   - Each question stands alone: name the thing being decided, since the user may see only the dialog.
   - Plain-text question only when the answer is free-form (a name, a number, a paste).
3. Update the tree from the answer.
4. Repeat until no material unknowns remain (or user accepts assumptions).
5. Summarize locked decisions before exiting.

## Question quality

- Forces a choice (A/B/C) or a concrete constraint
- Surfaces hidden stakeholders, failure modes, non-goals
- Avoids “nice to have?” laundry lists

## Recording

Copy every question and the chosen answer (plus any note the user typed) into the Q&A log as `### Qn.` / `**A:**` the same turn. The edit gate reads `**A:**` lines; an answer that lives only in chat does not count.

## Output

Always leave a written trail in the active research/spec/wayfinder artifact — never only in chat.
