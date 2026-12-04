# Tickets: Invite teammates to a workspace

- **Slug:** `team-invites`
- **Template:** v2
- **Plan:** `artifacts/plans/team-invites.md`
- **SPEC:** `artifacts/specs/team-invites.md`

## Dependency graph [L S F]

```mermaid
flowchart LR
  T1 --> T2 --> T3
  T3 --> T4 --> T6
  T3 --> T5 --> T6
  T3 --> T7
```

## Ready frontier [L S F]

Tickets whose **Blocked by** are all done:

- T1

## Tickets [L S F]

### T1 — Create the invitations table

- **Kind:** migration
- **Priority:** Must
- **Size:** S
- **Covers:** BR3, NFR3
- **Goal:** The database can hold invitations with at most one pending row per email and only a hash of each token.
- **Acceptance criteria:**
  - A second pending row for the same workspace and email (any case) is rejected by the database.
  - The migration runs down and up cleanly.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T1.1 | positive | insert an invitation with a 64-char token_hash | row stored; no raw token column exists | integration |
  | TC-T1.2 | negative | two pending rows for `bo@example.com` and `Bo@Example.com` in W | second insert fails with 23505 | integration |

- **Out of scope:** service logic, endpoints.
- **Files:** `migrations/2026_11_24_invitations.sql`, `src/invites/repo.ts`, `test/invites/repo.test.ts`
- **Verify:** `npm run migrate && npm test -- invites/repo` exits 0
- **Edge cases:** EC2
- **Blocked by:** —
- **Blocks:** T2
- **Parallel?** no
- **Status:** todo

### T2 — Invite a teammate through the API

- **Kind:** behavior
- **Priority:** Must
- **Size:** M
- **Covers:** FR1, AC-FR1.1, AC-FR1.2, AC-FR1.3, AC-FR1.4, AC-FR1.5, AC-FR1.6, BR2, BR3, BR4, NFR1
- **Goal:** An owner or admin can invite one email with a role, and the seat, duplicate and role rules always hold.
- **Acceptance criteria:**
  - AC-FR1.1 – AC-FR1.6 from the SPEC.
  - Given two concurrent invites for the last free seat, when both commit, then exactly one succeeds.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T2.1 | positive | admin invites `bo@example.com` as member, 4/10 seats | 201, pending row, 1 email queued | integration |
  | TC-T2.2 | negative | member calls the endpoint | 403, no row | integration |
  | TC-T2.3 | negative | `Bo@Example.com` is already a member | 409, no row | integration |
  | TC-T2.4 | negative | 10/10 seats; also two parallel invites at 9/10 | 422; exactly one of the parallel pair succeeds | integration |
  | TC-T2.5 | edge | pending invitation exists for the email | 200 with the same id, no second email | integration |
  | TC-T2.6 | negative | admin invites as admin | 403 "Only owners can invite admins" | integration |

- **Out of scope:** sending the email (T3), UI (T6).
- **Files:** `src/invites/service.ts`, `src/invites/routes.ts`, `test/invites/api.test.ts`, `perf/invites.js`
- **Verify:** `npm test -- invites/api` exits 0; `k6 run perf/invites.js` p95 < 300 ms
- **Edge cases:** EC1, EC2, EC5
- **Blocked by:** T1
- **Blocks:** T3
- **Parallel?** no
- **Status:** todo

### T3 — Email a single-use link that expires

- **Kind:** behavior
- **Priority:** Must
- **Size:** S
- **Covers:** FR2, AC-FR2.1, AC-FR2.2, BR1, NFR2, NFR3
- **Goal:** The invitee receives a link that works for 7 days, and the invitation survives a mail outage.
- **Acceptance criteria:**
  - AC-FR2.1, AC-FR2.2 from the SPEC.
  - The raw token appears in the email only, never in the database or logs.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T3.1 | positive | invite created | one email in the memory transport with a 43-char base64url token | integration |
  | TC-T3.2 | negative | clock moved 8 days ahead, expiry job ran | invitation expired; link answers 410 expired | integration |
  | TC-T3.3 | edge | mail stub fails twice then succeeds | invitation stored; email sent on the third try | integration |
  | TC-T3.4 | negative | grep the DB row and request logs for the token | not found; only its SHA-256 | integration |

- **Out of scope:** accept endpoint (T4).
- **Files:** `src/invites/service.ts`, `src/mail/templates/invitation.tsx`, `src/invites/expire-job.ts`, `test/invites/api.test.ts`
- **Verify:** `npm test -- invites` exits 0
- **Edge cases:** EC4
- **Blocked by:** T2
- **Blocks:** T4, T5, T7
- **Parallel?** no
- **Status:** todo

