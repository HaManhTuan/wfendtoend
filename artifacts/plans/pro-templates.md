# PLAN: Professional SPEC / DESIGN / PLAN / TICKETS templates (v2) with lint gate

- **Slug:** `pro-templates`
- **SPEC:** `artifacts/specs/pro-templates.md` (approved, A1 approved)
- **Status:** approved
- **Owner:** tuanhm

## Task / scope

Deliver FR1–FR13 + NFR1–NFR6 of the SPEC: v2 templates, `spec_lint.py`, gate integration (lint, DESIGN, review), reviewer agents + rubrics, `write-design` / `review-spec` skills, worked example, docs and check-kit.

## Current state

v1 templates (`templates/SPEC.md`, `PLAN.md`, `TICKETS.md`, `ADR.md`); gate in `hooks/wf_hook.py` checks only Q&A + `Status: approved`; two diff reviewers (`standards-reviewer`, `spec-reviewer`). v1 artifacts and their gate behavior stay as they are.

## Requirements traceability

| Requirement / AC | Plan step | Ticket |
|------------------|-----------|--------|
| FR6, NFR1, NFR2, NFR4, NFR5 | S1 | T1 |
| FR1, FR2, FR3, FR4, FR5, NFR3 | S2 | T2 |
| FR9 | S3 | T3 |
| FR7, FR13, NFR1, NFR2 | S4 | T4 |
| FR11 (A1) | S5 | T5 |
| FR8, FR12, NFR6 | S6 | T6 |
| FR10 | S7 | T7 |
| all (live) | S8 | T8 |

## Seams

| Seam | Module | Hidden behind it |
|------|--------|------------------|
| `spec_lint.py <slug> [--only K] [--artifacts DIR] [--hash] [--check-templates DIR]` and `lint(art_dir, slug, kinds) -> [Finding]` | `scripts/spec_lint.py` | Markdown parsing, section table, rule logic |
| `pre_tool` deny/allow | `hooks/wf_hook.py` | v1 vs v2 branch, review-file parsing |
| Review file format | `templates/SPEC-REVIEW.md` | Parsed by the hook: `## Reviewed artifacts`, `## Findings` |

## Order constraints

Lint before templates are final (the template headings must match the lint table, checked by `--check-templates`). Example after templates. Hook after lint. Skills after hook and agents.

## Plan steps

- [x] **S1** — `scripts/spec_lint.py` + `tests/lint/test_spec_lint.py`. **Run:** `python3 -m unittest discover -s tests/lint`. **Expected:** example passes; each rule's mutated fixture fails with that rule id; < 300 ms.
- [x] **S2** — Templates v2: `SPEC.md`, `DESIGN.md` (new), `PLAN.md`, `TICKETS.md`, `ADR.md` (MADR), `SPEC-REVIEW.md` (new). **Run:** `python3 scripts/spec_lint.py --check-templates templates`. **Expected:** exit 0.
- [x] **S3** — Worked example `templates/examples/` (standard profile, `team-invites`). **Run:** `python3 scripts/spec_lint.py team-invites --artifacts templates/examples`. **Expected:** exit 0, no findings.
- [x] **S4** — Gate: v2 SPEC lint, DESIGN for standard/full, review hashes + blockers, `accept finding:` logging. Tests first in `tests/hooks/test_wf_hook.py`. **Run:** `python3 -m unittest discover -s tests/hooks`. **Expected:** all green, v1 tests unchanged.
- [x] **S5** — Agents `requirements-reviewer`, `design-reviewer`, `plan-reviewer`; rubrics `skills/review-spec/rubrics/{requirements,design,plan}.md`.
- [x] **S6** — Skills: `write-design` (phase), `review-spec` (entry), `spec-review` (primitive, the procedure both use — shipped as `artifact-review` to avoid clashing with the GLOSSARY term *Spec review*, the dual-review axis); updates to discover, to-spec, lock-scope, write-plan, to-tickets, implement, verify, dual-review, feature, greenfield, setup (+ script `designs/`), spec-reviewer agent; router, README, GLOSSARY.
- [x] **S7** — check-kit: lint tests, example lint, `--check-templates`, rubric-id check, new phrases. **Run:** `bash scripts/check-kit.sh`. **Expected:** `check-kit: ok`; deliberate breaks fail.
- [x] **S8** — Live smoke (`claude -p --plugin-dir`): approved-but-incomplete v2 SPEC denied; `/wf:review-spec spec` on a seeded-defect SPEC reports the dropped answer and the invented requirement.

## Won't do / Later

- Rewriting v1 artifacts; semantic quality checks in lint; Mermaid syntax validation.

## Risks

| Risk | Likelihood | Impact | Mitigation | Owner | Plan step |
|------|------------|--------|------------|-------|-----------|
| Approving the SPEC changes its bytes → review hash always stale | H | H | Content hash excludes the `Status` line and the `## Approval` body; `--hash` prints it | agent | S1, S4 |
| Lint too strict → agents pad with filler / users blocked | M | M | `n/a — <reason>` accepted on non-core sections; lite ≤ 9 sections | agent | S1, S2 |
| Template headings drift from lint table | M | M | `--check-templates` in check-kit | agent | S7 |
| Agent forges `accepted` blocker | M | H | Accept needs a hook-logged user prompt `accept finding: R<n> …` for the slug | agent | S4 |
| Gate latency with lint | L | M | In-process import, timed in tests | agent | S4 |
| Reviewer renumbers R ids between rounds | M | L | Skill: keep ids stable, new findings get the next number | agent | S6 |
| Rollback | L | L | Uncommitted working tree; v1 artifacts untouched | tuanhm | — |

- **Sensitive surface:** none

## Open questions

| Question | Blocks execute? | Owner |
|----------|-----------------|-------|
| none | — | — |

## Approval

- **Approved by:** tuanhm ("Triển khai đầy đủ cho tôi", 2026-12-05)
- **Date:** 2026-12-05
