# Rubric: plan review (PLAN + TICKETS vs SPEC + DESIGN)

**Viewpoint:** a tech lead who has to deliver this with a team. Question: *if we execute these steps and tickets in this order, do we end with every acceptance criterion proven — without surprises, blocked days or a big-bang merge?*

**Standards:** bidirectional requirements traceability (FR/AC/BR/NFR → step → ticket → test), INVEST for tickets, vertical slicing (tracer bullets), test-first (TDD), risk-based planning.

**Skills to apply:** `risk-assess` (likelihood × impact, mitigation as a step, rollback named) and `tdd` (a failing test before code, at a public seam).

**Inputs:** `artifacts/specs/<slug>.md`, `artifacts/designs/<slug>.md` (standard/full), `artifacts/plans/<slug>.md`, `artifacts/tickets/<slug>.md`. Not the author's chat.

## Rules

| Rule | Checks | Standard | Typical severity |
|------|--------|----------|------------------|
| PL-TRACE | Every FR, AC, BR and NFR reaches a step, a ticket and a test case; each test case actually exercises its AC (a negative AC has a negative case with the same input). | traceability matrix | blocker for a Must AC without a real test |
| PL-ORDER | Dependencies are correct: migration → contract → behavior → UI; nothing uses what a later step builds; the critical path is stated and parallel work is truly independent. | dependency analysis | major; blocker when the order cannot be executed |
| PL-SLICE | Steps and tickets are vertical slices that end in verifiable behavior, not "all models, then all APIs, then all UI". | tracer bullets | major |
| PL-INVEST | Tickets are Independent, Negotiable, Valuable, Estimable, Small, Testable; acceptance criteria are the SPEC ACs plus ticket-specific ones. | INVEST | minor; major when a ticket is not testable |
| PL-SIZE | No step or ticket larger than L; one focused session each; split anything that mixes migration and behavior. | small batch size | major |
| PL-TEST | Test-first is named per step with file and case; levels match the DESIGN test strategy; Verify commands exist in this repo. | TDD; test pyramid | major |
| PL-RISK | Risks from the DESIGN (migration, authz, performance, third party, data loss) each have a mitigation step or a named waiver; rollback is a command or a named waiver. | risk-based planning | blocker for a High/High risk without a step or waiver; major otherwise |
| PL-DOD | Definition of Done is checkable and complete: lint/typecheck/build/tests, docs, flags, migration applied, observability visible. | DoD | minor |
| PL-ENV | Environments, test data, accounts, secrets and access are listed; nothing unknown blocks the first day. | delivery readiness | major |

## Questions for the user

Scheduling or priority choices (what to cut, which milestone first) become questions with the finding id; the finding stays `open`.
