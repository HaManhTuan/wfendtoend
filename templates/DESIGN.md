# DESIGN: <title>

- **Slug:** `<slug>`
- **Template:** v2
- **Status:** draft | approved
- **Date:** `<YYYY-MM-DD>`
- **Owner:** `<name>`
- **SPEC:** `artifacts/specs/<slug>.md`
- **ADRs:** none | `docs/adr/NNNN-….md`

<!--
HOW TO FILL — the technical answer to the approved SPEC (standard and full profiles; lite has no DESIGN).
Structure follows a design doc / arc42: context → building blocks → runtime → data → cross-cutting → decisions.
Markers: [S F] standard+full, [F] full only, [opt] may stay empty. Non-core sections may be `n/a — <why>`.
Cite SPEC ids (FR, NFR, BR, UC, AC, SCR, EC) wherever a design choice serves them.
Diagrams: ```mermaid blocks. System context = flowchart (C4-style); Key flows = one sequenceDiagram per
use case behind a Must FR. Lint: python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only design
Worked example: ${CLAUDE_PLUGIN_ROOT}/templates/examples/designs/team-invites.md
-->

## Summary [S F]

`<Five lines: what we build, the main technical approach, the riskiest part, and what is deliberately left out.>`

## Design drivers [S F]

<!-- The SPEC items that shape the design most: Must FRs, every NFR, hard BRs, constraints. -->

| Driver | SPEC id | Design response |
|--------|---------|-----------------|
| `<p95 < 300 ms>` | NFR1 | `<index on …, no N+1>` |

## Current state [S F]

`<What exists today in the code: modules, tables, endpoints this touches (paths). What will not change.>`

## System context [S F]

```mermaid
flowchart LR
  user([<Actor>]) --> app[<This system>]
  app --> ext[(<External system>)]
```

`<One line per arrow that is not obvious: protocol, trust boundary.>`

## Components [S F]

| Component | Responsibility | New / changed | Path | Interface |
|-----------|----------------|---------------|------|-----------|
| `<InvitationService>` | `<create, accept, revoke>` | new | `<src/invites/service.ts>` | `<invite(email, role)>` |

## Key flows [S F]

<!-- One sequenceDiagram per use case behind a Must FR. Name the UC in the heading. Show the error branch. -->

### UC1 — `<name>`

```mermaid
sequenceDiagram
  actor A as <Actor>
  participant API
  participant DB
  A->>API: <request>
  API->>DB: <write>
  API-->>A: <response>
```

## Data design [S F]

<!-- Schema changes as DDL or a table; indexes; constraints; migration (expand → migrate → contract); backfill. -->

| Table | Column | Type | Null | Default | Index / constraint |
|-------|--------|------|------|---------|--------------------|
| `<table>` | `<column>` | `<type>` | no | `<…>` | `<unique (a, b)>` |

- **Migration:** `<file, reversible? yes/no, lock risk>`

## API & event contracts [S F]

<!-- One block per endpoint / event. Every error the SPEC promises must appear here. -->

### `<METHOD /path>`

- **Auth:** `<who may call; role check>`
- **Request:** `<fields, types, validation>`
- **Response:** `<status + body>`
- **Errors:** `<400 …, 403 …, 409 …, 429 …>`
- **Idempotency / pagination:** `<key or n/a>`
- **FRs:** `<FR1, AC-FR1.2>`

## Concurrency & consistency [S F]

`<Races (double submit, two admins), transactions, locks or unique constraints, retries, ordering, idempotency.>`

## Error handling [S F]

| Failure | Detected by | Response to user | System action |
|---------|-------------|------------------|---------------|
| `<email provider down>` | `<timeout 5 s>` | `<"invitation saved, email retrying">` | `<retry queue 3×>` |

## Security design [S F]

- **Authentication:** `<how the caller is identified>`
- **Authorization points:** `<where each permission in the SPEC matrix is enforced (path:function)>`
- **Input validation / output encoding:** `<…>`
- **Secrets / tokens:** `<generation, storage (hashed?), expiry>`

<!-- STRIDE table: required for the full profile or a sensitive surface; recommended otherwise. -->

| Threat (STRIDE) | Where | Mitigation |
|-----------------|-------|------------|
| Spoofing | `<…>` | `<…>` |
| Tampering | `<…>` | `<…>` |
| Repudiation | `<…>` | `<audit log>` |
| Information disclosure | `<…>` | `<…>` |
| Denial of service | `<…>` | `<rate limit>` |
| Elevation of privilege | `<…>` | `<…>` |

## Observability [S F]

| Signal | Kind | Where | Alert / used for |
|--------|------|-------|------------------|
| `<invites_sent_total>` | metric | `<service>` | `<dashboard, alert on error rate > 5 %>` |

## Performance & capacity [F]

`<Expected volume, hot paths, budgets per NFR, how measured.>`

## Configuration & flags [F]

| Key | Default | Where set | Purpose |
|-----|---------|-----------|---------|
| `<INVITE_TTL_DAYS>` | `<7>` | `<env>` | `<BR1>` |

## Alternatives considered [S F]

| Option | Pros | Cons | Why not chosen |
|--------|------|------|----------------|
| `<option B>` | `<…>` | `<…>` | `<concrete reason>` |

## Test strategy [S F]

<!-- Every FR (except Won't) appears in the mapping. Name the level and the test file or command. -->

| Level | Scope | Tool / command |
|-------|-------|----------------|
| unit | `<pure rules: BR1 expiry>` | `<npm test -- invites>` |
| integration | `<API + DB>` | `<…>` |
| e2e / manual | `<SCR1 states>` | `<…>` |

| FR / AC | Test level | Test |
|---------|------------|------|
| FR1 (AC-FR1.1, AC-FR1.2) | integration | `<test/invites.api.test.ts: "rejects duplicate">` |

## Rollout & rollback [S F]

- **Rollout:** `<flag, migration order, deploy steps>`
- **Rollback:** `<command or flag off; data left behind and whether it is safe>`

## Open questions [S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## ADR links [F]

- `<docs/adr/NNNN-title.md — decision in one line, or "none: no hard-to-reverse decision">`

## Approval [opt]

- **Approved by:** `<name>`
- **Date:** `<YYYY-MM-DD>`
- **Notes:** `<conditions, or "none">`
