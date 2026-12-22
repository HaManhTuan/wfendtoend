---
name: grilling
description: >-
  Reusable interview primitive — ask relentless clarifying questions until the design tree is resolved,
  drilling every answer to actor, number and failure behavior. Model-invoked by grill-me, discover,
  triage, wayfinder, architecture.
user-invocable: false
---

# Grilling (primitive)

Shallow answers become guessed SPEC lines. These rules make the agent ask until the user, not the agent, has supplied each fact.

## 1. Before the first question: scan the context

Read the code the request touches, existing `artifacts/` and `GLOSSARY.md`. Write what they already settle under `## Known from context` in the research file, one fact per line with `path:line` (or `greenfield: no code yet`). Never ask what is recorded there, except as a confirmation that quotes the fact: "`src/notes.py:12` says a note has one owner — still true?"

## 2. Question types

- **Open questions** (free text): only for the problem and the pre-mortem, at most **2 per task**. Give an example answer so the user knows the depth wanted: "Who is blocked today, and what do they do instead? E.g. *support deletes ~40 empty orders a week by hand*."
- **Everything else**: the **AskUserQuestion** tool, 2–4 options, up to 4 questions per call when they are independent (a question that depends on an earlier answer waits for the next call). Build options from the user's own earlier words when you can. Each question stands alone: name the thing being decided.
- **(Recommended)** only when the option's description names a technical basis: code `path:line`, a standard, or a measured fact. Never on a business rule or a preference (expiry days, limits, wording, priority): there the user decides with no nudge.

## 3. Drill down until the answer is concrete

An answer is concrete when it names the **actor**, gives a **number** or threshold where one applies, and says what happens on **failure**.

- If a criterion is missing, ask a follow-up that names it: "Who approves — the owner or any admin?", "How many per day?", "What does the user see when it fails?"
- If all three are there, do not ask a follow-up on that branch.
- A branch stops when the user says **"đủ"** (or "enough") or after **3 levels** of follow-up. Record which one stopped it.

## 4. Close areas that do not apply, in one question

When several areas may not apply, ask one multiSelect question "Which of these areas do NOT apply to this change?" listing them. For each area the user picks, record **one Q entry tagged with that area only**: `**User:**` holds the label they picked, `**A:** n.a. — <their reason or the label>`. An area the user did not pick is still asked later. Only the user marks an area `n.a.`; never write `n.a.` for them.

An area the user wants to decide later: `**A:** defer — <what is pending>`. The SPEC then needs an Open questions row naming it (see `discover`).

## 5. Record every answer the same turn

```markdown
### Q7. Who may revoke a share link?

**Area:** roles

**User:** only the owner, and admins for abuse

**A:** The note owner revokes their links; an admin may revoke any link reported for abuse.
```

- `**Area:**` one or more of: problem, roles, flows, rules, data, screens, edge, nfr, scope, constraints, premortem. Tag only the areas the question and answer are really about.
- `**User:**` the user's reply verbatim (option labels they chose, or their typed text).
- `**A:**` the decision in one or two sentences. `n.a.` / `defer` go first, as tokens.

An answer that lives only in chat does not count: lint and the edit gate read the file.

## Output

Always leave a written trail in the active research/spec/wayfinder artifact — never only in chat. Summarize locked decisions before exiting.
