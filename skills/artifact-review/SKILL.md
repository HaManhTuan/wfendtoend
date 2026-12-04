---
name: artifact-review
description: >-
  Lint, then independent parallel review of SPEC / DESIGN / PLAN+TICKETS by rubric-bound reviewer
  agents; writes artifacts/reviews/<slug>-spec-review.md, which the edit gate reads. Load before
  asking approval of a standard/full artifact, and from /wf:review-spec.
user-invocable: false
---

# Artifact review (lint → reviewers → fix → hashes)

Lint checks structure and traceability. Reviewers check meaning: dropped answers, invented requirements, contradictions, gaps a lint cannot see. Each reviewer has one viewpoint, one rubric with rule ids, and the skills that rubric names.

**Scope:** `spec`, `design`, `plan` (= PLAN + TICKETS) or `all`. An authoring skill passes its own kind; `all` means every kind that exists.

## 1. Lint first

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only <spec|design|plan,tickets>
```

Fix every finding until it prints `spec-lint: ok`. A lint finding is never sent to a reviewer.

**Profile `lite`: stop here.** No reviewer agents run for lite (cost rule); say "lite: lint only" in the run log.

## 2. Launch the reviewers in one message

One Agent call per kind in scope, all in the **same** message so they run in parallel. One reviewer per kind per run.

| Kind | Agent | Rubric | Preloaded skills (agent frontmatter) |
|------|-------|--------|----------------|
| spec | `wf:requirements-reviewer` | `${CLAUDE_PLUGIN_ROOT}/skills/review-spec/rubrics/requirements.md` | `domain-modeling` |
| design | `wf:design-reviewer` | `${CLAUDE_PLUGIN_ROOT}/skills/review-spec/rubrics/design.md` | `codebase-design` |
| plan | `wf:plan-reviewer` | `${CLAUDE_PLUGIN_ROOT}/skills/review-spec/rubrics/plan.md` | `risk-assess`, `tdd` |

The prompt to each agent contains only: the slug, the repo root, the rubric path, and the previous review file path if one exists. **Never** your summary, your opinion of the artifact, or what you expect it to find — an independent reviewer that is told the answer just confirms it.

If agents are unavailable, do the passes yourself one kind at a time, reading only the rubric and the artifacts, and write "agents unavailable — single-pass review" in the file header.

## 3. Merge into the review file

Write or update `artifacts/reviews/<slug>-spec-review.md` from `${CLAUDE_PLUGIN_ROOT}/templates/SPEC-REVIEW.md`:

- Increment **Round**; list the agents that ran this round in **Reviewers run**; paste the lint result.
- Keep ids of findings that already exist; give new findings the next free `R<n>`. Merge duplicates across reviewers (keep the higher severity, both rule ids in the text).
- Drop a finding whose rule id is not in its rubric, or that has no evidence. Do not drop one because you disagree; argue it in **Notes** of the Rounds table and leave it open for the user.
- Copy reviewer questions to **Questions for the user**.

## 4. Act on findings

- **blocker / major with a fix that the user's answers already decide:** fix the artifact, set the finding to `fixed`.
- **A question only the user can answer:** ask it with `wf:grilling` (AskUserQuestion), record the answer in the research **Q&A log**, update the artifact, set the finding to `fixed` and the answer's Q-id in the questions table.
- **A blocker the user wants to keep as is:** write the finding to the review file first, then the user types `accept finding: R<n> <reason>`. The hook binds that acceptance to the finding's Rule + Finding text; set `accepted` and copy the exact user text under **Accepted findings**. Do not reword an accepted finding afterwards, and never reuse its id. Never set `accepted` yourself — the gate checks the log.
- **minor:** fix if cheap, else leave `open` (minor never blocks).
- If you changed an artifact because of a blocker, run that kind's reviewer once more (same message rules) to confirm the fix. Do not loop more than once; report what remains.

## 5. Hashes last

After the last edit of this round:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --hash --only <the kinds reviewed this round>
```

Update **only the rows of the kinds a reviewer read this round** in `## Reviewed artifacts`; keep the other rows as they are. Never refresh a row for an artifact no reviewer saw. Before step 2, compare the stored rows with `--hash` for every kind: if an out-of-scope artifact changed since its review (e.g. a SPEC amendment during `write-design`), add that kind to this round's scope. The hash ignores the `Status` line and the `## Approval` body, so approving later does not stale the review; any other edit to the SPEC or DESIGN does, and the edit gate then asks for `/wf:review-spec` again.

## 6. Report and log

Tell the user: findings by severity, blockers still open, questions answered, accepted findings. Append a `run-log` entry (skill `artifact-review`, round, counts). The calling skill then asks for approval.
