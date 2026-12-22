# SPEC: <title>

- **Slug:** `<slug>`
- **Template:** v2
- **Interview:** v2
- **Profile:** lite | standard | full
- **Status:** draft | approved
- **Date:** `<YYYY-MM-DD>`
- **Owner:** `<name who can approve>`
- **Supersedes:** none | `<path>`
- **Research:** `artifacts/research/<slug>.md`

<!--
HOW TO FILL (delete nothing above; delete this comment when done)

Profile — pick one and record why in the research file:
  lite      one route, one rule or one behavior; no new entity, no new screen.
  standard  one feature (default).
  full      a product, an epic, or anything with a new sensitive surface.

Markers after each heading say which profiles require the section: [L S F] all, [S F] standard+full,
[F] full only, [opt] may stay empty. A section your profile does not require may be deleted.
A required, non-core section that truly does not apply: write `n/a — <why>` (one line, a real reason).
Core sections (Problem, Goals, Stakeholders, Scope, Use cases, FRs, ACs, Edge cases, Sensitive surface,
Open questions, Verification) can never be n/a.

IDs are parsed — keep their shape: UC1, FR1, AC-FR1.1, BR1, NFR1, SCR1, EC1. Never renumber after review.
Headings, ids and table columns stay in English; body text may be in the user's language.
`- **Interview:** v2` = the research was interviewed under the v2 rules; spec lint then requires v2 research
(rule interview-version). An area the user deferred (`**A:** defer …`) needs an Open questions row naming it
`(area: <key>)` with Blocks = yes (rule defer-open).

Before asking for approval:  python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only spec
Lint must print `spec-lint: ok`. standard/full then run the spec review (wf:artifact-review).
Worked example: ${CLAUDE_PLUGIN_ROOT}/templates/examples/specs/team-invites.md
-->

## Problem & context [L S F]

`<Who is blocked, what they do today, what it costs (time, money, errors), and why now. One or two paragraphs. Link the research file for evidence.>`

## Goals & non-goals [S F]

**Goals**

- `<G1: an outcome, not a feature — "admins can grow a team without support tickets">`

**Non-goals**

- `<an outcome this work will not pursue, even though someone might expect it>`

## Stakeholders & roles [S F]

| Role | Who / how many | Needs from this feature | Served when |
|------|----------------|-------------------------|-------------|
| `<primary user role>` | `<persona, count>` | `<job to be done>` | `<observable outcome>` |
| `<secondary role: admin, support, operator>` | `<…>` | `<what they must run or see>` | `<observable outcome>` |
| `<approver>` | `<name>` | `<what they must agree to>` | approval recorded below |

## Success metrics [S F]

| Metric | Unit | Baseline | Target | Measured when / how |
|--------|------|----------|--------|---------------------|
| `<name>` | `<%, s, count>` | `<today, or "unmeasured">` | `<number>` | `<after N days, dashboard, query>` |

- **Not success:** `<a nearby outcome that does not count>`

## Scope [L S F]

**In scope** (MoSCoW — the FR table carries the same priority)

- Must: `<capability>`
- Should: `<capability>`
- Could: `<capability>`

**Out of scope**

- Won't (this iteration): `<named temptation, and the trigger that would bring it back>`

## Use cases [S F]

<!-- One block per use case. Every Must FR names at least one UC. Flows are numbered steps:
actor action → system response. Alternate = a different but valid path; Exception = an error path. -->

### UC1 — `<verb + object, e.g. "Invite a member">`

- **Actor:** `<role from Stakeholders>`
- **Preconditions:** `<what is true before>`
- **Trigger:** `<what starts it>`
- **Main flow:**
  1. `<actor does …>`
  2. `<system does …>`
  3. `<actor sees …>`
- **Alternate flows:**
  - 2a. `<condition>` → `<different valid path>`
- **Exception flows:**
  - 2b. `<error condition>` → `<what the user sees, what the system guarantees (no partial write …)>`
- **Postconditions:** `<what is true after success>`

## Functional requirements [L S F]

<!-- One behavior per row ("shall"), testable, no "and/or". Priority: Must | Should | Could | Won't.
Source: Q-id from the research Q&A, a stakeholder, a BR, or a document. Use case: UC ids (standard/full). -->

| ID | Requirement | Priority | Source | Use case |
|----|-------------|----------|--------|----------|
| FR1 | `<The system shall …>` | Must | `<Q3>` | UC1 |
| FR2 | `<The system shall …>` | Should | `<Q5, BR1>` | UC1 |

## Acceptance criteria [L S F]

<!-- Every FR except Won't has ≥ 1 row. standard/full: every Must FR has ≥ 2 rows, at least one `negative`
(invalid input, unauthorized, conflict, limit). Type: positive | negative | edge. Concrete values, not "valid data". -->

| ID | FR | Type | Given | When | Then |
|----|----|------|-------|------|------|
| AC-FR1.1 | FR1 | positive | `<state with concrete values>` | `<action>` | `<observable outcome>` |
| AC-FR1.2 | FR1 | negative | `<state>` | `<invalid action>` | `<rejection, message, nothing written>` |
| AC-FR2.1 | FR2 | positive | `<state>` | `<action>` | `<outcome>` |

