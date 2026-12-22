# PLAN: Deeper interview in discover

- **Slug:** `deep-grill`
- **Template:** v2
- **Status:** approved
- **Owner:** tuanhm
- **SPEC:** `artifacts/specs/deep-grill.md`
- **DESIGN:** `artifacts/designs/deep-grill.md`

## Objective [L S F]

Deliver SPEC FR1–FR16 and FR18–FR21 (amendment A1 included): machine-checked interview coverage and interview review in `spec_lint.py` and the edit gate, the `interview-reviewer` agent, and the interview rules in the grilling / discover / grill-me / to-spec skills.

## Inputs [L S F]

| Input | Path | Status |
|-------|------|--------|
| SPEC | `artifacts/specs/deep-grill.md` | approved (A1 approved 2026-12-22) |
| DESIGN | `artifacts/designs/deep-grill.md` | approved |
| Spec review | `artifacts/reviews/deep-grill-spec-review.md` | round 3; R1–R40 fixed; no open blocker |
| Research | `artifacts/research/deep-grill.md` | Q1–Q34 |

## Current state [S F]

`scripts/spec_lint.py` lints spec / design / plan / tickets (`KINDS`, `:21`); research is not linted. `hooks/wf_hook.py` opens the gate on one `**A:**` (`qa_answered`, `:113`), accepts `R<n>` only (`:33`), and runs lint in-process from `v2_problems` (`:183`). Skills `grilling`, `discover`, `grill-me`, `to-spec` hold the interview prose. Tests: `tests/lint/test_spec_lint.py` (mutation style over the worked example), `tests/hooks/test_wf_hook.py`, `tests/kit/`. Not rewritten: SPEC / DESIGN / PLAN / TICKETS checks, spec-review gate, done gate, bug path.

## Traceability [L S F]

| Requirement | Plan step | Ticket | Test |
|-------------|-----------|--------|------|
| FR1 | S1 | T1 | TC-T1.1–TC-T1.4 |
| FR2 | S1 | T1 | TC-T1.5, TC-T1.6 |
| FR3 | S1, S2 | T1, T2 | TC-T1.7, TC-T2.1–TC-T2.9 |
| FR4 | S3 | T3 | TC-T3.1–TC-T3.4 |
| FR5 | S7 | T7 | TC-T7.1, live run in verify |
| FR6 | S7 | T7 | TC-T7.2, live run |
| FR7 | S7 | T7 | TC-T7.3, live run |
| FR8 | S2, S7 | T2, T7 | TC-T2.4, TC-T7.4 |
| FR9 | S7 | T7 | TC-T7.4, live run |
| FR10 | S7 | T7 | TC-T7.4, live run |
| FR11 | S1, S7 | T1, T7 | TC-T1.6, TC-T7.8, TC-T7.13 |
| FR12 | S2, S7 | T2, T7 | TC-T2.3, live run |
| FR13 | S6 | T6 | TC-T6.1–TC-T6.4, seeded reviewer run |
| FR14 | S4 | T4 | TC-T4.1–TC-T4.9 |
| FR15 | S2, S7 | T2, T7 | TC-T2.8, TC-T7.5 |
| FR16 | S8 | T8 | TC-T8.1 |
| FR18 | S4 | T4 | TC-T4.10, TC-T4.11 |
| FR19 | S5 | T5 | TC-T5.1–TC-T5.3 |
| FR20 | S5 | T5 | TC-T5.4–TC-T5.7 |
| FR21 | S6, S7 | T6, T7 | TC-T6.5, TC-T6.6, TC-T7.6, TC-T7.7 |
| BR1 | S2 | T2 | TC-T2.1, TC-T2.2 |
| BR2 | S2 | T2 | TC-T2.4, TC-T2.11 |
| BR3 | S7 | T7 | TC-T7.1 |
| BR4 | S7 | T7 | TC-T7.1 |
| BR5 | S7 | T7 | TC-T7.2 |
| BR6 | S3 | T3 | TC-T3.2 |
| BR7 | S4 | T4 | TC-T4.5, TC-T4.8 |
| BR8 | S2 | T2 | TC-T2.5 |
| BR9 | S5 | T5 | TC-T5.1, TC-T5.3, TC-T5.8 |
| BR10 | S4 | T4 | TC-T4.3, TC-T4.4 |
| BR11 | S2 | T2 | TC-T2.8 |
| BR12 | S2, S4, S5 | T2, T4, T5 | TC-T2.7, TC-T4.16, TC-T5.9 |
| BR13 | S1 | T1 | TC-T1.8 |
| BR14 | S2 | T2 | TC-T2.6 |
| BR15 | S4 | T4 | TC-T4.6 |

## Work breakdown [L S F]

### S1 — Lint parses v2 research and checks its shape

