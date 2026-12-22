# SPEC: Invite teammates to a workspace

- **Slug:** `team-invites`
- **Template:** v2
- **Interview:** v2
- **Profile:** standard
- **Status:** approved
- **Date:** `2026-11-21`
- **Owner:** Example Owner
- **Supersedes:** none
- **Research:** `artifacts/research/team-invites.md`

## Problem & context [L S F]

Workspace owners cannot add teammates themselves. They open a support ticket (about 25 a month, Q1) and wait a day on average while support creates the account by hand. The delay stalls onboarding of new customers, and support time grows with every new workspace. Owners need a self-service way to invite people by email, with control over the role each person gets and the seats they use.

## Goals & non-goals [S F]

**Goals**

- G1: an owner or admin can add a teammate in under two minutes without contacting support.
- G2: nobody gains a role or a seat the inviter did not intend.

**Non-goals**

- Single sign-on or domain-based auto-join.
- Changing a member's role after they joined (existing members page already does this).

## Stakeholders & roles [S F]

| Role | Who / how many | Needs from this feature | Served when |
|------|----------------|-------------------------|-------------|
| Owner | 1 per workspace | Invite admins and members, see and revoke pending invitations | Invitee appears in the member list with the intended role |
| Admin | 0–5 per workspace | Invite members | Same as owner, member role only |
| Member | most users | Nothing new; must not be able to invite | Invite controls hidden, API refuses |
| Invitee | external person | Join with one click from an email | Lands in the workspace after sign-in or sign-up |
| Support | 3 agents | Fewer "add user" tickets | Ticket count drops (metric below) |
| Approver | Example Owner (product) | Agree scope and seat rules | Approval recorded below |

## Success metrics [S F]

| Metric | Unit | Baseline | Target | Measured when / how |
|--------|------|----------|--------|---------------------|
| "Add user" support tickets | tickets / month | 25 | ≤ 5 | 30 days after release, helpdesk tag `add-user` |
| Invitations accepted within 7 days | % | unmeasured | ≥ 60 % | 30 days after release, `invite_accept_total / invites_sent_total` |

- **Not success:** many invitations sent but few accepted (spam-like use).

## Scope [L S F]

**In scope**

- Must: invite by email with a role (FR1), emailed single-use link (FR2), accept (FR3), revoke (FR4), list pending invitations where revoke lives (FR5).
- Could: resend an invitation (FR6).

**Out of scope**

- Won't (this iteration): bulk invite by CSV (FR7) — revisit if more than 10 % of workspaces exceed 50 members (Q7).

## Use cases [S F]

### UC1 — Invite a teammate

- **Actor:** Owner or Admin
- **Preconditions:** actor is signed in and belongs to the workspace; a seat is free (BR2).
- **Trigger:** actor clicks "Invite" on the Members page (SCR1).
- **Main flow:**
  1. Actor enters an email and picks a role.
  2. System checks permission (BR4), seats (BR2) and duplicates (BR3), stores a pending invitation and queues the email (FR2).
  3. Actor sees the invitation in the pending list (FR5) with its expiry date.
- **Alternate flows:**
  - 2a. A pending invitation for that email already exists → system returns it; no second email, no second seat (BR3).
- **Exception flows:**
  - 2b. Email already belongs to a member → "Already a member", nothing stored.
  - 2c. No free seat → "Seat limit reached", nothing stored.
  - 2d. Admin picks the admin role → refused (BR4).
- **Postconditions:** one pending invitation exists for that email; one email is queued.

### UC2 — Accept an invitation

- **Actor:** Invitee
- **Preconditions:** invitation is pending and not expired (BR1).
- **Trigger:** invitee opens the link from the email.
- **Main flow:**
  1. Invitee opens the link while signed in with the invited email.
  2. System validates the token (BR5), creates the membership with the invited role and marks the invitation accepted.
  3. Invitee lands on the workspace board.
- **Alternate flows:**
  - 1a. Invitee has no account → sign-up page with the email prefilled and locked; after sign-up, continue at step 2.
- **Exception flows:**
  - 2a. Token expired, revoked or already used → explanation page, nothing created.
  - 2b. Signed in with a different email → "Sign in as the invited address", nothing created.
