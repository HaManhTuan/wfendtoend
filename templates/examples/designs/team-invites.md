# DESIGN: Invite teammates to a workspace

- **Slug:** `team-invites`
- **Template:** v2
- **Status:** approved
- **Date:** `2026-11-23`
- **Owner:** Example Owner
- **SPEC:** `artifacts/specs/team-invites.md`
- **ADRs:** `docs/adr/0007-hashed-invitation-tokens.md`

## Summary [S F]

A new `invitations` table and an `InvitationService` behind five HTTP endpoints. Creating an invitation is one transaction that checks seats and duplicates; the email goes through the existing mail queue, so the API never waits for the provider. Tokens are random, sent once, and stored only as a SHA-256 hash. The riskiest part is the accept flow (it grants membership), so it has its own key flow, a STRIDE table and the strictest tests. CSV import (FR7) is left out.

## Design drivers [S F]

| Driver | SPEC id | Design response |
|--------|---------|-----------------|
| Seat limit must hold under concurrent invites | BR2, EC1 | seat count and insert in one transaction with `SELECT … FOR UPDATE` on the workspace row |
| One pending invitation per email | BR3, AC-FR1.5 | unique partial index `(workspace_id, email) WHERE status = 'pending'` |
| Link grants membership | FR3, NFR3, AC-FR3.3 | hashed single-use token + email match against the signed-in user |
| Fast invite API | NFR1 | email queued, not sent inline; one indexed query per check |
| Email provider outages | NFR2 | existing mail queue retries 3× with backoff |
| Accessible UI | NFR4 | dialog built on the existing accessible `Modal` component; axe in e2e |
| Observable sending | NFR5 | three counters + one alert rule |

## Current state [S F]

Workspaces and memberships live in `src/workspaces/` (`WorkspaceRepo`, `MembershipRepo`). Seats come from `plans.seat_limit`. Emails are enqueued with `mailQueue.enqueue(template, to, data)` in `src/mail/queue.ts`, which already retries. Sign-up is `src/auth/signup.ts`. None of these change shape; we add a module beside them.

## System context [S F]

```mermaid
flowchart LR
  admin([Owner / Admin]) -->|HTTPS, session cookie| web[Web client]
  invitee([Invitee]) -->|opens link| web
  web -->|JSON API| api[App API]
  api --> db[(Postgres)]
  api -->|enqueue| mq[Mail queue]
  mq -->|SMTP API| mail[(Mail provider)]
  mail -->|email with link| invitee
```

The only new trust boundary is the emailed link: it crosses the mail provider and the invitee's mailbox.

## Components [S F]

| Component | Responsibility | New / changed | Path | Interface |
|-----------|----------------|---------------|------|-----------|
| InvitationService | invite, accept, revoke, resend, list; enforces BR1–BR5 | new | `src/invites/service.ts` | `invite(actor, ws, email, role)`, `accept(user, token)`, `revoke(actor, id)`, `resend(actor, id)`, `listPending(actor, ws)` |
| InvitationRepo | SQL for `invitations` | new | `src/invites/repo.ts` | typed queries |
| Invitation routes | HTTP mapping, auth, error codes | new | `src/invites/routes.ts` | five endpoints below |
| Expiry job | marks pending past `expires_at` as expired | new | `src/invites/expire-job.ts` | hourly cron |
| Invite dialog, pending list, accept page | SCR1–SCR3 | new | `web/src/invites/*` | React components |
| Sign-up | accept prefilled locked email | changed | `src/auth/signup.ts` | `signup({ email, lockedEmail })` |

## Key flows [S F]

### UC1 — Invite a teammate (FR1, FR2)

```mermaid
sequenceDiagram
  actor A as Admin
  participant API as Invitation routes
  participant S as InvitationService
  participant DB as Postgres
  participant Q as Mail queue
  A->>API: POST /workspaces/W/invitations {email, role}
  API->>S: invite(actor, W, email, role)
  S->>S: BR4 role check (403 on fail)
  S->>DB: BEGIN; lock workspace W; count members + pending
  alt seats full (BR2)
    S-->>API: 422 Seat limit reached
  else pending exists (BR3)
    S-->>API: 200 existing invitation
  else new
    S->>DB: INSERT invitation (token_hash, expires_at = now + 7d); COMMIT
    S->>Q: enqueue invitation email with raw token
    S-->>API: 201 invitation
  end
  API-->>A: response
```

### UC2 — Accept an invitation (FR3)

