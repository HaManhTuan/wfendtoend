# Research: Invite teammates to a workspace

- **Slug:** `team-invites`
- **Interview:** v2
- **Mode:** discover
- **Profile:** standard
- **Date:** `2026-11-20`

Worked example for the v2 templates. The app is a fictional B2B task board ("the app"): TypeScript API, Postgres, React web client, an existing mail queue.

## Profile

standard — one feature with a new entity, screens and an auth-sensitive link; not a product or epic (so not full), more than one behavior (so not lite).

## Known from context

- Members live in `workspace_members`; email is `citext` and unique per workspace — `db/schema.sql:88`.
- Only owners can change roles today — `src/members/routes.ts:42`.
- The mail queue retries a failed send 3 times within 15 minutes — `src/mail/queue.ts:31`.
- The seat limit comes from the billing plan — `src/billing/plans.ts:17`.

## Q&A log

### Q1. Who is blocked today, and what do they do instead?

**Area:** problem

**User:** owners; support adds people by hand, about 25 tickets a month, owners wait a day

**A:** Workspace owners. New teammates are added by support (about 25 tickets a month); owners wait one day on average.

### Q2. Who may invite, and with which roles?

**Area:** roles

**User:** owners and admins; owners can invite admins or members, admins only members; members cannot invite

**A:** Owners and admins may invite. Owners may invite as admin or member; admins may invite members only. Members cannot invite.

### Q3. How does the invitee get in, and for how long is the invitation valid?

**Area:** flows, rules

**User:** email with a single-use link, 7 days; resend gives a new link and a new 7 days

**A:** An email with a single-use link, valid for 7 days. Resending gives a new link and a new 7 days.

### Q4. What if the invitee has no account, or is signed in with another email?

**Area:** flows, edge

**User:** no account → sign up with the email locked; other account → refuse and ask to sign in with the invited email

**A:** No account: sign-up with the invited email prefilled and locked, then join. Signed in as someone else: refuse and ask them to sign in with the invited email.

### Q5. Can invitations be withdrawn, and who sees them?

**Area:** roles, flows

**User:** owners and admins see pending ones (email, role, inviter, expiry) and can revoke

**A:** Owners and admins see pending invitations (email, role, inviter, expiry) and can revoke them.

### Q6. Seat limits?

**Area:** rules, edge

**User:** members plus pending may not exceed the plan; same email twice must not take two seats

**A:** Members plus pending invitations may not exceed the plan's seat limit. Inviting the same email twice must not use a second seat.

### Q7. Bulk invite by CSV?

**Area:** scope

**User:** not now; revisit above 10 % of workspaces with 50+ members

**A:** Not now. Revisit if more than 10 % of workspaces have over 50 members.

### Q8. What must we keep about an invitation?

**Area:** data

**User:** email, role, who invited, expiry, status; never the raw link

**A:** Email, role, inviter, expiry and status (pending, accepted, revoked, expired). Only a hash of the link token is stored.

### Q9. Which screens change, and what do they show when empty or failing?

**Area:** screens

**User:** invite dialog on Members; pending list with an empty text; accept page with expired / revoked / wrong-account messages

**A:** Invite dialog on the Members page (error texts for 403/409/422); pending list ("No pending invitations" when empty); accept page with expired, revoked, used, invalid and wrong-account states.

### Q10. Speed, accessibility and alerting targets?

**Area:** nfr

**User:** p95 under 300 ms at 20 req/s, WCAG AA, alert when more than 5 % of emails fail in 15 min

**A:** Invite API p95 < 300 ms at 20 requests/s; dialog and accept page meet WCAG 2.1 AA; alert when email failures exceed 5 % over 15 minutes.

### Q11. Constraints on stack, time and how we prove it works?

**Area:** constraints

**User:** current TypeScript API, Postgres 15, the mail queue; one sprint; integration tests plus an e2e for accept

**A:** Existing TypeScript API, Postgres 15 and mail queue; one sprint; verified by API integration tests and one e2e for the accept flow.

### Q12. `src/mail/queue.ts:31` retries a failed send 3 times within 15 minutes. Should the invitation still be stored when the mail provider is down?

**Area:** edge

**User:** yes, store it and let the queue retry

**A:** The invitation is stored even when the provider is down; the queue retries (3 times in 15 minutes) and the failure metric counts it.

### Q13. Three months after release, owners still file support tickets instead of inviting. Why?

**Area:** premortem

**User:** the emails land in spam, and admins never find the invite button

**A:** Two causes: invitation emails land in spam; admins do not find the invite entry point.

### Q14. If invitation emails land in spam, what do we do about it?

**Area:** premortem, nfr

**User:** watch the failure counter and alert when more than 5 % fail in 15 minutes

**A:** `invite_email_failures_total` alerts above 5 % over 15 minutes, so a spam or delivery problem is seen within a day.

### Q15. If admins do not find the invite entry point, where must it be?

**Area:** premortem, screens

**User:** on the Members page, next to the pending list

**A:** The invite dialog opens from the Members page, where the pending list also lives.

### Q16. What does the invitee see when they open a revoked link?

**Area:** edge

**User:** "This invitation was revoked", and nothing happens

**A:** The accept page shows "This invitation was revoked"; nothing is joined.
