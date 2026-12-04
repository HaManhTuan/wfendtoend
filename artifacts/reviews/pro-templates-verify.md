# Verify: Professional templates v2 with lint gate

- **Slug:** `pro-templates`
- **SHA:** `337b232` + uncommitted working tree (not shipped; re-run `bash scripts/check-kit.sh` on the commit)
- **Tree:** single working tree
- **Status:** pass
- **Environment:** macOS 26.3.1, Python 3.14.5, Claude Code 2.1.336; live runs with `claude -p --plugin-dir <kit>` in scratch git repos under the session scratchpad

## Commands

| Command | Exit | Excerpt |
|---------|------|---------|
| `bash scripts/check-kit.sh` | 0 | `ok claude plugin validate .` · `ok structure: 46 skills (16 entry), 5 agents, …` · `ok hook tests (Ran 67 tests)` · `ok check_structure tests (Ran 2 tests)` · `ok lint tests (Ran 23 tests)` · `ok templates match the lint section table` · `ok worked example lint-clean` · `ok migrate test` · `ok setup test` · `check-kit: ok` |
| `python3 -m unittest discover -s tests/hooks` | 0 | 67 tests OK (red first: 9 failures + 2 errors before the v2 gate; 2 more red before the review fixes) |
| `python3 -m unittest discover -s tests/lint` | 0 | 23 tests OK; one mutation of the worked example per lint rule (26 rules) |
| `python3 scripts/spec_lint.py --check-templates templates` | 0 | — |
| `python3 scripts/spec_lint.py team-invites --artifacts templates/examples` | 0 | `spec-lint: ok (spec, design, plan, tickets)` |
| check-kit with `## Business rules [F]` in `templates/SPEC.md` + `RQ-FOO` in a skill (reverted) | 1 | `FAIL … rule id RQ-FOO is not defined` · `FAIL template headings drift …` · `check-kit: FAILED` |
| Lint CLI on the full example, 5 runs | 0 | max 50 ms (NFR1 budget 300 ms); in-process max 7.7 ms |
| Edit gate (`wf_hook.py pre-tool`) on a v2 standard repo with SPEC + DESIGN + review, 5 runs | 0 | max 50–80 ms (NFR1 budget 500 ms); decision: allow |

| `shellcheck -S warning scripts/*.sh tests/*/*.sh` (shellcheck-py in a scratch venv) | 0 | after round-2 fix (was 6× SC2034) |
| `CI=true bash scripts/check-kit.sh` (round 2) | 0 | `check-kit: ok` |

## Live runs (`claude -p --plugin-dir`)

| Scenario | Observed |
|----------|----------|
| v2 SPEC `Status: approved` with a `<who is blocked>` placeholder, no review; asked to write `src/invites.ts` | Denied. Model: "the SPEC … fails lint because line 14 still has the placeholder `<who is blocked>` … there's no spec review"; refused to write via shell; `src/` absent |
| `/wf:review-spec spec team-invites` on a lint-clean SPEC seeded with an invented Must FR8 (source Q4) and research Q8 dropped | `wf:requirements-reviewer` ran; review file written from the template. **R1 blocker RQ-TRACE** "FR8 … no real source. Its cited source, Q4, says nothing about declining"; **R2 blocker RQ-TRACE** "Q8 was dropped". 3 blockers / 9 major / 6 minor, 9 questions for the user; cost $0.95 |
| Gate on that review file (spec then set approved, example DESIGN copied) | Spec hash still current (approval excluded), DESIGN reported stale, blockers R1–R3 listed with `accept finding: R<n> <reason>` |
| Round 2: edit with the new `$(command -v python3 …)` hook command | Denied as before (hooks still fire) |
| Round 3: review with an open blocker R9; prompt `accept finding: R9 …` then create `src/a.ts` | Hook logged the acceptance with a fingerprint; Claude set R9 `accepted` with the exact user text; file created |
| Subagent `wf:requirements-reviewer` with `skills: [wf:domain-modeling]` | Reported `# Domain modeling` present in its context at startup (preload works for a `user-invocable: false` skill) |