- **Covers:** FR1, FR2, FR3 (header, context, Area, User), FR11 (record), BR13, AC-FR1.2, AC-FR1.3, AC-FR2.1, AC-FR2.2, AC-FR3.8, AC-FR3.9
- **Kind:** contract
- **Depends on:** —
- **Files:** `scripts/spec_lint.py` (`KINDS`, `DIRS`, `load_research`, `parse_research`, `check_research`, `RULES`), `templates/RESEARCH.md`, `tests/lint/test_spec_lint.py`, `tests/lint/fixtures/research/` (clean lite + standard fixtures)
- **Change:** `research` kind loads `artifacts/research/<slug>.md` only with `- **Interview:** v2`; parses header, Known from context, `## Q&A log` entries (`### Q<n>.`, `**Area:**`, `**User:**`, `**A:**`); rules `research-header`, `research-context`, `qa-area`, `qa-user`; `n.a.` / `defer` token parser. Research stays out of `TEMPLATE_FILES`, `SECTIONS`, `--hash`. Template v2 written.
- **Tests:** mutations on the clean fixture — unknown area, missing area, missing User, empty context; greenfield line passes; `để sau` is a normal answer; v1 research ignored
- **Run:** `python3 -m unittest discover -s tests/lint`
- **Expected:** exit 0; the new tests failed before the change
- **Size:** M

### S2 — Coverage, profile, mode and waiver rules

- **Covers:** FR3, FR8 (lint side), FR12 (lint side), FR15 (lint side), BR1, BR2, BR8, BR11, BR12, BR14, AC-FR3.1–AC-FR3.7, AC-FR3.10, AC-FR3.11, AC-FR3.12, AC-FR12.3, AC-FR15.2
- **Kind:** behavior
- **Depends on:** S1
- **Files:** `scripts/spec_lint.py` (`check_research`, `waiver_typed`), `hooks/wf_hook.py` (`waiver_typed` delegates to lint), `tests/lint/test_spec_lint.py`
- **Change:** for Mode discover without a typed waiver: one `coverage` finding listing all missing required areas; `premortem` (standard/full); `na-area`; `profile-match` (research vs SPEC); `mode` when a SPEC exists. Waiver check reads `artifacts/.wf/waivers.log` (same matching as today). grill-me mode runs only the S1 checks.
- **Tests:** lite covered → ok; `screens` covered only by an n.a. answer → no coverage finding; standard missing data → one finding naming data; no premortem; n.a. with two areas; lite research vs standard SPEC; missing / unknown profile; SPEC exists + Mode grill-me; typed waiver skips; untyped waiver does not; grill-me with 2 areas passes
- **Run:** `python3 -m unittest discover -s tests/lint && python3 -m unittest discover -s tests/hooks`
- **Expected:** exit 0; new tests failed first
- **Size:** M

### S3 — Edit gate uses research lint for v2 research

- **Covers:** FR4, BR6, AC-FR4.1, AC-FR4.2, AC-FR4.3
- **Kind:** behavior
- **Depends on:** S2
- **Files:** `hooks/wf_hook.py` (`pre_tool`, `v2_problems`), `tests/hooks/test_wf_hook.py`
- **Change:** v2 research ⇒ the gate's "discovered" check is the `research` findings (one lint call with research + spec [+ design] when the SPEC is v2; research alone otherwise); old research keeps `qa_answered or waiver_typed`; deny lists findings (coverage first); lint crash still fails open.
- **Tests:** `test_v2_research_missing_area_denied` (message lists `edge`), `test_v1_research_old_rule`, `test_v2_lite_research_clean_allows` (lite fixture: no interview review needed, so S4 does not break it), `test_untyped_waiver_denied`, `test_grill_me_research_lint_denies` (mode + qa-area, no coverage / review findings), `test_research_lint_crash_fails_open`
- **Run:** `python3 -m unittest discover -s tests/hooks`
- **Expected:** exit 0; the 67 existing hook tests still pass
- **Size:** S

### S4 — Interview review lint and `accept finding: I<n>`

