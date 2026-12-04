# SPEC: Professional SPEC / DESIGN / PLAN / TICKETS templates (v2) with lint gate

- **Slug:** `pro-templates`
- **Profile:** full
- **Status:** approved
- **Date:** `2026-12-05`
- **Owner:** tuanhm
- **Supersedes:** none (extends `claude-native`)

## Problem

The plan an agent builds is only as good as the SPEC it reads. Today's SPEC has one happy path, one-line data and API sections, no use cases, no business rules, no permissions, no state model and no screen inventory; PLAN has no technical design at all. Agents fill those gaps by guessing, which produces missing features, features that work but break business rules, and FE/BE contract mismatches. Nothing checks that a SPEC is complete before it is approved, so an approved SPEC can still be hollow.

## Users / stakeholders

| Who | Need | Served when |
|-----|------|-------------|
| Developer / tech lead (owner, teammates) | A SPEC and DESIGN that pin down what and how before code | Every feature is traceable UC → FR → AC → design → step → ticket → test |
| Reviewer / approver | Know what they are approving is complete | Approval is possible only after lint passes |
| Agent (Claude) | Unambiguous sections to fill, with examples | Templates name required content per profile; a worked example exists |
| Small change author | Not drown in paperwork | `lite` profile needs only a handful of sections |

## Success looks like

- **Metric:** completeness defects caught before code — required sections empty/placeholder, FRs without acceptance criteria, FRs not traced to design/plan/tickets.
- **Baseline:** 0 caught automatically (no lint).
- **Target:** lint catches every seeded defect in the test corpus (one fixture per rule); the worked example passes.
- **When measured:** at verify (lint tests) and one live `/wf:feature` smoke up to SPEC approval.
- **Not success:** longer templates that agents fill with `n/a`.

## Happy path

1. `/wf:feature` → `discover` grills, picks a profile (lite / standard / full) and records why.
2. Agent writes `artifacts/specs/<slug>.md` from SPEC v2, runs `spec-lint`, fixes findings, then asks for approval.
3. standard/full: `write-design` writes `artifacts/designs/<slug>.md` from DESIGN v2, lint, approval.
4. `write-plan` and `to-tickets` write v2 PLAN and TICKETS; lint checks every FR/BR/NFR is traced to steps, tickets and tests.
5. Before each approval request, the authoring skill runs lint, then launches read-only reviewer agents in parallel (`wf:requirements-reviewer`, `wf:design-reviewer`, `wf:plan-reviewer`); findings go to `artifacts/reviews/<slug>-spec-review.md`; blockers are fixed or accepted by the user.
6. Agent tries to edit code → edit gate runs lint; passes only when SPEC (and DESIGN for standard/full) are approved, lint-clean, and (standard/full) reviewed with no open blocker against their current content.

## Failure modes

| Trigger | User-visible result | System behavior |
|---------|---------------------|-----------------|
| SPEC marked approved but a required section still has `<placeholder>` | Edit denied, lint findings listed | Gate runs lint; approved ≠ open |
| standard/full SPEC approved, no DESIGN | Edit denied naming `artifacts/designs/<slug>.md` | Gate requires DESIGN approved + lint |
| FR has no acceptance criterion / Must FR has one AC only (standard/full) | Lint error naming FR id | Approval refused by skill; gate denies |
| SPEC FR not in PLAN traceability or any ticket | Lint error on plan/tickets | `write-plan` / `to-tickets` must fix before asking approval |
| Old v1 artifact (no `Template: v2`) | Works as before | Lint skipped; gate uses v1 rules (grandfathered) |
| standard/full, no review file, or review hash ≠ current SPEC/DESIGN | Edit denied: "review is missing/stale — run /wf:review-spec" | Gate compares stored content hashes |
| Review has a blocker with status `open` | Edit denied naming R-id | Gate reads the findings table |
| Agent marks a blocker `accepted` itself | Edit denied | `accepted` counts only with a logged user prompt `accept finding: R<n> …` |
| Reviewer agent restates the author's view | — | Reviewers get only artifacts + research Q&A, never the author's reasoning |
| Lint crashes | Edit allowed, stderr warning | Fail open (same as hook NFR2) |

## Functional requirements