```mermaid
sequenceDiagram
  actor I as Invitee
  participant Web as Accept page
  participant API as Invitation routes
  participant S as InvitationService
  participant DB as Postgres
  I->>Web: open /invite?token=…
  Web->>API: POST /invitations/accept {token}
  API->>S: accept(user, token)
  S->>DB: SELECT … WHERE token_hash = sha256(token) FOR UPDATE
  alt unknown token
    S-->>API: 404 invalid link
  else not pending or expired
    S-->>API: 410 with reason (expired / revoked / used)
  else signed-in email differs
    S-->>API: 403 sign in as invited email
  else ok
    S->>DB: INSERT membership; UPDATE invitation SET status = accepted
    S-->>API: 200 workspace id
  end
  API-->>Web: result
```

### UC3 — Revoke a pending invitation (FR4)

```mermaid
sequenceDiagram
  actor A as Admin
  participant API as Invitation routes
  participant S as InvitationService
  participant DB as Postgres
  A->>API: POST /workspaces/W/invitations/{inv}/revoke
  API->>S: revoke(actor, inv)
  S->>DB: UPDATE invitations SET status = revoked WHERE id = inv AND status = pending
  alt 0 rows updated
    S-->>API: 409 Already accepted / not pending
  else 1 row
    S-->>API: 204
  end
```

## Data design [S F]

| Table | Column | Type | Null | Default | Index / constraint |
|-------|--------|------|------|---------|--------------------|
| invitations | id | uuid | no | gen_random_uuid() | primary key |
| invitations | workspace_id | uuid | no | | FK workspaces, index |
| invitations | email | citext | no | | unique `(workspace_id, email) WHERE status = 'pending'` |
| invitations | role | invitation_role | no | | enum admin, member |
| invitations | token_hash | char(64) | no | | unique |
| invitations | status | invitation_status | no | 'pending' | enum pending, accepted, revoked, expired |
| invitations | invited_by | uuid | no | | FK users |
| invitations | expires_at | timestamptz | no | | index for the expiry job |
| invitations | accepted_at | timestamptz | yes | | |

- **Migration:** `migrations/2026_11_24_invitations.sql`, additive (new table and enums), reversible with `DROP TABLE invitations; DROP TYPE …`. No lock on existing tables.

## API & event contracts [S F]

### `POST /workspaces/{id}/invitations`

- **Auth:** session; actor must be owner or admin of `{id}`; admin may only send `role = member` (BR4).
- **Request:** `{ "email": string (RFC 5322, ≤ 254), "role": "admin" | "member" }`
- **Response:** `201 { id, email, role, status, expiresAt }`, or `200` with the existing pending invitation (BR3).
- **Errors:** `400` invalid email or role; `403` not allowed (AC-FR1.2, AC-FR1.6); `409` already a member (AC-FR1.3); `422` seat limit (AC-FR1.4).
- **Idempotency / pagination:** naturally idempotent per email through BR3.
- **FRs:** FR1, FR2

### `GET /workspaces/{id}/invitations?status=pending`

- **Auth:** owner or admin (AC-FR5.2).
- **Response:** `200 [{ id, email, role, invitedBy, expiresAt }]` sorted by `expiresAt` ascending; max 200 rows (seat limits keep it small).
- **Errors:** `403`.
- **FRs:** FR5

### `POST /workspaces/{id}/invitations/{inv}/revoke` and `…/resend`

- **Auth:** owner or admin.
- **Response:** revoke `204`; resend `200 { expiresAt }` with a new token emailed (BR1, BR5).
- **Errors:** `404` unknown invitation; `409` not pending (AC-FR4.2).
- **FRs:** FR4, FR6

### `POST /invitations/accept`

- **Auth:** session required; anonymous callers are redirected to sign-up with the email locked (AC-FR3.4).
- **Request:** `{ "token": string }`
- **Response:** `200 { workspaceId }`
- **Errors:** `403` signed-in email differs (AC-FR3.3); `404` unknown token, e.g. replaced by a resend (AC-FR6.1); `410 { reason: expired | revoked | used }` (AC-FR2.2, AC-FR3.2).
- **FRs:** FR3

## Concurrency & consistency [S F]

Invite runs in one transaction that locks the workspace row, so two concurrent invites cannot both take the last seat (BR2) and the unique partial index catches a duplicate email (EC1) — on a unique violation the service re-reads and returns the existing invitation. Accept locks the invitation row (`FOR UPDATE`); revoke is a conditional update on `status = 'pending'`, so a revoke/accept race has exactly one winner (EC3).

## Error handling [S F]

| Failure | Detected by | Response to user | System action |
|---------|-------------|------------------|---------------|
| Mail provider down | queue send error | invite succeeds; pending list shows "email retrying" | queue retries 3× in 15 min, then `invite_email_failures_total` +1 (NFR2, NFR5) |
| Unique violation on insert | Postgres 23505 | 200 with the existing invitation | re-read, no second email |
| Token not found or not pending | accept query | 410 page with the reason | none |
| Expiry job fails | job error log | none | next hourly run catches up; accept also checks `expires_at` itself |