## Business rules [S F]

<!-- Rules that hold regardless of screen or API: limits, formulas, eligibility, validation, retention. -->

| ID | Rule | Applies to | Source |
|----|------|------------|--------|
| BR1 | `<rule with concrete numbers, e.g. "an invitation expires 7 days after it is sent">` | FR1 | `<Q-id / policy>` |

## Roles & permissions [S F]

<!-- Every action × every role. ✅ allowed, ❌ denied, "own" = only their own records. Denials need an AC. -->

| Action / resource | `<role A>` | `<role B>` | `<anonymous>` |
|-------------------|-----------|-----------|---------------|
| `<create X>` | ✅ | ❌ | ❌ |

## Data requirements [S F]

<!-- Data dictionary for every entity created or changed, then an ERD. -->

| Entity | Field | Type | Required | Constraints / validation | Notes |
|--------|-------|------|----------|--------------------------|-------|
| `<Entity>` | `<field>` | `<string(254)>` | yes | `<unique per X, format>` | `<PII? retention?>` |

```mermaid
erDiagram
  ENTITY_A ||--o{ ENTITY_B : has
```

- **Retention / deletion:** `<how long, who can delete>`
- **Migration of existing data:** none | `<backfill, default values>`

## State model [F]

<!-- For every entity with a lifecycle. Every transition: event, guard, side effect. Required in full;
use it in standard too when an entity has a status field. -->

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Active : publish
```

| From | Event | Guard | To | Side effects |
|------|-------|-------|----|--------------|
| `<state>` | `<event>` | `<condition>` | `<state>` | `<email, audit log>` |

## Interfaces [S F]

<!-- Every surface this feature exposes or calls: UI, API, event, job, file, CLI. Detail lives in the DESIGN. -->

| Kind | Name | Direction | Consumer / provider | FRs |
|------|------|-----------|---------------------|-----|
| API | `<POST /things>` | inbound | `<web app>` | FR1 |

## UI & screens [S F]

<!-- One row per screen or dialog. States: loading, empty, error, success (and disabled/partial if relevant). -->

| ID | Screen | Roles | States | FRs |
|----|--------|-------|--------|-----|
| SCR1 | `<screen>` | `<role>` | `<loading, empty, error, success>` | FR1 |

- **Copy that must not change:** `<or "none">`
- **Accessibility:** `<bar, e.g. WCAG 2.1 AA, keyboard-only flow>`

## Notifications [F]

| Trigger | Channel | Recipient | Content | FR |
|---------|---------|-----------|---------|----|
| `<event>` | `<email, in-app, webhook>` | `<role>` | `<what it says>` | FR1 |

## Non-functional requirements [S F]

<!-- Measurable. Category: performance, reliability, security, privacy, accessibility, operability,
compatibility, scalability. The measure needs a number. -->

| ID | Category | Requirement | Measure / threshold | How verified |
|----|----------|-------------|---------------------|--------------|
| NFR1 | performance | `<what>` | `<p95 < 300 ms at 50 rps>` | `<load test, command>` |

## External dependencies [F]

| Dependency | Used for | Failure behavior | Owner / SLA |
|------------|----------|------------------|-------------|
| `<service, library, team>` | `<…>` | `<timeout, retry, degrade, fail closed>` | `<…>` |

## Edge cases & failure modes [L S F]

<!-- Boundaries, duplicates, concurrency, partial failure, dependency down, unauthorized, abuse. -->

| ID | Case | Expected behavior | Covers |
|----|------|-------------------|--------|
| EC1 | `<two admins invite the same email at once>` | `<one invitation, the second gets the existing one>` | AC-FR1.2 |

## Constraints & assumptions [S F]

- **Constraints:** `<stack, deadline, compatibility, legal>`
- **Assumptions:** `<accepted assumption — who accepted it (Q-id or waiver)>`

## Sensitive surface [L S F]

none | auth | PII | payment | upload | multi-tenant | public API

`<If not none: what crosses the boundary, and the trust assumption. DESIGN must carry a STRIDE table.>`

## Open questions [L S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

<!-- A row with Blocks = yes fails lint: answer it (grill) or record a waiver before approval. -->

## Verification approach [L S F]

- **Automated seam:** `<public API, use case or UI contract under test>`
- **Manual:** `<what a human must still look at>`
- **Unacceptable waiver:** `<the check we will not skip>`

## Release considerations [F]

- **Rollout:** `<flag, percentage, tenant allow-list>`
- **Rollback:** `<command or switch>`
- **Docs / support / training:** `<…>`

## Amendments [opt]

<!-- Empty until approved. After approval, scope changes go here and wait for a new approval.
Do not edit approved FR rows in place. -->

| Date | Change | Approved by |
|------|--------|-------------|

## Approval [opt]

- **Approved by:** `<name>`
- **Date:** `<YYYY-MM-DD>`
- **Notes:** `<conditions, or "none">`
