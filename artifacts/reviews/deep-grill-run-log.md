# Run log: Deeper interview in discover

- **Slug:** `deep-grill`
- **Started:** `2026-12-22`

The status table is updated in place (one row per phase). **Entries are append-only.**

## Status

| Phase | Skill | Entry command | Status | Notes |
|-------|-------|---------------|--------|-------|
| discover | `discover` | _(implicit)_ | done | Q1–Q31; profile standard; SPEC approved by tuanhm 2026-12-22 |
| lock-scope | `lock-scope` | | done | scope lives in SPEC (Scope, Constraints, Open questions); confirmed with the SPEC approval; no second file |
| design | `write-design` | | done | DESIGN + amendment A1 approved by tuanhm 2026-12-22 |
| artifact review | `artifact-review` | | done | 5 rounds (spec ×3, design, plan ×2); R1–R63 all fixed; Q26–Q35 from reviewer questions |
| plan | `write-plan` | | done | S1–S8; reviewed (R41–R60 fixed); approved by tuanhm 2026-12-22 with tickets and A2 |
| risks | `risk-assess` | | done | 6 rows in plan; top: gate locks on parser bug, fingerprint drift |
| tickets | `to-tickets` | | done | T1–T8; serial (shared lint file); observability folded into T3 deny message; approved |
| implement | `implement` | | done | T1–T8 done (TDD); T7 live-run TCs move to verify |
| review | `dual-review` | | done | S1–S4, P1–P6 fixed; P7 accepted (naming); P2 → DESIGN amendment A3 approved by tuanhm |
| verify | `verify` | | done | waiver: live run TC-T7.2–T7.18 waived by tuanhm ("không cần test lại đâu"); automated ACs and agent runs pass |
| ship | `ship` | | doing | commit prepared for the user (agent never commits); branch `feat/deep-grill` |
| release | `release` | | todo | |
| retro | `retro` | | todo | |

## Entries

### 2026-12-22T10:57:25+07:00 — discover

- **Entry command:** _(implicit — user said “tôi muốn cải tiến thêm workflow này. Phần phỏng vấn vẫn chưa triệt để, vẫn nông lắm”)_
- **Skill:** `discover` → `grilling` (1 AskUserQuestion batch)
- **Outcome:** Diagnosed six causes from code (gate opens on one answer, no drill-down rule, agent-written options, untracked coverage, no context scan, no interview review). Q1–Q4 answered. Round 2 open for the coverage record, option bias, deferral and drill-down stop rule.
- **Artifacts:** `artifacts/research/deep-grill.md`

### 2026-12-22T11:30:00+07:00 — discover

- **Entry command:** _(same)_
- **Skill:** `discover` → `grilling` (5 more AskUserQuestion batches, 2 open questions)
- **Outcome:** Q5–Q25 answered; all 10 areas covered (nfr n.a. by the user, Q21); pre-mortem drilled into 4 mitigations (Q19). Profile standard (Q20). Interview review n.a. for this task — agent does not exist yet (Q25). SPEC written; `spec_lint.py deep-grill --only spec` → `spec-lint: ok (spec)` after adding negative ACs for FR9 and FR12.
- **Artifacts:** `artifacts/research/deep-grill.md`, `artifacts/specs/deep-grill.md`

### 2026-12-22T12:10:00+07:00 — artifact review

- **Entry command:** _(same)_
- **Skill:** `artifact-review` (requirements reviewer as a general-purpose agent following `agents/requirements-reviewer.md`; plugin not loaded)
- **Outcome:** Round 1: 1 blocker, 8 major, 6 minor; questions RQ-a–d answered as Q26–Q29. Round 2 (confirm R1): R1–R15 confirmed fixed; new 1 blocker (R16), 3 major, 5 minor; RQ-e/f answered as Q30–Q31. All 24 fixed; spec lint ok; hash recorded. GLOSSARY gained Area, Coverage, Drill-down, Known from context, Pre-mortem, Interview review, Gap. Waiting for SPEC approval.
- **Artifacts:** `artifacts/reviews/deep-grill-spec-review.md`, `artifacts/specs/deep-grill.md`, `artifacts/research/deep-grill.md`, `GLOSSARY.md`

### 2026-12-22T12:30:00+07:00 — lock-scope → write-design