## Security design [S F]

- **Authentication:** existing session cookie; accept requires a session whose verified email equals the invitation email.
- **Authorization points:** `InvitationService.invite` (BR4 role rule), `assertWorkspaceAdmin` in every workspace-scoped route, email match in `InvitationService.accept`.
- **Input validation / output encoding:** email validated and normalized (citext); role from an enum; React escapes output.
- **Secrets / tokens:** 32 random bytes from `crypto.randomBytes`, base64url in the link, SHA-256 stored (NFR3); invalidated on accept, revoke, resend, expiry (BR5). See ADR 0007.

| Threat (STRIDE) | Where | Mitigation |
|-----------------|-------|------------|
| Spoofing | someone with a forwarded link | email must match the signed-in verified account (AC-FR3.3) |
| Tampering | role in the request | role checked server-side against the actor (BR4) |
| Repudiation | who invited whom | `invited_by` stored; audit log entry on invite, revoke, accept |
| Information disclosure | token in DB dump or logs | only the hash stored; token stripped from request logs |
| Denial of service | invite spam | 30 invites per workspace per hour rate limit; seat limit bounds pending rows |
| Elevation of privilege | admin inviting an admin | 403 (AC-FR1.6) |

## Observability [S F]

| Signal | Kind | Where | Alert / used for |
|--------|------|-------|------------------|
| `invites_sent_total{role}` | counter | InvitationService | success metric denominator |
| `invite_accept_total` | counter | InvitationService | success metric numerator |
| `invite_email_failures_total` | counter | mail queue hook | alert when > 5 % of sends over 15 min (NFR5) |
| audit log `invitation.*` | log | service | support investigations |

## Performance & capacity [F]

n/a — standard profile; NFR1 budget is covered by the k6 check in the test strategy.

## Configuration & flags [F]

| Key | Default | Where set | Purpose |
|-----|---------|-----------|---------|
| `INVITES_ENABLED` | false | env | rollout flag |
| `INVITE_TTL_DAYS` | 7 | env | BR1 |

## Alternatives considered [S F]

| Option | Pros | Cons | Why not chosen |
|--------|------|------|----------------|
| Signed JWT link, no table | no new table | cannot revoke (FR4) or list (FR5) | breaks Must FR4 |
| Store the raw token | simpler lookup | a DB leak grants memberships | violates NFR3 |
| Create the user account at invite time | accept is one click | ghost accounts, GDPR exposure for people who never accept | more risk than value |

## Test strategy [S F]

| Level | Scope | Tool / command |
|-------|-------|----------------|
| unit | BR1 expiry math, BR4 role rule, token hashing | `npm test -- invites/unit` |
| integration | five endpoints against Postgres, concurrency cases | `npm test -- invites/api` |
| e2e | SCR1–SCR3 states, axe | `npx playwright test invites` |
| performance | NFR1 | `k6 run perf/invites.js` |

| FR / AC | Test level | Test |
|---------|------------|------|
| FR1 (AC-FR1.1 – AC-FR1.6) | integration | `test/invites/api.test.ts` "invite …" cases incl. 403/409/422 and duplicate |
| FR2 (AC-FR2.1, AC-FR2.2) | integration | `test/invites/api.test.ts` "email queued", "expired link" with a frozen clock |
| FR3 (AC-FR3.1 – AC-FR3.4) | integration + e2e | `test/invites/accept.test.ts`, `e2e/invites.spec.ts` "wrong account", "sign-up locked email" |
| FR4 (AC-FR4.1, AC-FR4.2) | integration | `test/invites/api.test.ts` "revoke", "revoke after accept → 409" |
| FR5 (AC-FR5.1, AC-FR5.2) | integration | `test/invites/api.test.ts` "list pending" |
| FR6 (AC-FR6.1) | integration | `test/invites/api.test.ts` "resend rotates token" |

## Rollout & rollback [S F]

- **Rollout:** run the migration; deploy with `INVITES_ENABLED=false`; enable for internal workspaces, then everyone after one day without alerts.
- **Rollback:** set `INVITES_ENABLED=false` (hides UI, API returns 404). The table can stay; pending invitations simply stop working.

## Open questions [S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## ADR links [F]

- `docs/adr/0007-hashed-invitation-tokens.md` — store only a SHA-256 hash of invitation tokens.

## Approval [opt]

- **Approved by:** Example Owner
- **Date:** 2026-11-24
- **Notes:** none
