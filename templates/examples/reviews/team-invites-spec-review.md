# Spec review: Invite teammates to a workspace

- **Slug:** `team-invites`
- **Template:** v2
- **Profile:** standard
- **Round:** 2
- **Date:** `2026-11-24`
- **Reviewers run:** wf:requirements-reviewer, wf:design-reviewer, wf:plan-reviewer (round 1); wf:requirements-reviewer (round 2, after blocker fixes)
- **Lint:** spec-lint: ok (spec, design, plan, tickets)

## Reviewed artifacts

| Artifact | Content sha256 |
|----------|----------------|
| artifacts/specs/team-invites.md | 739c85e91ef2b1d4f83006cb19babf99beb3da2461bfe970daaa55289ca6d02f |
| artifacts/designs/team-invites.md | db240462e75547b7ca0c3efa5d634ff315b78a67c6bb5e9cd72bc3ca7194ce7a |
| artifacts/plans/team-invites.md | 5e5bf34c3b4ca2561a0602030e64126f6074841f12d13e672a898317f4283064 |
| artifacts/tickets/team-invites.md | f445c3327fce92871efcdf0d8a813bd10b24522409c12a7f29ace2fc76843475 |

## Findings

| ID | Severity | Rule | Location | Finding | Evidence | Suggested fix | Status |
|----|----------|------|----------|---------|----------|---------------|--------|
| R1 | blocker | RQ-CONS | `specs/team-invites.md:117` | Revoke (Must FR4) is only reachable from the pending list, which was a Should (FR5). | UC3 trigger is SCR2; FR5 priority Should | Make FR5 Must, or give revoke another entry point | fixed |
| R2 | major | RQ-CONS | `specs/team-invites.md:141` | AC-FR6.1 promised the old link shows "revoked" after a resend, but one token_hash per invitation cannot recognise the old token. | Data requirements: single `token_hash` | Old link answers "no longer valid" (404) | fixed |
| R3 | major | RQ-AMB | `specs/team-invites.md:149` | Re-inviting a pending email with another role silently kept the old role. | BR3, AC-FR1.5 | State it in BR3: revoke and invite again to change the role | fixed |
| R4 | major | RQ-CONS | `specs/team-invites.md:251` | EC5 lets pending invitations be accepted after a downgrade, which broke BR2 as written. | BR2 vs EC5 | Owner decides; BR2 reworded, assumption A1 recorded | fixed |
| R5 | minor | DS-OBS | `designs/team-invites.md:212` | No dashboard link for the three counters. | Observability table | Add the dashboard path at verify | open |

## Questions for the user

| ID | Question | From finding | Answer (Q-id) |
|----|----------|--------------|---------------|
| RQ1 | After a plan downgrade, may invitations that were already pending still be accepted? | R4 | yes — assumption A1, Example Owner |

## Accepted findings

| ID | User text | Date |
|----|-----------|------|
| — | none | — |

## Rounds

| Round | Date | Reviewers | Blockers open → after fixes | Notes |
|-------|------|-----------|-----------------------------|-------|
| 1 | 2026-11-23 | requirements, design, plan | 1 → 0 | R1–R4 fixed in the SPEC, DESIGN and TICKETS |
| 2 | 2026-11-24 | requirements | 0 → 0 | confirmed R1 fix; no new findings |