- **Entry command:** _(same — user typed “duyệt”)_
- **Skill:** `lock-scope`, `write-design`
- **Outcome:** SPEC approved by tuanhm (Status + Approval set; review hash unchanged). Scope already in the SPEC and shown in the approved summary — no scope file. DESIGN written (`spec_lint.py deep-grill --only design` → ok). Design reviewer (general-purpose agent following `agents/design-reviewer.md`) running.
- **Artifacts:** `artifacts/specs/deep-grill.md`, `artifacts/designs/deep-grill.md`

### 2026-12-22T13:10:00+07:00 — artifact review round 3

- **Entry command:** _(same)_
- **Skill:** `artifact-review` (design reviewer, then requirements reviewer on amendment A1; general-purpose agents following `agents/*.md`)
- **Outcome:** Design: 0 blocker, 3 major, 8 minor — fixed; R26 answered as Q32 → amendment A1. A1 review: 0 blocker, 3 major, 2 minor — fixed; RQ-g/h answered as Q33, Q34 → FR20, FR21. `spec_lint.py deep-grill --only spec,design` ok; hashes recorded. Waiting for approval of A1 and the DESIGN.
- **Artifacts:** `artifacts/specs/deep-grill.md`, `artifacts/designs/deep-grill.md`, `artifacts/reviews/deep-grill-spec-review.md`, `artifacts/research/deep-grill.md`

### 2026-12-22T13:30:00+07:00 — write-plan → risk-assess → to-tickets