### T4 — Accept an invitation, with sign-up for new users

- **Kind:** behavior
- **Priority:** Must
- **Size:** M
- **Covers:** FR3, AC-FR3.1, AC-FR3.2, AC-FR3.3, AC-FR3.4, BR5
- **Goal:** The right person, and only that person, joins with the invited role from the link.
- **Acceptance criteria:**
  - AC-FR3.1 – AC-FR3.4 from the SPEC.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T4.1 | positive | signed in as `bo@example.com`, valid token | 200, membership with role member, invitation accepted | integration |
  | TC-T4.2 | negative | same token a second time | 410 used, one membership | integration |
  | TC-T4.3 | negative | signed in as `other@example.com` | 403, nothing created | integration |
  | TC-T4.4 | edge | no account | sign-up with locked email, then membership | e2e |

- **Out of scope:** accept page styling (T6).
- **Files:** `src/invites/service.ts`, `src/invites/routes.ts`, `src/auth/signup.ts`, `test/invites/accept.test.ts`
- **Verify:** `npm test -- invites/accept auth/signup` exits 0
- **Edge cases:** EC3
- **Blocked by:** T3
- **Blocks:** T6
- **Parallel?** yes
- **Status:** todo

### T5 — Revoke, resend and list pending invitations

- **Kind:** behavior
- **Priority:** Must
- **Size:** S
- **Covers:** FR4, FR5, FR6, AC-FR4.1, AC-FR4.2, AC-FR5.1, AC-FR5.2, AC-FR6.1, BR5
- **Goal:** Admins keep control of invitations that are still open.
- **Acceptance criteria:**
  - AC-FR4.1, AC-FR4.2, AC-FR5.1, AC-FR5.2, AC-FR6.1 from the SPEC.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T5.1 | positive | pending invitation, admin revokes | 204; link answers 410 revoked; seat freed | integration |
  | TC-T5.2 | negative | invitation already accepted, admin revokes | 409, membership unchanged | integration |
  | TC-T5.3 | positive | three pending invitations | list of three, soonest expiry first | integration |
  | TC-T5.4 | negative | member requests the list | 403 | integration |
  | TC-T5.5 | positive | resend a 5-day-old invitation | new email; old token answers 404 invalid link; expiry now + 7 days | integration |

- **Out of scope:** UI (T6).
- **Files:** `src/invites/service.ts`, `src/invites/routes.ts`, `test/invites/api.test.ts`
- **Verify:** `npm test -- invites/api` exits 0
- **Edge cases:** EC3
- **Blocked by:** T3
- **Blocks:** T6
- **Parallel?** yes
- **Status:** todo

### T6 — Invite dialog, pending list and accept page

- **Kind:** behavior
- **Priority:** Must
- **Size:** M
- **Covers:** FR1, FR3, FR4, FR5, NFR4
- **Goal:** Owners and admins use the feature without the API; invitees see a clear page for every link state.
- **Acceptance criteria:**
  - Every state in the SPEC screen table (SCR1–SCR3) renders.
  - axe reports 0 violations; the dialog works by keyboard only.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T6.1 | positive | admin invites through the dialog | row appears in the pending list | e2e |
  | TC-T6.2 | negative | expired, revoked, used and wrong-account links | the matching explanation page | e2e |
  | TC-T6.3 | edge | keyboard-only invite, axe scan | completes; 0 violations | e2e |

- **Out of scope:** email template design.
- **Files:** `web/src/invites/InviteDialog.tsx`, `web/src/invites/PendingList.tsx`, `web/src/invites/AcceptPage.tsx`, `e2e/invites.spec.ts`
- **Verify:** `npx playwright test invites` exits 0
- **Edge cases:** none
- **Blocked by:** T4, T5
- **Blocks:** —
- **Parallel?** no
- **Status:** todo

### T7 — Metrics, alert and rollout flag

- **Kind:** observability
- **Priority:** Must
- **Size:** XS
- **Covers:** NFR5
- **Goal:** Operators see sends, accepts and email failures, and can switch the feature off.
- **Acceptance criteria:**
  - The three counters increment in tests; the alert rule file validates.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T7.1 | positive | one invite, one accept, one failed email | each counter is 1 | unit |
  | TC-T7.2 | negative | `INVITES_ENABLED=false` | invite endpoint answers 404 | integration |

- **Out of scope:** dashboards beyond the three counters.
- **Files:** `src/invites/metrics.ts`, `ops/alerts/invites.yaml`, `src/config.ts`
- **Verify:** `npm test -- invites/metrics` exits 0
- **Edge cases:** none
- **Blocked by:** T3
- **Blocks:** —
- **Parallel?** yes
- **Status:** todo
