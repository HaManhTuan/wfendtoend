---
name: to-tickets
description: >-
  Break a plan/SPEC into tracer-bullet tickets with blocking edges (task graph).
  Use after write-plan, before implement or parallel-worktrees.
---

# To tickets

Read `artifacts/plans/<slug>.md`, the SPEC and the DESIGN. Write `artifacts/tickets/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/TICKETS.md` (v2). Depth to aim for: `${CLAUDE_PLUGIN_ROOT}/templates/examples/tickets/team-invites.md`.

## Ticket shape

Each ticket:

- **ID** — `T1`, `T2`, …
- **Kind** — `behavior` | `migration` | `contract` | `observability` | `chore`
- **Title** — verb + outcome
- **Priority** (from the SPEC FR), **Size** (XS/S/M/L), **Covers** (SPEC ids)
- **Goal** — one paragraph
- **Acceptance criteria** — the SPEC AC ids it covers + ticket-specific Given/When/Then
- **Test cases** — table `TC-T<n>.<m>`, one per AC at least; a negative AC gets a negative case
- **Out of scope**, **Files**, **Verify**, **Edge cases** (EC ids)
- **Blocks** / **Blocked by** — edges for the graph (Mermaid in **Dependency graph**)
- **Parallel?** — yes/no (safe for worktree race)

## Rules

- Prefer **tracer bullets**: end-to-end thin slices over horizontal layers alone.
- Keep tickets small enough for one focused session.
- When schema or a public API changes, add `migration` and/or `contract` tickets and block behavior on them.
- A critical path that can fail in production gets an `observability` ticket (health, or one log/metric) unless the user waives it.
- Mark the **ready frontier** (no blockers) for `implement` / `parallel-worktrees`.

## Before asking approval

1. Lint `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only plan,tickets` until ok (every FR covered, every ticket has a test case).
2. `standard` / `full`: load `wf:artifact-review` with scope `plan` (`wf:plan-reviewer` reads PLAN + TICKETS against SPEC + DESIGN).
3. Ask the user to approve plan and tickets together.

## Optional publish

The markdown file is always the source of truth.

- Type `github` in `docs/agents/issue-tracker.md` → invoke `publish-tickets`.
- Any other type, or a missing tracker file → stop. Do not create remote issues.