- **Entry command:** _(same — user typed “Duyệt” for A1 + DESIGN)_
- **Skill:** `write-plan`, `risk-assess`, `to-tickets`
- **Outcome:** A1 and DESIGN approved; SPEC hash refreshed (only A1's Approved-by cell changed; noted in the review). Plan S1–S8 with 6 risks; tickets T1–T8, ready frontier T1. `spec_lint.py deep-grill --only plan,tickets` ok. Plan reviewer running.
- **Artifacts:** `artifacts/plans/deep-grill.md`, `artifacts/tickets/deep-grill.md`

### 2026-12-22T14:00:00+07:00 — artifact review rounds 4–5

- **Entry command:** _(same)_
- **Skill:** `artifact-review` (plan reviewer + one confirming re-run; requirements reviewer on amendment A2)
- **Outcome:** Plan: R41–R53 (1 blocker) fixed; re-run found R54–R60 (1 blocker) — fixed; R54/R56 needed amendment A2 (progress line). A2 review: R61–R63 fixed; Q35 keeps the user's `/10` format. `spec_lint.py deep-grill` ok for all four kinds; hashes refreshed. Waiting for approval of A2, plan and tickets.
- **Artifacts:** `artifacts/specs/deep-grill.md`, `artifacts/plans/deep-grill.md`, `artifacts/tickets/deep-grill.md`, `artifacts/reviews/deep-grill-spec-review.md`, `artifacts/research/deep-grill.md`

### 2026-12-22T11:48:49+07:00 — implement T1, T2

- **Entry command:** user approved A2, the plan and the tickets ("Duyệt")
- **Skill:** `implement` + `tdd`
- **Outcome:** T1: research kind in `spec_lint.py` (header, Known from context, Area, User); RED 9F/2E → GREEN. T2: coverage, premortem, na-area, profile-match, mode; `waiver_typed` moved into lint and the hook delegates to it (BR12, one rule). RED 9F/1E → GREEN. `tests/lint` Ran 51 OK, `tests/hooks` Ran 67 OK, `check-kit.sh` ok. Note: earlier entry times were written by hand and are later than this clock time; this entry uses the real clock.
- **Artifacts:** `scripts/spec_lint.py`, `hooks/wf_hook.py`, `templates/RESEARCH.md`, `tests/lint/test_research_lint.py`, `tests/lint/fixtures/research/{lite,standard}.md`, `artifacts/tickets/deep-grill.md`
- **T3:** gate adds `research-lint clean` for v2 research (`research_problems` in `wf_hook.py`; shared `lint_problem` formatter). RED 3F (+1 fixture fix: lite SPEC needed Approved by) → GREEN; `tests/hooks` Ran 74 OK; check-kit ok.
- **T4:** `interview-review` rule (`check_interview_review`, once per lint call for research or spec kind); `fingerprint`, `log_rows`, `accepted_typed` moved into lint, hook delegates (R formula unchanged: an R9 accept logged before still counts, tested); `accept finding: I<n>` bound to Area|Gap; gate does one lint call when the SPEC is v2 (no duplicate findings); new `templates/INTERVIEW-REVIEW.md`. Lint tests: `tests/lint/test_research_lint.py` (ticket named `test_spec_lint.py`; research tests live in their own file). Lint Ran 68 OK, hooks Ran 81 OK, check-kit ok.
- **T5:** spec-kind rules `defer-open` (latest answered Q of an area is `defer` ⇒ SPEC Open questions row `(area: <key>) | yes`) and `interview-version` (SPEC `Interview: v2` ⇒ v2 research); `templates/SPEC.md` carries `- **Interview:** v2` + a comment line. RED 5F → GREEN. Lint Ran 79 OK, hooks OK, `--check-templates` ok, check-kit ok.
- **T6:** `agents/interview-reviewer.md` + `skills/review-spec/rubrics/interview.md` (IV-TAG, IV-NA, IV-DRILL, IV-PREMORTEM, IV-CONTEXT, IV-THIN); `check_structure.py` knows the IV prefix and the agent↔rubric pair; RQ-HEADER (minor) in the requirements rubric and agent. Kit RED 3F → GREEN (TC-T6.1, T6.2, T6.6). Seeded fixture `tests/fixtures/interview/seeded.md` (lint-clean apart from the missing review) + `expected.md`; the agent run (TC-T6.3–T6.5) is in verify.
- **T7:** `grilling` rewritten (context scan, ≤ 2 open questions, Recommended only with a technical basis, drill to actor / number / failure, "đủ", 3 levels, n.a. multiSelect, v2 recording); `discover` gets ordered steps (progress line `coverage <done>/<required> — còn: <areas>, premortem, I<n>`, pre-mortem, research lint, interview review, closing summary with `Interview: v2`, deferred-area rows); `grill-me` (Mode grill-me, no coverage gate) and `to-spec` (`--only research` or waiver); router 5358 chars. Kit phrase checks + 5 kit tests RED → GREEN.
- **T8:** worked example rewritten as a v2 interview (Q1–Q7 kept for SPEC sources, Q8–Q17 added: areas, pre-mortem with 2 drilled causes, gap closures), new `team-invites-interview-review.md`, SPEC `- **Interview:** v2`, example spec-review SPEC hash refreshed with `--hash` (2b7822d3…). Hook V2Gate fixture now copies the example research + interview review; CLI test expects `ok (research, spec, design, plan, tickets)`. README: interview v2 section, gate, waivers, agents. All suites green, check-kit ok.

### 2026-12-22 — dual-review → verify

- **Entry command:** _(same)_
- **Skill:** `dual-review` (standards + spec reviewers in parallel, general-purpose agents following `agents/*.md`), `verify`
- **Outcome:** Standards S1 (dead code after `return` in `check_interview_review`) + 3 nits fixed. Spec P1 (`qa-heading` rule, malformed/duplicate Q headings), P3 (run-log counts in discover step 10), P5, P6 fixed; P7 accepted; P2 (DESIGN driver says research kind never emits interview-review findings, code and FR14 say it does) needs a DESIGN amendment the user approves. interview-reviewer on the seeded fixture: all 7 AC-FR13 cases met (+2 true extra gaps). requirements-reviewer: RQ-HEADER minor (AC-FR21.1); its run also showed the example research carried answers the example SPEC lacked — research aligned to the SPEC. Lint 84, hooks 82, kit 2 OK; check-kit ok. Live run not run (interactive).
- **Artifacts:** `artifacts/reviews/deep-grill.md`, `artifacts/reviews/deep-grill-verify.md`, `scripts/spec_lint.py`, `hooks/wf_hook.py`, `skills/discover/SKILL.md`, `skills/review-spec/rubrics/requirements.md`, `templates/examples/research/team-invites.md`, `templates/examples/reviews/team-invites-interview-review.md`, tests

### 2026-12-22 — ship (prepared)

- **Entry command:** user "ok. Triển khai cho tôi đi"
- **Skill:** `ship`
- **Outcome:** verify passed with a waiver (live run). File list, commit message and exact commands handed to the user; the agent does not commit or push (user rule). Release 2.1.0 is a separate `/wf:release`.
- **Artifacts:** `artifacts/reviews/deep-grill-verify.md`
