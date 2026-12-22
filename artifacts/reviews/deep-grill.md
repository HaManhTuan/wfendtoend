# Review: Deeper interview (deep-grill)

- **Slug:** `deep-grill`
- **Date:** `2026-12-22`
- **Base:** `103b2d9` (main)
- **Head:** `103b2d9` + uncommitted working tree
- **Diff command:** `git diff HEAD` + untracked files from `git status --porcelain`
- **Reviewer:** standards-reviewer and spec-reviewer, run in parallel as general-purpose agents following `agents/*.md` (the `wf` plugin is not loaded in this session)

## Files read

| Path | Why |
|------|-----|
| `scripts/spec_lint.py` | new research kind, coverage, interview review, defer-open, interview-version, waiver and accept helpers |
| `hooks/wf_hook.py` | edit gate for v2 research, `accept finding: I<n>`, delegation to lint |
| `scripts/check_structure.py` | IV prefix, interview-reviewer pairing, drift phrases |
| `skills/{grilling,discover,grill-me,to-spec}/SKILL.md`, `hooks/router.md` | interview rules the agent follows |
| `agents/interview-reviewer.md`, `skills/review-spec/rubrics/{interview,requirements}.md` | reviewer and rubrics |
| `templates/{RESEARCH,SPEC,INTERVIEW-REVIEW}.md`, `templates/examples/**` | templates and worked example |
| `tests/{lint,hooks,kit}/…`, `tests/fixtures/interview/` | tests and fixtures |

## Axis A — Standards

| Finding | Severity | Location | If we skip it |
|---------|----------|----------|---------------|
| S1: unreachable copy of the old `waiver_typed` body after `return out` in `check_interview_review` (undefined `text`, `art`). **Fixed:** removed. | should | `scripts/spec_lint.py` | NameError if made reachable; a second copy of the BR12 rule |
| S2: the gate line for v2 research + v2 SPEC said `spec-lint clean` though it held research findings. **Fixed:** labelled `research/spec-lint` when research is included. | nit | `hooks/wf_hook.py` `v2_problems` | user looks in the SPEC for an interview gap |
| S3: `load_lint()` re-executed `spec_lint.py` on every call (many per PreToolUse). **Fixed:** cached once per hook run. | nit | `hooks/wf_hook.py` `load_lint` | hook latency grows with findings |
| S4: `RQ-HEADER` cited `kit rule FR21`, an id users cannot see. **Fixed:** `wf kit rule (interview v2)`. | nit | `skills/review-spec/rubrics/requirements.md` | reviewer hunts for a missing FR21 |

## Axis B — Spec

| Finding | Severity | Requirement | Covered? |
|---------|----------|-------------|----------|
| P1: a `###` heading in the Q&A log that is not `### Q<n>.` merged into the previous Q and overwrote its Area/User/A; duplicate ids were dropped silently. **Fixed:** new rule `qa-heading` (all modes), malformed heading ends the block; 3 tests (`Headings`). | should | DESIGN error handling "Research malformed → lint finding with line" | yes (after fix) |
| P2: DESIGN § Design drivers says the research kind never emits interview-review findings; the code (and DESIGN's own API contract, FR14 "lint and the edit gate", discover step 6) emits them for research and spec kinds, once per lint call. **Resolved:** DESIGN amendment A3, approved by tuanhm 2026-12-22; DESIGN hash refreshed in the spec review. | should | FR14, FR18; DESIGN | code matches FR14/FR18; DESIGN text contradicts itself |
| P3: discover did not tell the agent to log the Q count and "đủ" stops (DESIGN observability, success metric 3). **Fixed:** step 10 records Q count, "đủ" stops, 3-level stops, gap count. | should | DESIGN Observability, PLAN DoD | yes (after fix) |
| P4: same dead code as S1. **Fixed.** | nit | — | — |
| P5: closing summary named only `Interview: v2`. **Fixed:** also `Interview: old — old gate`. | nit | FR21, AC-FR21.2 | yes |
| P6: the hook crash test passed without this change (v2 SPEC path), and `test_lite_clean_allows` was labelled AC-FR4.3. **Fixed:** new `test_lint_crash_on_research_path_fails_open` (v1 SPEC + v2 research); label corrected. | nit | AC-FR4.3 | yes |
| P7: DESIGN names `accepted(...)` / `check_research(doc, slug, art, spec)`; code has `accepted_typed(...)` / `check_research(doc, slug)`; TC-T4.12 recomputes the hash rather than comparing to a literal. Naming drift only. **Accepted as is** (behavior equal; the R9 compatibility test pins the old formula). | nit | DESIGN components | n/a |

- **Out of scope creep:** no (spec-reviewer: every changed file maps to a ticket).
- **Done-when with no check:** the live-run TCs of T7 (TC-T7.2–T7.18) are manual and not yet run (see verify).

## Sensitive surface

none — the SPEC's sensitive surface is the gate itself (waiver/accept spoofing); covered by STRIDE in the DESIGN and by tests that only user-typed text is logged (`test_agent_accept_denies`, `test_reworded_gap_reopens`, `test_unknown_gap_not_found`).

## Verdict

- [ ] Ready to ship (git only — release is separate)
- [x] Needs fixes

**Blockers:**

- none in code. Before ship: the live run (verify) — the user runs it.

## Notes

- Side finding from the TC-T6.5 reviewer run: the worked example research had answers (Q13, Q15–Q17 of the first rewrite) the example SPEC did not carry. Fixed by aligning the research to the SPEC (Q13 dropped, Q14–Q16 answers match SPEC). Older example gaps that reviewer reported (G1 "under two minutes", 90-day retention, BR3 different-role re-invite, check order at full seats) predate this task and stay out of scope.