- **Postconditions:** invitee is a member with the invited role; the link no longer works.

### UC3 — Revoke a pending invitation

- **Actor:** Owner or Admin
- **Preconditions:** invitation is pending.
- **Trigger:** actor clicks "Revoke" in the pending list (SCR2).
- **Main flow:**
  1. Actor confirms the revoke.
  2. System marks the invitation revoked and frees the seat.
  3. Actor sees it gone from the pending list.
- **Alternate flows:**
  - 1a. Actor cancels the confirm dialog → nothing changes.
- **Exception flows:**
  - 2a. Invitation was accepted in the meantime → "Already accepted", membership unchanged.
- **Postconditions:** the link shows "revoked"; the seat is free.

## Functional requirements [L S F]

| ID | Requirement | Priority | Source | Use case |
|----|-------------|----------|--------|----------|
| FR1 | The system shall let an owner or admin invite one email address with a role, subject to BR2, BR3 and BR4. | Must | Q2, Q6 | UC1 |
| FR2 | The system shall email the invitee a single-use link that expires per BR1. | Must | Q3 | UC1 |
| FR3 | The system shall let the invitee accept the link and join with the invited role, signing up first when they have no account. | Must | Q4 | UC2 |
| FR4 | The system shall let an owner or admin revoke a pending invitation. | Must | Q5 | UC3 |
| FR5 | The system shall list pending invitations (email, role, inviter, expiry) to owners and admins. | Must | Q5 | UC3 |
| FR6 | The system shall let an owner or admin resend a pending invitation with a new link and a new expiry. | Could | Q3 | UC1 |
| FR7 | The system shall import invitations from a CSV file. | Won't | Q7 | UC1 |

## Acceptance criteria [L S F]

| ID | FR | Type | Given | When | Then |
|----|----|------|-------|------|------|
| AC-FR1.1 | FR1 | positive | Admin Ana in workspace W (4 of 10 seats used) | she invites `bo@example.com` as member | a pending invitation exists for that email, 5 of 10 seats are used, one email is queued |
| AC-FR1.2 | FR1 | negative | Member Minh in W | he sends `POST /workspaces/W/invitations` | response 403, no invitation stored |
| AC-FR1.3 | FR1 | negative | `bo@example.com` is already a member of W | Ana invites `Bo@Example.com` | response 409 "Already a member", nothing stored |
| AC-FR1.4 | FR1 | negative | W uses 10 of 10 seats (members + pending) | Ana invites a new email | response 422 "Seat limit reached", nothing stored |
| AC-FR1.5 | FR1 | edge | a pending invitation for `bo@example.com` exists | Ana invites `bo@example.com` again | response 200 with the existing invitation, no second email, seats unchanged |
| AC-FR1.6 | FR1 | negative | Admin Ana | she invites `cy@example.com` as admin | response 403 "Only owners can invite admins" |
| AC-FR2.1 | FR2 | positive | Ana invited `bo@example.com` | the mail queue runs | Bo receives one email within 1 minute with a link containing a token |
| AC-FR2.2 | FR2 | negative | an invitation sent 8 days ago | Bo opens its link | page "This invitation has expired", no membership created |
| AC-FR3.1 | FR3 | positive | Bo is signed in as `bo@example.com` and holds a valid link | he opens it | Bo is a member of W with role member; the invitation is accepted |
| AC-FR3.2 | FR3 | negative | Bo already accepted | he opens the same link again | page "This invitation was already used", still one membership |
| AC-FR3.3 | FR3 | negative | Bo is signed in as `other@example.com` | he opens the link | page "Sign in as bo@example.com", nothing created |
| AC-FR3.4 | FR3 | edge | `bo@example.com` has no account | he opens the link | sign-up page with the email prefilled and locked; after sign-up he is a member |
| AC-FR4.1 | FR4 | positive | a pending invitation for Bo | Ana revokes it | invitation is revoked, the seat is free, Bo's link shows "This invitation was revoked" |
| AC-FR4.2 | FR4 | negative | Bo accepted a moment ago | Ana revokes from a stale list | response 409 "Already accepted", membership unchanged |
| AC-FR5.1 | FR5 | positive | three pending invitations | Ana opens the pending list | three rows with email, role, inviter and expiry, soonest expiry first |
| AC-FR5.2 | FR5 | negative | Member Minh | he requests the pending list | response 403 |
| AC-FR6.1 | FR6 | positive | a pending invitation sent 5 days ago | Ana resends it | a new email with a new link; the old link shows "This link is no longer valid"; expiry is 7 days from now |

