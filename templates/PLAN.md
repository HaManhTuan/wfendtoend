# PLAN: <title>

- **Slug:** `<slug>`
- **Template:** v2
- **Status:** draft | approved
- **Owner:** `<name>`
- **SPEC:** `artifacts/specs/<slug>.md`
- **DESIGN:** `artifacts/designs/<slug>.md` | none (lite)

<!--
HOW TO FILL — a developer with no chat history must be able to execute this file.
Markers: [L S F] all profiles, [S F] standard+full, [F] full only, [opt] may stay empty.
Traceability: every FR (except Won't), NFR and BR from the SPEC appears once, mapped to a step, a ticket and a test.
Steps are vertical slices (a behavior end to end), not layers. Size XS/S/M/L; anything bigger is split.
Lint: python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only plan,tickets
Worked example: ${CLAUDE_PLUGIN_ROOT}/templates/examples/plans/team-invites.md
-->

## Objective [L S F]

`<One sentence: what this plan delivers, bounded by which SPEC sections.>`

## Inputs [L S F]

| Input | Path | Status |
|-------|------|--------|
| SPEC | `artifacts/specs/<slug>.md` | approved |
| DESIGN | `artifacts/designs/<slug>.md` | approved |
| Spec review | `artifacts/reviews/<slug>-spec-review.md` | `<no open blocker>` |

## Current state [S F]

`<What already exists. What this plan will not rewrite.>`

## Milestones [F]

| Milestone | Steps | Demo / exit criterion |
|-----------|-------|-----------------------|
| M1 `<name>` | S1–S3 | `<what can be shown>` |

## Traceability [L S F]

| Requirement | Plan step | Ticket | Test |
|-------------|-----------|--------|------|
| FR1 | S1 | T1 | `<TC-T1.1, TC-T1.2>` |
| NFR1 | S3 | T3 | `<load test command>` |
| BR1 | S1 | T1 | `<TC-T1.3>` |

## Work breakdown [L S F]

### S1 — `<verb + outcome>`

- **Covers:** `<FR1, AC-FR1.1, AC-FR1.2, BR1>`
- **Kind:** behavior | migration | contract | observability | chore
- **Depends on:** —
- **Files:** `<repo-relative paths>`
- **Change:** `<what becomes true>`
- **Tests:** `<test written first: file + case names>`
- **Run:** `<exact command>`
- **Expected:** `<exit 0 and the assertion; the new test failed before the change>`
- **Size:** XS | S | M | L

## Order & critical path [S F]

```mermaid
flowchart LR
  S1 --> S2
```

`<Why this order: migration before contract before behavior; what can run in parallel.>`

## Environments & prerequisites [S F]

- **Local:** `<services, seed data, env vars>`
- **Test data / accounts:** `<…>`
- **Access / secrets needed:** `<or "none">`

## Definition of Done [L S F]

- [ ] Every AC in the SPEC has a passing test or a named manual check in `verify`
- [ ] `<lint / typecheck / build commands>` exit 0
- [ ] `<docs, migration applied, flag default, observability visible>`

## Risks [L S F]

<!-- Migrations, authz, backwards compatibility, perf hotspots, third-party outages, rollback.
A High/High row needs a plan step or a named waiver. -->

| Risk | Likelihood | Impact | Mitigation | Owner | Plan step |
|------|------------|--------|------------|-------|-----------|
| `<what can go wrong>` | L/M/H | L/M/H | `<action>` | `<name>` | S1 or waiver |
| Rollback | `<L/M/H>` | `<L/M/H>` | `<command, or waiver: name + date>` | `<name>` | `<step or waiver>` |

## Won't do [S F]

- `<deferred work, and the trigger that would pull it in>`

## Open questions [L S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## Approval [opt]

- **Approved by:** `<name>`
- **Date:** `<YYYY-MM-DD>`