| ID | Requirement | Acceptance |
|----|-------------|------------|
| FR1 | SPEC v2 template with profiles lite/standard/full and per-section requirement markers | Given SPEC v2, then it contains: Problem & context, Goals & non-goals, Stakeholders & roles, Success metrics, Scope (MoSCoW), Use cases (main/alternate/exception flows), Functional requirements (priority, source, use case), Acceptance criteria per FR (Given/When/Then, ≥2 for Must FRs incl. one negative in standard/full), Business rules, Roles & permissions matrix, Data requirements (data dictionary + Mermaid ERD), State model (Mermaid stateDiagram + transition table), Interfaces inventory, UI & screens (states per screen), Notifications, NFRs (measurable, by category), External dependencies, Edge cases & failure modes, Constraints & assumptions, Sensitive surface, Open questions, Verification approach, Release considerations, Amendments, Approval — each marked `[L S F]` / `[S F]` / `[F]` |
| FR2 | DESIGN v2 template (design doc / arc42) | Given DESIGN v2, then it contains: Summary, Design drivers (SPEC ids), Current state, System context (Mermaid C4-style), Components, Key flows (Mermaid sequence per Must UC), Data design (schema changes, migration, ERD), API & event contracts (method/path, auth, request, response, errors, idempotency, pagination), Concurrency & consistency, Error handling, Security design (authn/authz points, STRIDE table when sensitive or full), Observability, Performance & capacity, Configuration & flags, Alternatives considered, Test strategy (levels + FR/AC → test mapping), Rollout & rollback, Open questions, ADR links, Approval |
| FR3 | PLAN v2 | Given PLAN v2, then it has Objective, Inputs (SPEC, DESIGN), Milestones [F], Traceability (every FR/NFR/BR → step → ticket → test), Work breakdown (each step: covers, files, change, tests, run, expected, size), Order/critical path, Environments & prerequisites [S F], Definition of Done, Risks, Won't do, Open questions, Approval |
| FR4 | TICKETS v2 | Given TICKETS v2, then each ticket has Kind, Priority, Size, Covers (ids), Goal, Acceptance criteria (SPEC AC ids + ticket-specific), Test cases table, Out of scope, Files, Verify, edges, Status; Mermaid dependency graph |
| FR5 | ADR v2 (MADR) | Context & problem, Decision drivers, Considered options, Decision outcome, Pros/cons per option, Consequences, Confirmation, Revisit when |
| FR6 | `spec-lint` | `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py <slug> [--only spec|design|plan|tickets]` exits 0 when clean, 1 with findings `path:line rule-id message`; rules: header/profile, required sections per profile non-empty and placeholder-free, unique ids, FR→AC counts, FR has priority + source, UC/BR references resolve, Mermaid diagrams where required, blocking open questions, DESIGN FR→test mapping covers all FRs, PLAN traceability covers all FR/NFR/BR, TICKETS cover all FRs and each ticket has a test case; only `Template: v2` files are linted |
| FR7 | Edit gate uses lint | Given a v2 SPEC, the gate opens only if SPEC approved + lint clean, and for standard/full also DESIGN approved + lint clean; deny message lists the first findings; v1 SPECs keep the old rule |
| FR8 | Pipeline + skills updated | New phase skill `write-design` (+ `designs/` artifact dir, setup creates it); `discover`/`to-spec` choose profile; `lock-scope`, `write-plan`, `to-tickets`, `implement`, `verify`, `dual-review`/`spec-reviewer` read DESIGN and AC ids; every "ask approval" step runs lint first; router + README pipeline show `write-design` |
| FR9 | Worked example | `templates/examples/` holds one coherent standard-profile feature (SPEC, DESIGN, PLAN, TICKETS) that passes lint and shows the expected depth |
| FR10 | Tests + check-kit | Lint unit tests: example passes; one mutated fixture per rule fails with that rule id; hook tests for FR7 and FR13 (missing/stale review, open blocker, self-accepted blocker, user-accepted blocker); check-kit runs them and lints the example |
| FR11 | Content reviewer agents | Plugin agents `requirements-reviewer` (SPEC vs research Q&A: dropped answers, invented requirements, contradicting rules, untestable ACs, missing roles/states/edge cases), `design-reviewer` (DESIGN vs SPEC: unmet FR/NFR, API/schema vs screens and rules, security, concurrency), `plan-reviewer` (PLAN/TICKETS vs SPEC/DESIGN: order, hidden dependencies, oversized steps, ACs without tests, missing migration/rollout); read-only; each finding has id, severity (blocker/major/minor), artifact location, evidence (Q-id or line) and suggested fix |
| FR12 | Automatic review + `/wf:review-spec` | Given an authoring skill (`discover`/`to-spec`, `write-design`, `write-plan`/`to-tickets`) finishes a standard/full artifact, then it runs lint, launches the relevant reviewers in one message, merges findings into `artifacts/reviews/<slug>-spec-review.md` (from `templates/SPEC-REVIEW.md`, with sha256 of each reviewed artifact), fixes or presents blockers, and only then asks approval; `/wf:review-spec [spec|design|plan|all]` (entry skill) does the same on demand; lite runs lint only |
| FR13 | Review gate + accepted findings | Given standard/full, the edit gate also requires the review file's stored hashes to match current SPEC and DESIGN, and every blocker to be `fixed`, or `accepted` with a matching logged user prompt `accept finding: R<n> <reason>` (UserPromptSubmit hook logs `kind: accept`) |

## Non-functional requirements

| ID | Area | Requirement | How verified |
|----|------|-------------|--------------|
| NFR1 | performance | Lint of a full example < 300 ms; edit gate with lint < 500 ms | timed in tests |
| NFR2 | reliability | Lint/gate crash fails open with stderr warning | test with malformed file |
| NFR3 | usability | lite SPEC fits in ≤ 9 required sections; template marks every section's profiles | template review + lint rule table |
| NFR4 | maintainability | Section names and required-profile rules live in one table in `spec_lint.py`, mirrored by the `[L S F]` markers; check-kit fails if template headings and lint table drift | check-kit test |
| NFR6 | cost | Reviewers run only for standard/full; one reviewer per artifact kind per run; lite never spawns agents | skill text + review file header lists agents run |
| NFR5 | compatibility | Python 3 stdlib only; v1 artifacts untouched and still pass the gate as before | existing hook tests stay green |

