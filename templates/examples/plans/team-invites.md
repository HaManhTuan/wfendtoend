# PLAN: Invite teammates to a workspace

- **Slug:** `team-invites`
- **Template:** v2
- **Status:** approved
- **Owner:** Example Owner
- **SPEC:** `artifacts/specs/team-invites.md`
- **DESIGN:** `artifacts/designs/team-invites.md`

## Objective [L S F]

Deliver FR1–FR6 with BR1–BR5 and NFR1–NFR5 from the approved SPEC, behind the `INVITES_ENABLED` flag; FR7 stays out.

## Inputs [L S F]

| Input | Path | Status |
|-------|------|--------|
| SPEC | `artifacts/specs/team-invites.md` | approved |
| DESIGN | `artifacts/designs/team-invites.md` | approved |
| Spec review | `artifacts/reviews/team-invites-spec-review.md` | round 2, no open blocker |

## Current state [S F]

Memberships, plans and the mail queue exist (`src/workspaces/`, `src/mail/queue.ts`). Sign-up exists and only gains a locked-email option. Nothing is rewritten.

## Milestones [F]

| Milestone | Steps | Demo / exit criterion |
|-----------|-------|-----------------------|
| M1 API complete | S1–S5 | invite, accept, revoke, resend and list work through curl |
| M2 UI and flag on | S6–S7 | internal workspace invites a teammate end to end |

## Traceability [L S F]

| Requirement | Plan step | Ticket | Test |
|-------------|-----------|--------|------|
| FR1 | S2 | T2 | TC-T2.1 – TC-T2.6 |
| FR2 | S3 | T3 | TC-T3.1, TC-T3.2 |
| FR3 | S4 | T4 | TC-T4.1 – TC-T4.4 |
| FR4 | S5 | T5 | TC-T5.1, TC-T5.2 |
| FR5 | S5 | T5 | TC-T5.3, TC-T5.4 |
| FR6 | S5 | T5 | TC-T5.5 |
| BR1 | S3 | T3 | TC-T3.2 |
| BR2 | S2 | T2 | TC-T2.4 |
| BR3 | S1, S2 | T1, T2 | TC-T1.2, TC-T2.5 |
| BR4 | S2 | T2 | TC-T2.2, TC-T2.6 |
| BR5 | S4, S5 | T4, T5 | TC-T4.2, TC-T5.5 |
| NFR1 | S2 | T2 | `k6 run perf/invites.js` (p95 < 300 ms) |
| NFR2 | S3 | T3 | TC-T3.3 |
| NFR3 | S1, S3 | T1, T3 | TC-T1.1, TC-T3.4 |
| NFR4 | S6 | T6 | TC-T6.3 |
| NFR5 | S7 | T7 | TC-T7.1 |

## Work breakdown [L S F]

### S1 — Create the invitations table

- **Covers:** BR3, NFR3
- **Kind:** migration
- **Depends on:** —
- **Files:** `migrations/2026_11_24_invitations.sql`, `src/invites/repo.ts`, `test/invites/repo.test.ts`
- **Change:** table, enums and indexes from DESIGN "Data design"; repo with typed queries.
- **Tests:** `repo.test.ts` "second pending row for the same email fails", "token_hash is unique"
- **Run:** `npm run migrate && npm test -- invites/repo`
- **Expected:** exit 0; migration down then up is clean
- **Size:** S

### S2 — Invite endpoint with permission, seat and duplicate rules

- **Covers:** FR1, AC-FR1.1, AC-FR1.2, AC-FR1.3, AC-FR1.4, AC-FR1.5, AC-FR1.6, BR2, BR3, BR4, NFR1
- **Kind:** behavior
- **Depends on:** S1
- **Files:** `src/invites/service.ts`, `src/invites/routes.ts`, `test/invites/api.test.ts`, `perf/invites.js`
- **Change:** `POST /workspaces/{id}/invitations` per the contract; transaction with workspace lock.
- **Tests:** `api.test.ts` invite cases TC-T2.1 – TC-T2.6 written first
- **Run:** `npm test -- invites/api`
- **Expected:** exit 0; the six cases failed before the route existed
- **Size:** M

### S3 — Invitation email with a hashed single-use token

