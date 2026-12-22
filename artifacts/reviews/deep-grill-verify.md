# Verify: Deeper interview (deep-grill)

- **Slug:** `deep-grill`
- **SHA:** `103b2d9` + uncommitted working tree (not committed: user rule, agent never commits)
- **Tree:** `/var/www/ai-tools/cursor-workflow` (single tree)
- **Status:** waiver — automated checks pass; the scripted live run (TC-T7.2–T7.18) is waived by the user
- **Environment:** Linux, Python 3.12.3, Claude Code 2.1.352; tests run from the repo root

## Commands

| Command | Exit | Excerpt |
|---------|------|---------|
| `bash scripts/check-kit.sh` | 0 | `ok claude plugin validate .` · `ok structure: 46 skills (16 entry), 6 agents` · `ok hook tests (Ran 82 tests)` · `ok lint tests (Ran 84 tests)` · `ok worked example lint-clean` · `check-kit: ok` |
| `python3 -m unittest discover -s tests/lint` | 0 | `Ran 84 tests … OK` |
| `python3 -m unittest discover -s tests/hooks` | 0 | `Ran 82 tests … OK` |
| `python3 -m unittest discover -s tests/kit` | 0 | `Ran 2 tests … OK` (14 seeded defects incl. TC-T6.1, T6.2, T6.6, T7.1, T7.5, T7.7, T7.18) |
| `python3 scripts/spec_lint.py team-invites --artifacts templates/examples` | 0 | `spec-lint: ok (research, spec, design, plan, tickets)` |
| `python3 scripts/spec_lint.py --check-templates templates` | 0 | (no output) |
| `python3 scripts/spec_lint.py deep-grill` | 0 | `spec-lint: ok (spec, design, plan, tickets)` (this task's own research predates v2, Q25) |
| router size | — | `hooks/router.md` 5358 chars (≤ 6000) |
| interview-reviewer agent on `tests/fixtures/interview/seeded.md` (scratch repo) | — | `Last Q read: Q14`, 8 gaps; see Acceptance evidence |
| requirements-reviewer agent on the example with `- **Interview:** v2` removed (scratch copy) | — | finding `RQ-HEADER` minor at `specs/team-invites.md:4` |

## Not run

| Check | Why |
|-------|-----|
| Scripted live run `claude --plugin-dir .` on the seeded notes repo (TC-T7.2–T7.18, metric 3) | waived by the user (see Waivers) |
| shellcheck | not installed (check-kit warns and skips) |

## Browser smoke

skipped — no UI (CLI plugin)

## Acceptance evidence

| AC / Done when | Evidence | Result |
|----------------|----------|--------|
| AC-FR1.1–1.3 | `test_template_has_v2_lines`, `test_unknown_area`, `test_missing_area` (TC-T1.x) | pass |
| AC-FR2.1–2.2 | `test_greenfield_context_passes`, `test_empty_context`, `test_placeholder_context_is_empty` | pass |
| AC-FR3.1 | `test_lite_covered` (TC-T2.1) | pass |
| AC-FR3.2 | `test_missing_areas_one_finding` (TC-T2.2) | pass |
| AC-FR3.3 | `test_premortem_required_for_standard` (TC-T2.3) | pass |
| AC-FR3.4 | `test_na_covers_its_area` (TC-T2.11) | pass |
| AC-FR3.5 | `test_na_with_two_areas` (TC-T2.4) | pass |
| AC-FR3.6 | `test_profile_mismatch` (TC-T2.5) | pass |
| AC-FR3.7 | `test_profile_missing_or_unknown` (TC-T2.9) | pass |
| AC-FR3.8 | `test_missing_user_line` | pass |
| AC-FR3.9 | `test_vietnamese_defer_words_are_a_normal_answer`, `test_plain_words_are_an_answer` (TC-T5.10) | pass |
| AC-FR3.10 | `test_typed_waiver_skips_coverage` (TC-T2.7), `test_typed_waiver_skips_review` (TC-T4.16), `test_waiver_skips_defer` (TC-T5.9) | pass |
| AC-FR3.11 | hook `test_untyped_waiver_lists_coverage` (TC-T3.5) | pass |
| AC-FR3.12 | `test_spec_needs_mode_discover` (TC-T2.6) | pass |
| AC-FR4.1 | hook `test_missing_area_denies` (TC-T3.1) | pass |
| AC-FR4.2 | hook `test_v1_research_keeps_old_rule` (TC-T3.2), `test_v1_spec_keeps_old_rule` | pass |
| AC-FR4.3 | hook `test_lint_crash_on_research_path_fails_open`, `test_lint_crash_fails_open` (TC-T3.4) | pass |
| AC-FR5.1 | kit phrases in `skills/grilling/SKILL.md` + mutation "grilling loses the drill rule" (TC-T7.1) | pass |
| AC-FR5.2 | live run TC-T7.9 | waived |
| AC-FR6.1, AC-FR6.2 | live run TC-T7.8, TC-T7.2 | waived |
| AC-FR7.1, AC-FR7.2 | live run TC-T7.15, TC-T7.3 | waived |
| AC-FR8.1, AC-FR8.2 | live run TC-T7.4, TC-T7.10 (lint side: `test_na_with_two_areas`) | waived |
| AC-FR9.1–9.4 | live run TC-T7.4, TC-T7.11, TC-T7.18 (kit phrase for the line format: pass) | waived |
| AC-FR10.1–10.3 | live run TC-T7.4, TC-T7.12 | waived |
| AC-FR11.1, AC-FR11.2 | live run TC-T7.8, TC-T7.13 (lint side: research-context tests) | waived |
| AC-FR12.1, AC-FR12.2 | live run TC-T7.14, TC-T7.17 | waived |
| AC-FR12.3 | `test_lite_needs_no_premortem` | pass |
| AC-FR13.1 | interview-reviewer run: gap I3 IV-TAG on Q5 | pass |
| AC-FR13.2 | interview-reviewer run: gap I1 IV-NA on Q9 | pass |
| AC-FR13.3 | interview-reviewer run: gap I8 IV-CONTEXT on Q2 | pass |
| AC-FR13.4 | interview-reviewer run: gap I4 IV-DRILL on Q6 (names missing failure behavior and actor) | pass |
| AC-FR13.5 | interview-reviewer run: gap I5 IV-PREMORTEM, cause "long notes on phones" | pass |
| AC-FR13.6 | interview-reviewer run: gap I2 IV-THIN on rules (Q4) | pass |
| AC-FR13.7 | interview-reviewer run: no gap for Q11 (quoted confirmation) | pass |
| AC-FR14.1 | `Review.test_missing_review`, hook `test_no_interview_review_denies` (TC-T4.1, T4.13) | pass |
| AC-FR14.2 | `test_open_gap`, hook `test_open_gap_denies_with_accept_hint` (TC-T4.2, T4.14) | pass |
| AC-FR14.3 | `test_user_accept_counts`, hook `test_user_accept_allows` (TC-T4.10, T4.11) | pass |
| AC-FR14.4 | `test_agent_accept_is_open`, hook `test_agent_accept_denies` (TC-T4.5, T4.15) | pass |
| AC-FR14.5 | hook `test_unknown_gap_not_found` (TC-T4.9) | pass |
| AC-FR14.6 | `test_closed_by_old_q` (TC-T4.3) | pass |
| AC-FR14.7 | `test_closed_by_missing_q` (TC-T4.4) | pass |
| AC-FR14.8 | `test_reworded_gap_reopens`, hook `test_reworded_gap_reopens` (TC-T4.8) | pass |
| AC-FR14.9 | `test_reviewer_id_without_row` (TC-T4.6) | pass |
| AC-FR15.1 | kit phrases in `skills/grill-me/SKILL.md` + mutation (TC-T7.5) | pass |
| AC-FR15.2 | `test_grill_me_runs_shape_checks_only` (TC-T2.8), hook `test_grill_me_with_spec` (TC-T3.6) | pass |
| AC-FR16.1 | `test_example_is_v2_and_clean`, `test_example_without_premortem_fails` (TC-T8.1, T8.2), check-kit "worked example lint-clean" | pass |
| AC-FR18.1–18.3 | `test_missing_review`, `test_open_gap`, `test_closed_review_is_clean` with kind spec | pass |
| AC-FR19.1–19.3 | `test_defer_without_open_question`, `test_open_question_row_names_area`, `test_na_needs_nothing` (TC-T5.1, T5.8, T5.3) | pass |
| AC-FR20.1–20.4 | `test_spec_interview_line_needs_v2_research`, `test_spec_line_and_v2_research`, `test_no_line_old_research` (TC-T5.4–T5.6) | pass |
| AC-FR20.5 | `test_spec_template_carries_line` (TC-T5.7), kit phrase on the example SPEC | pass |
| AC-FR21.1 | requirements-reviewer run: `RQ-HEADER` minor (TC-T6.5) | pass |
| AC-FR21.2 | live run TC-T7.6 (text: discover step 8 and approval step; kit mutation TC-T7.7 pass) | waived |
| T4 extra AC: R9 accept logged before the change still counts | hook `test_old_r_accept_still_counts` | pass |
| PLAN DoD: v1 research opens the gate on one answer | hook `test_v1_research_keeps_old_rule` | pass |

## Sensitive surface

none in the app sense; the gate's own spoofing surface is covered by the STRIDE table in `artifacts/designs/deep-grill.md` and the accept/waiver tests above.

## CI

absent — local-only pre-check (do not claim CI is green)

## Integration verify

n/a — single tree

## Waivers

| Check | Reason | Approver | When |
|-------|--------|----------|------|
| Scripted live run TC-T7.2–T7.18 (AC-FR5.2, FR6–FR12 live parts, AC-FR21.2; PLAN DoD metric 3) | user: "không cần test lại đâu"; the rules are covered as text by kit phrase checks and after the fact by interview-reviewer (AC-FR13 run passed); live behavior will be seen on the first real `/wf:feature` | tuanhm | 2026-12-22 |

## Result

Safe to claim: every automatable AC passes (lint 84, hooks 82, kit 2, check-kit ok), and the two agent runs meet AC-FR13.1–13.7 and AC-FR21.1. Not claimed: the interview behavior in a real session (AC-FR5.2, FR6–FR12 live parts, AC-FR21.2) — waived by the user, to be watched on the first real `/wf:feature`.