## Business rules [S F]

| ID | Rule | Applies to | Source |
|----|------|------------|--------|
| BR1 | An invitation expires 7 days after it was last sent. | FR2, FR6 | Q3 |
| BR2 | A new invitation is refused when members plus pending invitations already reach the plan's seat limit; invitations already pending when a plan is downgraded may still be accepted. | FR1 | Q6, assumption A1 |
| BR3 | A workspace has at most one pending invitation per email (case-insensitive); inviting again returns it unchanged, even with another role — to change the role, revoke and invite again. | FR1 | Q6 |
| BR4 | Owners may invite as admin or member; admins may invite members only; members may not invite. | FR1 | Q2 |
| BR5 | A link works once; accept, revoke, resend or expiry invalidates it. | FR2, FR3, FR4, FR6 | Q3 |

## Roles & permissions [S F]

| Action / resource | Owner | Admin | Member | Invitee (link holder) |
|-------------------|-------|-------|--------|-----------------------|
| Invite as member | ✅ | ✅ | ❌ (AC-FR1.2) | ❌ |
| Invite as admin | ✅ | ❌ (AC-FR1.6) | ❌ | ❌ |
| List pending invitations | ✅ | ✅ | ❌ (AC-FR5.2) | ❌ |
| Revoke / resend | ✅ | ✅ | ❌ | ❌ |
| Accept | — | — | — | ✅ own email only (AC-FR3.3) |

## Data requirements [S F]

| Entity | Field | Type | Required | Constraints / validation | Notes |
|--------|-------|------|----------|--------------------------|-------|
| Invitation | id | uuid | yes | primary key | |
| Invitation | workspace_id | uuid | yes | references workspace | |
| Invitation | email | citext(254) | yes | RFC 5322 address; one pending per workspace (BR3) | PII |
| Invitation | role | enum(admin, member) | yes | BR4 | |
| Invitation | token_hash | char(64) | yes | SHA-256 of the token, unique | the token itself is never stored (NFR3) |
| Invitation | status | enum(pending, accepted, revoked, expired) | yes | see state model | |
| Invitation | invited_by | uuid | yes | references user | |
| Invitation | expires_at | timestamptz | yes | sent time + 7 days (BR1) | |
| Invitation | accepted_at | timestamptz | no | set on accept | |

```mermaid
erDiagram
  WORKSPACE ||--o{ INVITATION : has
  USER ||--o{ INVITATION : sends
  WORKSPACE ||--o{ MEMBERSHIP : has
  USER ||--o{ MEMBERSHIP : holds
```

- **Retention / deletion:** non-pending invitations are deleted after 90 days.
- **Migration of existing data:** none (new table).

## State model [F]

```mermaid
stateDiagram-v2
  [*] --> Pending : invite
  Pending --> Pending : resend
  Pending --> Accepted : accept
  Pending --> Revoked : revoke
  Pending --> Expired : expiry job
  Accepted --> [*]
  Revoked --> [*]
  Expired --> [*]
```

| From | Event | Guard | To | Side effects |
|------|-------|-------|----|--------------|
| — | invite | BR2, BR3, BR4 hold | Pending | email queued |
| Pending | resend | actor is owner or admin | Pending | new token, expiry reset (BR1), email queued |
| Pending | accept | token valid, email matches | Accepted | membership created |
| Pending | revoke | actor is owner or admin | Revoked | seat freed |
| Pending | expiry job | now ≥ expires_at | Expired | seat freed |

## Interfaces [S F]

