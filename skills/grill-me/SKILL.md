---
name: grill-me
description: >-
  Relentlessly interview the user about a plan, decision, or idea until every design branch is resolved.
  Use for non-code decisions or when discover is too heavy; pairs with grilling primitive.
---

# Grill me

## Rules

- Use `wf:grilling` in full: context scan into `## Known from context` first, drill-down to actor / number / failure (≤ 3 levels, stop on "đủ"), at most 2 open questions, Recommended only with a technical basis.
- Record answers in `artifacts/research/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/RESEARCH.md` with `- **Interview:** v2` and `- **Mode:** grill-me`. Every Q still has `**Area:**` and `**User:**` lines.
- There is no coverage gate, no profile and no interview review in this mode: lint checks only the header, Known from context, Area and User.
- Prefer questions that close a branch of the decision tree.
- Invoke `domain-modeling` when terms sprawl.
- Stop when branches are resolved or explicitly deferred as assumptions.

## After

- If building software → continue with `discover`: switch the research to `- **Mode:** discover`, pick the profile and ask the uncovered areas. Lint flags a `Mode:** grill-me` research as soon as a SPEC exists for the slug.
- If only a decision → write the decision + ADR if warranted.