## Data and contracts

- **Entities:** artifact files `artifacts/{specs,designs,plans,tickets}/<slug>.md`; header line `- **Template:** v2`; `- **Profile:** lite|standard|full`; `- **Status:** draft|approved`.
- **IDs:** `UC<n>`, `FR<n>`, `AC-FR<n>.<m>`, `BR<n>`, `NFR<n>`, `SCR<n>`, `S<n>` (plan steps), `T<n>` (tickets), `TC-T<n>.<m>` (test cases).
- **Compatibility:** v1 files (no Template line) are never linted; the gate keeps v1 behavior for them.
- **Migration:** none for existing artifacts.

## UX notes

Lint output is one finding per line, `path:line [rule] message`, followed by a summary; the gate shows at most 8 findings and the lint command to see all.

## Constraints

Headings, IDs and table columns in English (parsed); body text in the conversation's language. Mermaid for diagrams. Hooks fail open.

## Sensitive surface

none.

## In scope

- SPEC, DESIGN (new), PLAN, TICKETS, ADR, SPEC-REVIEW (new) templates v2; worked example; `spec_lint.py` + tests; gate integration (lint + review); `write-design` and `review-spec` skills; `requirements-reviewer`, `design-reviewer`, `plan-reviewer` agents; skill/router/README/glossary updates; check-kit additions.

## Out of scope

- Rewriting existing v1 artifacts (`claude-native`, `delivery-gates`).
- Semantic review of content quality (lint checks structure and traceability, not whether a rule is wise — that stays with `dual-review` and the approver).
- Diagram rendering/validation beyond "a mermaid block of the right type exists".
- Changes to VERIFY, RELEASE, REVIEW, WAYFINDER, HANDOFF beyond referencing AC ids.

## Assumptions

- Profile defaults: lite = one route/rule/behavior, no new entity, no new screen; standard = one feature; full = product, epic, or anything with a new sensitive surface. Accepted via Q2 recommendation (tuanhm).

## Open questions

| Question | Blocks plan? | Owner |
|----------|--------------|-------|
| none | — | — |

## Verification approach

- **Automated seam:** `spec_lint.py` CLI on fixtures (pass example, one failing fixture per rule); hook tests for v2 gate (lint-clean/dirty, DESIGN missing, review missing/stale/open blocker/accepted, v1 grandfathered); check-kit.
- **Manual:** read the worked example for depth; one live `claude --plugin-dir . -p` run where an approved-but-incomplete SPEC is denied; one live `/wf:review-spec spec` run on a seeded-defect SPEC (an answer from Q&A dropped, one invented requirement) — the reviewer must report both.
- **Unacceptable waiver:** shipping the gate integration without the per-rule failing fixtures.

## Amendments

| Date | Change | Approved by |
|------|--------|-------------|
| 2026-12-05 | **A1 (FR11):** each reviewer agent has a fixed viewpoint, a rubric file with rule ids, a shared severity scale, and preloaded skills. Rubrics in `skills/review-spec/rubrics/{requirements,design,plan}.md`: requirements = ISO/IEC/IEEE 29148 quality characteristics + `RQ-TRACE/AMB/VER/SING/IMPL/CONS/COMP/EDGE/NFR` (skill `domain-modeling`); design = arc42 quality attributes, OWASP ASVS, STRIDE + `DS-COV/CONTRACT/DATA/CONC/FAIL/SEC/OBS/PERF/ALT/SIMPLE/FIT` (skill `codebase-design`); plan = traceability + INVEST + `PL-TRACE/ORDER/SLICE/INVEST/SIZE/TEST/RISK/DOD/ENV` (skills `risk-assess`, `tdd`). Severity: blocker = wrong/missing Must behavior or untestable Must; major = likely rework; minor = clarity. Every finding cites a rule id + evidence (Q-id or line); gaps only the user can decide become "Questions for the user" fed back to grilling. check-kit fails if a cited rule id is not in a rubric. | tuanhm 2026-12-05 |
| 2026-12-05 | **A2 (FR1, FR13):** (a) besides `[L S F]` / `[S F]` / `[F]`, templates use a fourth marker `[opt]` for sections present in every profile that may stay empty (Amendments, Approval) — they hold approval metadata, not requirements, so lite still has 8 required sections (NFR3). (b) "matching logged user prompt" in FR13 means the same slug, the same R-id **and** the same finding (fingerprint of its Rule + Finding text at the time the user typed it); a reused id or reworded finding needs a new acceptance. | tuanhm ("duyệt a", 2026-12-05) |

## Approval

- **Approved by:** tuanhm
- **Date:** 2026-12-05
- **Notes:** approved; Amendment A1 (reviewer rubrics) approved 2026-12-05.
