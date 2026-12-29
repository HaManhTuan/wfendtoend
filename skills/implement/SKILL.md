---
name: implement
description: >-
  Build from PLAN/tickets using TDD at agreed seams; close with dual-review before commit.
  Use when artifacts exist and the user wants execution.
---

# Implement

## Preconditions

- Approved SPEC (or explicit user override); for a v2 standard/full SPEC also an approved DESIGN and a current spec review with no open blocker (the edit gate enforces this)
- `artifacts/plans/<slug>.md` and/or `artifacts/tickets/<slug>.md`
- `artifacts/research/<slug>.md` contains a **Q&A log**, **Confirmed from chat** or **Waiver** section
- `artifacts/reviews/<slug>-run-log.md` has a discover / grill-me / to-spec entry (or waiver entry)

If research/run-log gate fails → **stop**. Tell the user to run `/wf:feature` (discover) or type an explicit `skip grill: …` waiver. Do not invent Q&A after the fact.

If plan/tickets missing → stop and run `write-plan` / `to-tickets`.

## Entry

Append **`run-log`**: skill `implement`, Entry command if any.

## Loop

For each ready ticket (or plan step):

1. Read only this ticket's block (`### T<n>`) and, in the SPEC and DESIGN, the rows and flows for its **Covers** ids (Grep the ids). Do not re-read whole artifacts per ticket. State the slice, its **Covers** ids and its acceptance criteria.
2. Invoke **`tdd`** for behavior changes, starting from the ticket's **Test cases** table (`TC-T<n>.<m>`): each case becomes a failing test first (see `tdd` for static-FE alternative checks). Follow the DESIGN contracts and flows; a deviation is a DESIGN change the user approves.
3. Keep the diff scoped to that slice; use `codebase-design` at seams.
4. When green, optional **`tidy-refactor`** before the next ticket.
5. Set the ticket's **Status:** to `done` in the tickets file (v1 tickets: tick its checkbox).
6. If the slice needs work outside the approved SPEC, stop. Append a row to the SPEC **Amendments** table and wait for approval. Do not silently expand scope.
7. Multi-ticket SPEC → prefer **`implement-spec`**.

## Concurrency

Independent ready tickets → optional `parallel-worktrees` (one role/ticket per worktree).

## Close-out

1. Run **`dual-review`** (Standards ‖ Spec).
2. Run **`verify`** (on the integration tree if worktrees were merged).
3. Only then **`ship`** (commit/PR) if the user asked. Ship does not release.
4. **`/wf:release`** only when the user wants an audience beyond the branch.
5. Append run-log outcomes for review / verify / ship / release.

## Do not

- Start unrelated refactors mid-ticket (park in “Later”).
- Claim done without verify evidence.
- Claim “A→Z complete” without a discover/waiver row in the run log.