| Kind | Name | Direction | Consumer / provider | FRs |
|------|------|-----------|---------------------|-----|
| API | `POST /workspaces/{id}/invitations` | inbound | web client | FR1 |
| API | `GET /workspaces/{id}/invitations?status=pending` | inbound | web client | FR5 |
| API | `POST /workspaces/{id}/invitations/{inv}/revoke` | inbound | web client | FR4 |
| API | `POST /workspaces/{id}/invitations/{inv}/resend` | inbound | web client | FR6 |
| API | `POST /invitations/accept` | inbound | web client | FR3 |
| Email | invitation email | outbound | mail queue | FR2 |
| Job | expire invitations (hourly) | internal | scheduler | FR2 |

## UI & screens [S F]

| ID | Screen | Roles | States | FRs |
|----|--------|-------|--------|-----|
| SCR1 | Invite dialog on the Members page | Owner, Admin | idle, submitting, error (403/409/422 text), success | FR1 |
| SCR2 | Pending invitations list | Owner, Admin | loading, empty ("No pending invitations"), error, list | FR4, FR5, FR6 |
| SCR3 | Accept invitation page | Invitee | loading, expired, revoked, used, invalid link, wrong account, success redirect | FR3 |

- **Copy that must not change:** none yet.
- **Accessibility:** WCAG 2.1 AA; the invite dialog works with keyboard only (NFR4).

## Non-functional requirements [S F]

| ID | Category | Requirement | Measure / threshold | How verified |
|----|----------|-------------|---------------------|--------------|
| NFR1 | performance | Invite API answers fast; the email is sent asynchronously | p95 < 300 ms at 20 requests/s | k6 script in CI nightly |
| NFR2 | reliability | An invitation is stored even when the mail provider is down; sending retries | 3 retries within 15 min | integration test with a failing mail stub |
| NFR3 | security | Tokens are unguessable and never stored in clear | 32 random bytes; only SHA-256 stored; valid ≤ 7 days | unit test + DB inspection |
| NFR4 | accessibility | Invite dialog and accept page are usable by keyboard and screen reader | WCAG 2.1 AA, 0 axe violations | axe check in e2e |
| NFR5 | operability | Sending and accepting are observable | metrics `invites_sent_total`, `invite_accept_total`, `invite_email_failures_total`; alert above 5 % failures over 15 min | dashboard review at verify |

## Edge cases & failure modes [L S F]

| ID | Case | Expected behavior | Covers |
|----|------|-------------------|--------|
| EC1 | Two admins invite the same email at the same moment | one pending invitation; the second request gets it (unique partial index) | AC-FR1.5 |
| EC2 | Email typed with different case (`Bo@Example.com`) | treated as the same address (citext) | AC-FR1.3 |
| EC3 | Revoke and accept race | the first commit wins; the other gets 409 | AC-FR4.2 |
| EC4 | Mail provider down | invitation stored, email retried, failure metric increments | NFR2, NFR5 |
| EC5 | Plan downgraded below used seats while invitations are pending | accept still allowed for already pending invitations; new invites refused | BR2 |

## Constraints & assumptions [S F]

- **Constraints:** existing TypeScript API, Postgres 15, existing mail queue; ship within one sprint.
- **Assumptions:** A1 — after a downgrade, already pending invitations stay acceptable (accepted by Example Owner); the mail queue already retries (Q&A not needed — verified in code, `src/mail/queue.ts`); seat limit comes from the existing billing plan table.

## Sensitive surface [L S F]

auth

An invitation link grants workspace membership. Trust assumption: only the holder of the invited mailbox can read the link; the link alone is not enough when signed in as another address (AC-FR3.3). DESIGN carries a STRIDE table.

## Open questions [L S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| Should invitation emails use the workspace logo? | no | Example Owner |

## Verification approach [L S F]

- **Automated seam:** the invitations HTTP API (integration tests against Postgres) and the accept page (Playwright).
- **Manual:** read one real invitation email in a staging inbox.
- **Unacceptable waiver:** the AC-FR3.3 wrong-account check and the AC-FR1.2 member-cannot-invite check.

## Amendments [opt]

| Date | Change | Approved by |
|------|--------|-------------|

## Approval [opt]

- **Approved by:** Example Owner
- **Date:** 2026-11-22
- **Notes:** none