- **Covers:** FR14, FR18, BR7, BR10, BR15, AC-FR14.1–AC-FR14.9, AC-FR18.1–AC-FR18.3
- **Kind:** behavior
- **Depends on:** S2
- **Files:** `scripts/spec_lint.py` (`check_interview_review`, `fingerprint`, `accepted`), `hooks/wf_hook.py` (`ACCEPT_RE`, `prompt`, `finding_fingerprint` → lint), `templates/INTERVIEW-REVIEW.md`, tests in both suites
- **Change:** spec kind owns `interview-review` findings for standard/full discover v2 research without a waiver: file missing; gap open (message ends with `` `accept finding: I<n> <reason>` ``); closed by a missing Q or a Q not after `Last Q at review`; `Last Q at review` ≠ reviewer's `Last Q read`; reviewer output id without a row; `accepted` without a log row bound to Area + Gap. Hook accepts `[RI]\d+`, looks up I ids in the interview-review file. Fingerprint formula unchanged.
- **Tests:** one mutation per finding above; hook integration: no review → Write denied, I2 open → deny contains the accept hint, agent-set accepted → denied; typed waiver → no interview-review finding; updates any S3 standard fixture to include a closed review; `test_fingerprint_unchanged_for_r_ids` (recorded hash of a known rule|finding); `test_accept_interview_gap`, `test_accept_unknown_gap`, `test_reworded_gap_voids_accept`; spec kind fails without review / ok with a closed review
- **Run:** `python3 -m unittest discover -s tests/lint && python3 -m unittest discover -s tests/hooks`
- **Expected:** exit 0 both; the R-accept tests still pass
- **Size:** L

### S5 — Deferred areas and SPEC interview version

- **Covers:** FR19, FR20, BR9, AC-FR19.1–AC-FR19.3, AC-FR20.1–AC-FR20.5
- **Kind:** behavior
- **Depends on:** S2
- **Files:** `scripts/spec_lint.py` (spec kind: `defer-open`, `interview-version`), `templates/SPEC.md` (header line), `tests/lint/test_spec_lint.py`
- **Change:** an area whose latest answered Q starts with `defer` needs a SPEC Open questions row with `area: <key>` and Blocks yes; a later real answer resolves it. A SPEC with `- **Interview:** v2` requires v2 research. Template header added; `--check-templates` still passes.
- **Tests:** deferred edge without row → finding; with `(area: edge) | yes` row → only the existing open-question finding; waiver + defer → no finding; `để sau` → covered, no finding; n.a. → nothing; later answer resolves; SPEC line + old research → finding; SPEC line + v2 research → ok; no line + old research → ok; pre-upgrade research + new SPEC → finding
- **Run:** `python3 -m unittest discover -s tests/lint && python3 scripts/spec_lint.py --check-templates templates`
- **Expected:** exit 0
- **Size:** M

### S6 — interview-reviewer agent, IV rubric, RQ-HEADER

- **Covers:** FR13, FR21 (reviewer side), AC-FR13.1–AC-FR13.7, AC-FR21.1
- **Kind:** behavior
- **Depends on:** S4
- **Files:** `agents/interview-reviewer.md`, `skills/review-spec/rubrics/interview.md`, `skills/review-spec/rubrics/requirements.md` (RQ-HEADER row), `agents/requirements-reviewer.md` (walk RQ-HEADER), `scripts/check_structure.py` (IV prefix, agent ↔ rubric), `tests/kit/test_check_structure.py`, `tests/fixtures/interview/*.md` (seeded research for AC-FR13.x)
- **Change:** read-only agent; input slug, repo root, rubric path; output `Last Q read: Q<n>` + gaps table (ID, Rule, Area, Gap, Evidence, Suggested question) or `No interview gaps.`; rules IV-TAG, IV-NA, IV-DRILL, IV-PREMORTEM, IV-CONTEXT (quoted confirmations exempt), IV-THIN. check-kit validates IV ids like RQ/DS/PL.
- **Tests:** kit test seeds an unknown `IV-` id, an interview-reviewer without IV rules, and a requirements rubric without RQ-HEADER → FAIL; seeded fixtures, one per AC-FR13.x, run through the agent in verify
- **Run:** `python3 -m unittest discover -s tests/kit && bash scripts/check-kit.sh`
- **Expected:** exit 0; check-kit reports 6 agents
- **Size:** M

### S7 — Interview rules in the skills, router line

- **Covers:** FR5–FR12, FR15, FR21 (approval side), BR3, BR4, BR5, AC-FR5.1, AC-FR15.1
- **Kind:** behavior
- **Depends on:** S4, S5, S6
- **Files:** `skills/grilling/SKILL.md`, `skills/discover/SKILL.md`, `skills/grill-me/SKILL.md`, `skills/to-spec/SKILL.md`, `hooks/router.md`, `scripts/check_structure.py` (phrase checks)
- **Change:** grilling: context scan, ≤ 2 open questions with example, Recommended only with a technical basis, drill-down (actor / number / failure; name the missing one; ≤ 3 levels; "đủ"), record format. discover: Interview v2 header + profile reason, n.a. multiSelect, progress line, pre-mortem, interview review step (template `INTERVIEW-REVIEW.md`), summary, `Interview: v2` in approval request, run-log counts. grill-me: Mode grill-me, After → discover. to-spec: needs research passing `--only research` or a waiver, else discover. discover also writes the SPEC Open questions row `… (area: <key>) | yes | <owner>` for each deferred area. Router: one line on the coverage gate (≤ 6000 chars).
- **Tests:** phrase checks fail when a phrase is removed (kit mutation: drift phrases in grilling, discover incl. `Interview: v2` and `(area:`, grill-me, to-spec); router size check; scripted live run TC-T7.2–TC-T7.18
- **Run:** `bash scripts/check-kit.sh`
- **Expected:** `check-kit: ok`
- **Size:** M