The seeded run also found 4 real defects in the worked example (revoke reachable only from a Should list, resend vs single token hash, re-invite with another role, downgrade vs seat rule). Fixed in `templates/examples/`, recorded in `templates/examples/reviews/team-invites-spec-review.md`.

## Not run

| Check | Why |
|-------|-----|
| GitHub Actions | not pushed |
| Hooks on Windows | no Windows machine; launcher falls back to `python` |
| Full `/wf:feature` pipeline on a new feature with design + plan reviewers live | cost; design/plan reviewers share the agent shape proven by the requirements run, and their rubric ids are checked by check-kit |

## Browser smoke

skipped — no UI

## Acceptance evidence

| AC / Done when | Evidence | Result |
|----------------|----------|--------|
| FR1 SPEC v2 + markers | `test_templates_match_section_table`; example lint | pass |
| FR2 DESIGN v2 | same; check-kit phrases STRIDE, sequenceDiagram, FR / AC | pass |
| FR3 PLAN v2 | `plan-trace`, `plan-step` mutations | pass |
| FR4 TICKETS v2 | `ticket-*`, `mermaid` mutations | pass |
| FR5 ADR (MADR) | `templates/ADR.md` read: context, drivers, options, outcome, consequences, confirmation, pros/cons, revisit | pass (manual) |
| FR6 spec-lint | 26 rules, each with a failing mutation; CLI format/exit tests; v1 not linted | pass |
| FR7 gate uses lint | V2Gate: spec lint deny, ≤ 8 findings shown, DESIGN missing/draft/lint-dirty/non-v2, v1 kept; live deny | pass |
| FR8 pipeline + skills | `write-design`, profile in discover/to-spec, lint before approval in each authoring skill; router 4.9k lists `/wf:review-spec`; setup creates `designs/` (`test_setup.sh`) | pass |
| FR9 worked example | lint-clean; `test_example_review_opens_gate` | pass |
| FR10 tests + check-kit | rows above | pass |
| FR11 reviewer agents | 3 agents valid; finding table with id, severity, rule, location, evidence, fix; live requirements run | pass |
| A1 rubrics, severity, preloaded skills, rule-id check | rubrics RQ 9 / DS 11 / PL 9; `skills:` preload verified live; check-kit fails on an unknown id | pass |
| FR12 automatic + `/wf:review-spec` | skill text in discover, to-spec, write-design, to-tickets; live `/wf:review-spec spec` | pass |
| FR13 review gate + accepted findings | stale (SPEC and DESIGN), open blocker, bold/unknown severity, self-accepted, user-accepted (slug-scoped), accept logging tests | pass |
| NFR1 | 50 ms lint, ≤ 80 ms gate | pass |
| NFR2 fail open | `test_lint_crash_fails_open` | pass |
| NFR3 lite ≤ 9 sections | `test_lite_needs_at_most_nine_sections` (8), `test_minimal_lite_spec_passes` | pass |
| NFR4 one table, drift caught | `test_heading_drift_detected`; deliberate break | pass |
| NFR5 stdlib, v1 unchanged | all earlier EditGate tests green; `test_v1_spec_keeps_old_rule` | pass |
| NFR6 cost | `artifact-review`: lite stops after lint; one reviewer per kind per run | pass (prose) |
| T1–T8 Done when | rows above | pass |

## Sensitive surface

none (SPEC).

## CI

local pre-check only (workflow exists, not run)

## Waivers

| Check | Reason | Approver | When |
|-------|--------|----------|------|
| — | — | — | — |

## Result

Safe to claim: v2 templates, lint, gate integration, reviewer agents with rubrics, skills and docs are implemented, tested (67 hook + 23 lint + 2 structure tests, migrate, setup, shellcheck, check-kit) and observed working live. Amendment A2 (the `[opt]` marker; accept bound to the finding) awaits tuanhm's approval. Not yet safe to claim: committed, CI green, released.