- **Covers:** FR2, AC-FR2.1, AC-FR2.2, BR1, NFR2, NFR3
- **Kind:** behavior
- **Depends on:** S2
- **Files:** `src/invites/service.ts`, `src/mail/templates/invitation.tsx`, `src/invites/expire-job.ts`, `test/invites/api.test.ts`
- **Change:** token generation, enqueue, expiry job.
- **Tests:** TC-T3.1 – TC-T3.4 with a frozen clock and a failing mail stub
- **Run:** `npm test -- invites`
- **Expected:** exit 0
- **Size:** S

### S4 — Accept flow including sign-up with a locked email

- **Covers:** FR3, AC-FR3.1, AC-FR3.2, AC-FR3.3, AC-FR3.4, BR5
- **Kind:** behavior
- **Depends on:** S3
- **Files:** `src/invites/service.ts`, `src/invites/routes.ts`, `src/auth/signup.ts`, `test/invites/accept.test.ts`
- **Change:** `POST /invitations/accept`; sign-up accepts `lockedEmail`.
- **Tests:** TC-T4.1 – TC-T4.4
- **Run:** `npm test -- invites/accept auth/signup`
- **Expected:** exit 0
- **Size:** M

### S5 — Revoke, resend and list pending

- **Covers:** FR4, FR5, FR6, AC-FR4.1, AC-FR4.2, AC-FR5.1, AC-FR5.2, AC-FR6.1, BR5
- **Kind:** behavior
- **Depends on:** S3
- **Files:** `src/invites/service.ts`, `src/invites/routes.ts`, `test/invites/api.test.ts`
- **Change:** three endpoints per the contract.
- **Tests:** TC-T5.1 – TC-T5.5
- **Run:** `npm test -- invites/api`
- **Expected:** exit 0
- **Size:** S

### S6 — Screens SCR1–SCR3

- **Covers:** FR1, FR3, FR4, FR5, NFR4
- **Kind:** behavior
- **Depends on:** S4, S5
- **Files:** `web/src/invites/InviteDialog.tsx`, `web/src/invites/PendingList.tsx`, `web/src/invites/AcceptPage.tsx`, `e2e/invites.spec.ts`
- **Change:** dialog, list and accept page with every state in the SPEC screen table.
- **Tests:** `e2e/invites.spec.ts` TC-T6.1 – TC-T6.3
- **Run:** `npx playwright test invites`
- **Expected:** exit 0; axe reports 0 violations
- **Size:** M

### S7 — Metrics, alert and flag

- **Covers:** NFR5
- **Kind:** observability
- **Depends on:** S3
- **Files:** `src/invites/metrics.ts`, `ops/alerts/invites.yaml`, `src/config.ts`
- **Change:** three counters, the alert rule, `INVITES_ENABLED`.
- **Tests:** TC-T7.1
- **Run:** `npm test -- invites/metrics`
- **Expected:** exit 0
- **Size:** XS

## Order & critical path [S F]

```mermaid
flowchart LR
  S1 --> S2 --> S3
  S3 --> S4 --> S6
  S3 --> S5 --> S6
  S3 --> S7
```

Migration first (S1) because every step reads the table. S4, S5 and S7 can run in parallel after S3. Critical path: S1 → S2 → S3 → S4 → S6.

## Environments & prerequisites [S F]

- **Local:** Postgres 15 via `docker compose up db`; `MAIL_TRANSPORT=memory` captures emails in tests.
- **Test data / accounts:** seed workspace W with an owner, an admin, a member and a 10-seat plan (`npm run seed:invites`).
- **Access / secrets needed:** none.

## Definition of Done [L S F]

- [ ] Every AC in the SPEC has a passing test listed in `artifacts/reviews/team-invites-verify.md`
- [ ] `npm run lint && npm run typecheck && npm test && npx playwright test invites` exit 0
- [ ] Migration applied on staging; `INVITES_ENABLED=false` by default; metrics visible on the dashboard

## Risks [L S F]

| Risk | Likelihood | Impact | Mitigation | Owner | Plan step |
|------|------------|--------|------------|-------|-----------|
| Seat limit exceeded under concurrency | M | H | workspace row lock; concurrency test TC-T2.4 | Example Owner | S2 |
| Forwarded link used by someone else | M | H | email match on accept; TC-T4.3 | Example Owner | S4 |
| Email provider outage | M | M | queue retries; failure alert | Example Owner | S3, S7 |
| Rollback | L | M | `INVITES_ENABLED=false`; table left in place | Example Owner | S7 |

## Won't do [S F]

- CSV bulk invite (FR7) — trigger: more than 10 % of workspaces exceed 50 members.

## Open questions [L S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## Approval [opt]

- **Approved by:** Example Owner
- **Date:** 2026-11-24