### S8 — Worked example, README, GLOSSARY

- **Covers:** FR16, AC-FR16.1
- **Kind:** chore
- **Depends on:** S5, S7
- **Files:** `templates/examples/research/team-invites.md`, `templates/examples/reviews/team-invites-interview-review.md`, `templates/examples/specs/team-invites.md` (header line), `README.md`, `GLOSSARY.md` (already updated; add check phrases), `scripts/check_structure.py`
- **Change:** example research in v2 with Area / User lines and a drilled premortem; closed interview review; example SPEC carries `- **Interview:** v2`; README gate table and interview section updated.
- **Tests:** check-kit "worked example lint-clean" now covers research + interview review
- **Run:** `bash scripts/check-kit.sh`
- **Expected:** `check-kit: ok`
- **Size:** S

## Order & critical path [S F]

```mermaid
flowchart LR
  S1 --> S2
  S2 --> S3
  S2 --> S4
  S2 --> S5
  S4 --> S6
  S4 --> S7
  S6 --> S7
  S5 --> S7
  S5 --> S8
  S7 --> S8
```

The parser (S1) is the contract everything reads. S3, S4 and S5 all touch `scripts/spec_lint.py`, so they run in the order S3 → S4 → S5 in one tree (no worktree race); S3's gate fixtures use the lite profile so S4's review requirement does not break them. Skills (S7) come after the checks they describe so their wording matches real rule names.

## Environments & prerequisites [S F]

- **Local:** Python 3 stdlib; `claude` CLI for `claude plugin validate` and the live run: `claude --plugin-dir <this repo>` inside a scratch git repo seeded with `artifacts/` (from `/wf:setup`), one source file `src/notes.py` (a small notes CLI), and the request `/wf:feature Cho phép chia sẻ ghi chú với người khác qua link, có hạn dùng` — a standard-profile feature with roles, rules, edge cases and a screen.
- **Test data / accounts:** fixtures under `tests/lint/fixtures/research/` and `tests/fixtures/interview/`.
- **Access / secrets needed:** none.

## Definition of Done [L S F]

- [ ] Every AC in the SPEC has a passing test or a named manual check in `artifacts/reviews/deep-grill-verify.md`
- [ ] `bash scripts/check-kit.sh` prints `check-kit: ok`, and the output is recorded in `artifacts/reviews/deep-grill-verify.md`
- [ ] The live run's discover run-log entry shows the Q count and "đủ" stops (metric 3)
- [ ] Scripted live run TC-T7.2–TC-T7.18 on the seeded repo, each recorded in verify; reviewer run TC-T6.3–TC-T6.5 covers AC-FR13.x, AC-FR21.1
- [ ] Existing repos: a v1 research task still opens the gate on one answer (AC-FR4.2)

## Risks [L S F]

| Risk | Likelihood | Impact | Mitigation | Owner | Plan step |
|------|------------|--------|------------|-------|-----------|
| Gate locks every v2 task after a parser bug | M | H | clean-fixture test must pass before S3; fail open on crash; deny lists findings | tuanhm | S1, S3 |
| Fingerprint move reopens accepted R blockers in user repos | L | H | formula unchanged; regression test on a recorded hash | tuanhm | S4 |
| Old research locked by mistake (BR6 broken) | L | H | `test_v1_research_old_rule`; A1 exception only when the SPEC carries the line | tuanhm | S3, S5 |
| Interview rules too heavy, users skip them (pre-mortem Q17) | M | M | n.a. batch, progress line, ≤ 2 open questions; metric 3 at retro | tuanhm | S7 |
| Router exceeds 6000 chars | L | L | check-kit router size check | tuanhm | S7 |
| Rollback | L | M | revert the commit or reinstall 2.0.1; v2 research stays readable by the old hook (`## Q&A log` kept) | tuanhm | release task (Won't do) |

## Won't do [S F]

- Release 2.1.0 — a separate `/wf:release` task after verify and ship (Ship is git, release is the audience); it owns the version bump and rollback note.
- `/wf:bug` interview rules (FR17) — revisit if bug notes show the rewrite problem.
- Coverage in `/wf:status` / SessionStart — revisit if users lose track across sessions.
- Hook-level capture of AskUserQuestion answers — revisit if reviewers keep finding agent-written n.a.

## Open questions [L S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## Approval [opt]

- **Approved by:** tuanhm (plan and tickets, with amendment A2; observability folded into T3; scripted live run)
- **Date:** 2026-12-22
