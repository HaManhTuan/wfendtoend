# Research: Invite teammates to a workspace

- **Slug:** `team-invites`
- **Mode:** discover
- **Date:** `2026-11-20`

- **Profile:** standard — one feature with new entity, screens and an auth-sensitive link; not a product or epic (so not full), more than one behavior (so not lite).

Worked example for the v2 templates. The app is a fictional B2B task board ("the app"): TypeScript API, Postgres, React web client, an existing mail queue.

## Q&A log

### Q1. Who is blocked today?

**A:** Workspace owners. New teammates are added by support (about 25 tickets a month); owners wait one day on average.

### Q2. Who may invite, and with which roles?

**A:** Owners and admins may invite. Owners may invite as admin or member; admins may invite members only. Members cannot invite.

### Q3. How does the invitee get in, and for how long is the invitation valid?

**A:** An email with a single-use link, valid for 7 days. Resending gives a new link and a new 7 days.

### Q4. What if the invitee has no account, or is signed in with another email?

**A:** No account: sign-up with the invited email prefilled and locked, then join. Signed in as someone else: refuse and ask them to sign in with the invited email.

### Q5. Can invitations be withdrawn, and who sees them?

**A:** Owners and admins see pending invitations (email, role, inviter, expiry) and can revoke them.

### Q6. Seat limits?

**A:** Members plus pending invitations may not exceed the plan's seat limit. Inviting the same email twice must not use a second seat.

### Q7. Bulk invite by CSV?

**A:** Not now. Revisit if more than 10 % of workspaces have over 50 members.
