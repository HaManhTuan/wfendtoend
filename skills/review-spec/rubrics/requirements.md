# Rubric: requirements review (SPEC)

**Viewpoint:** a requirements engineer / business analyst who was not in the interview. Question: *does this SPEC say exactly what the user asked for — nothing dropped, nothing invented, nothing contradictory — and can every requirement be tested?*

**Standard:** ISO/IEC/IEEE 29148:2018 characteristics of individual requirements (necessary, appropriate, unambiguous, complete, singular, feasible, verifiable, correct, conforming) and of a requirement set (complete, consistent, feasible, comprehensible, able to be validated).

**Skill to apply:** `domain-modeling` — check terms against `GLOSSARY.md`; one word per concept.

**Inputs:** `artifacts/research/<slug>.md` (Q&A log is the source of truth for what the user said), `artifacts/specs/<slug>.md`, `GLOSSARY.md`. Not the author's chat.

## Rules

| Rule | Checks | Standard | Typical severity |
|------|--------|----------|------------------|
| RQ-TRACE | Every Q&A answer, goal and stakeholder need lands in an FR, BR, NFR, scope line or an explicit out-of-scope; every FR's Source really says it (no invented requirement, no silently dropped answer). | 29148 necessary / correct; bidirectional traceability | blocker when a Must-level answer is dropped or a Must FR has no real source |
| RQ-AMB | Vague or relative words ("fast", "easy", "appropriate", "etc.", "and/or", "support X"); terms not in `GLOSSARY.md` or used with two meanings. | 29148 unambiguous | major; blocker if two readings lead to different Must behavior |
| RQ-VER | Each FR can be proven by its ACs: concrete values, observable outcome, no "works correctly". | 29148 verifiable | blocker for a Must FR; major otherwise |
| RQ-SING | One behavior per FR; no "and" joining two capabilities with different priorities or actors. | 29148 singular | minor; major when the parts need different tests |
| RQ-IMPL | FR states *what*, not *how* (tables, frameworks, endpoints), unless the user set it as a constraint. | 29148 appropriate / implementation-free | minor |
| RQ-CONS | No contradiction between FRs, BRs, ACs, the permissions matrix, the state model, screens and scope. | 29148 set consistency | blocker when it touches a Must; major otherwise |
| RQ-COMP | Set completeness: every role × action in the permissions matrix; every state has its transitions and events; every screen has loading/empty/error/success; data fields exist for every value shown or rule checked; create without edit/delete is deliberate. | 29148 set completeness | major; blocker when a Must flow cannot finish |
| RQ-EDGE | Negative and boundary paths: unauthorized, invalid input, duplicates, limits, concurrency, empty data, dependency down — each with an AC or EC row. | 29148 complete; risk-based testing | major |
| RQ-NFR | NFRs are measurable (number + method) and the categories that apply are present: security/privacy when there is PII or auth, accessibility when there is UI, performance when there is a user-facing path. | ISO/IEC 25010 quality characteristics | major |
| RQ-HEADER | The SPEC header carries `- **Interview:** v2` (the interview followed the v2 rules and lint checks the research). Without it the old gate applies: report it so the user sees which rules the interview followed. | wf kit rule (interview v2) | minor |

## Questions for the user

When a gap can only be settled by the user (a business choice, a number, a priority), do not guess a fix: write it as a question, cite the finding id, and leave the finding `open`. The caller asks it through grilling.
