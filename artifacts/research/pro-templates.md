# Research: pro-templates

- **Slug:** `pro-templates`
- **Date:** `2026-12-05`
- **Mode:** discover
- **Question:** What must SPEC / PLAN / TICKETS (and related templates) contain so that a plan built from them does not miss or misbuild features?

## Sources

| Source | Date seen | Taken | Fact or inference |
|--------|-----------|-------|-------------------|
| `templates/*.md` (current kit) | 2026-12-05 | gap assessment below | fact |
| ISO/IEC/IEEE 29148 (requirements engineering) — SRS content: stakeholders, functions, usability, performance, logical DB, design constraints, verification | reference knowledge | section checklist | inference (no fetch) |
| Google-style design doc / RFC — context, goals & non-goals, design, alternatives considered, cross-cutting concerns | reference knowledge | DESIGN sections | inference |
| arc42 + C4 model — context, building blocks, runtime view, deployment, cross-cutting, decisions, risks | reference knowledge | DESIGN sections | inference |
| MADR — decision drivers, considered options, pros/cons, consequences | reference knowledge | ADR sections | inference |

## Gap assessment (current templates)

### SPEC
- No use-case / user-story inventory with priority (MoSCoW); single happy path, no alternate flows → missing features.
- No roles & permissions matrix → wrong authorization.
- No business-rule / validation catalog (field rules, calculations) → features "work" but violate the business.
- No entity lifecycle / state model → illegal transitions.
- Data: one-line "Entities"; no data dictionary (field, type, constraint, default, PII, retention), no relationships.
- API: one line; no endpoint/event table with request, response, errors, auth, idempotency, pagination.
- UX: one line; no screen inventory, per-screen states (empty / loading / error / no-permission), navigation.
- FR acceptance: one Given/When/Then per FR; no edge-case scenarios; no priority; no source trace to Q&A.
- NFR: missing scalability/capacity, compatibility (browsers/devices), i18n/l10n, auditability, data retention, availability.
- No external dependencies / integrations section; no glossary-of-terms for the spec.

### PLAN
- Execution checklist only; no technical design: architecture/context (C4), components, alternatives considered with trade-offs, data/schema changes, API design, sequence diagrams, test strategy (levels, data, mocks), rollout (flags, migration order, backfill), observability, threat model, milestones/estimates.

### TICKETS
- No priority, size/estimate, multiple ACs, test-case list, per-ticket out-of-scope, UI states, contract references.

### ADR
- Near MADR; lacks decision drivers and pros/cons per option.

### Fine as is
- VERIFY, RELEASE, REVIEW, WAYFINDER, HANDOFF, RUN-LOG, BUG, QUESTIONNAIRE (minor touch-ups only).

## Q&A log

Asked via AskUserQuestion (batch of 4 independent questions).

### Q1. Where does technical design live?

**A:** A separate `DESIGN.md` (design doc / arc42 style). SPEC = what, DESIGN = how, PLAN = execution steps. New pipeline step `write-design` between `lock-scope` and `write-plan`, with its own approval.

### Q2. How to keep small changes light?

**A:** Three profiles: lite / standard / full. Each section states which profiles require it. Discover picks the profile and records why in the SPEC.

### Q3. Automated completeness check?

**A:** Yes, and it gates: a spec-lint script runs at approval; the edit gate treats a SPEC as approved only if lint passes.

### Q4. Diagrams?

**A:** Mermaid inside markdown. Required in standard/full for main flows, ERD and state machines.

### Q5. For standard/full, does the edit gate also require an approved DESIGN?

**A:** Yes. standard/full: code is blocked until SPEC and DESIGN are both approved and pass lint. lite: SPEC only (lite has no DESIGN).

### Q6. Artifact language?

**A:** Headings, IDs (FR1, UC1, BR1 …) and table columns fixed in English so lint and hooks can parse them; body text in the conversation's language (Vietnamese with this user).

### Q7. Should independent agents review SPEC/DESIGN/PLAN content (not just lint)? Automatic or command?

**A:** Both. Each authoring skill runs lint, then launches read-only reviewer agents in parallel before asking approval (lite: lint only). `/wf:review-spec [spec|design|plan|all]` re-runs on demand.

### Q8. Does the edit gate require the review?

**A:** Yes for standard/full: a review file with no unresolved blocker, made against the current SPEC/DESIGN, is required before code. lite: not required.

Agent decision recorded with the answer: a blocker counts as accepted only when the user types `accept finding: R<n> <reason>` (logged by the prompt hook, like waivers); the review file stores a content hash of each reviewed artifact so editing SPEC/DESIGN makes the review stale.

## Waiver

None.
