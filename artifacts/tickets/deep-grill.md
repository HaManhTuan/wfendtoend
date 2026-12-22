# Tickets: Deeper interview in discover

- **Slug:** `deep-grill`
- **Template:** v2
- **Plan:** `artifacts/plans/deep-grill.md`
- **SPEC:** `artifacts/specs/deep-grill.md`

## Dependency graph [L S F]

```mermaid
flowchart LR
  T1 --> T2
  T2 --> T3
  T2 --> T4
  T2 --> T5
  T4 --> T6
  T4 --> T7
  T6 --> T7
  T5 --> T7
  T5 --> T8
  T7 --> T8
```

## Ready frontier [L S F]

Tickets whose **Blocked by** are all done:

- T1

## Tickets [L S F]

### T1 — Lint reads v2 research and checks its shape

- **Kind:** contract
- **Priority:** Must
- **Size:** M
- **Covers:** FR1, FR2, FR3, FR11, BR13, AC-FR1.1, AC-FR1.2, AC-FR1.3, AC-FR2.1, AC-FR2.2, AC-FR3.8, AC-FR3.9
- **Goal:** `spec_lint.py <slug> --only research` parses a research file that has `- **Interview:** v2` and reports shape problems with line numbers, so every later rule has one parser to build on.
- **Acceptance criteria:**
  - AC-FR1.1, AC-FR1.2, AC-FR1.3, AC-FR2.1, AC-FR2.2, AC-FR3.8, AC-FR3.9
  - Given a research file without `**Interview:** v2`, when lint runs with `--only research`, then it prints "no v2 artifacts" and exits 0.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T1.1 | positive | `templates/RESEARCH.md` | contains `**Interview:** v2`, `**Mode:**`, `**Profile:**`, `**Area:**`, `**User:**` | unit |
  | TC-T1.2 | negative | clean fixture, Q3 `**Area:** pricing` | `[qa-area] … unknown area pricing` on Q3's line | unit |
  | TC-T1.3 | negative | clean fixture, Q4 without `**Area:**` | `[qa-area] Q4 has no area` | unit |
  | TC-T1.4 | positive | clean lite fixture | `spec-lint: ok (research)` | unit |
  | TC-T1.5 | positive | Known from context `greenfield: no code yet` | no `research-context` finding | unit |
  | TC-T1.6 | negative | empty Known from context | `[research-context]` finding | unit |
  | TC-T1.7 | negative | Q4 without `**User:**` | `[qa-user] Q4 has no User line` | unit |
  | TC-T1.8 | edge | `**A:** để sau, chưa rõ` | parsed as a normal answer (no defer) | unit |
  | TC-T1.9 | negative | research without the Interview line | not linted; exit 0 | unit |

- **Out of scope:** coverage and profile rules (T2), gate (T3).
- **Files:** `scripts/spec_lint.py`, `templates/RESEARCH.md`, `tests/lint/test_spec_lint.py`, `tests/lint/fixtures/research/`
- **Verify:** `python3 -m unittest discover -s tests/lint` exit 0
- **Edge cases:** EC3
- **Blocked by:** —
- **Blocks:** T2
- **Parallel?** no
- **Status:** done

### T2 — Coverage, profile, mode and waiver rules

- **Kind:** behavior
- **Priority:** Must
- **Size:** M
- **Covers:** FR3, FR8, FR12, FR15, BR1, BR2, BR8, BR11, BR12, BR14, AC-FR3.1, AC-FR3.2, AC-FR3.3, AC-FR3.4, AC-FR3.5, AC-FR3.6, AC-FR3.7, AC-FR3.10, AC-FR3.11, AC-FR3.12, AC-FR12.3, AC-FR15.2
- **Goal:** a discover research passes lint only when every required area of its profile is covered (or the user typed a waiver), so the gate can rely on it.
- **Acceptance criteria:**
  - AC-FR3.1–AC-FR3.7, AC-FR3.10, AC-FR3.12, AC-FR12.3, AC-FR15.2
  - Given standard research missing data and edge, when lint runs, then exactly one `coverage` finding lists both.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T2.1 | positive | lite fixture covering the 6 lite areas | ok | unit |
  | TC-T2.2 | negative | standard fixture without `data` and `edge` | one `[coverage]` finding naming data, edge | unit |
  | TC-T2.3 | negative | standard fixture, 10 areas, no premortem | `[premortem]` finding; lite without premortem ok | unit |
  | TC-T2.4 | negative | `**Area:** nfr, screens` with `**A:** n.a.` | `[na-area]` finding | unit |
  | TC-T2.5 | negative | research `lite`, SPEC `standard` | `[profile-match]` finding | unit |
  | TC-T2.6 | negative | SPEC exists, research `**Mode:** grill-me` | `[mode]` finding | unit |
  | TC-T2.7 | positive | standard research with 2 areas + waiver whose User text is in waivers.log | no coverage / premortem finding | unit |
  | TC-T2.8 | positive | Mode grill-me, 2 areas, no profile | no coverage / profile finding; missing Area still flagged | unit |
  | TC-T2.9 | negative | missing or `medium` profile in discover research | `[research-header]` profile finding | unit |
  | TC-T2.10 | negative | waiver User text never typed | coverage findings present | unit |
  | TC-T2.11 | edge | standard fixture where `screens` is covered only by `**A:** n.a. — CLI only` (one area) | no `coverage` finding for screens | unit |

- **Out of scope:** interview review (T4), deferred areas (T5).
- **Files:** `scripts/spec_lint.py`, `hooks/wf_hook.py` (`waiver_typed` delegates), `tests/lint/test_spec_lint.py`
- **Verify:** `python3 -m unittest discover -s tests/lint` and `python3 -m unittest discover -s tests/hooks` exit 0
- **Edge cases:** EC4, EC9, EC10, EC11, EC13
- **Blocked by:** T1
- **Blocks:** T3, T4, T5
- **Parallel?** no
- **Status:** done

### T3 — Edit gate follows research lint for v2 research

- **Kind:** behavior
- **Priority:** Must
- **Size:** S
- **Covers:** FR4, BR6, AC-FR4.1, AC-FR4.2, AC-FR4.3, AC-FR3.11, AC-FR15.2
- **Goal:** code edits on a task with v2 research are denied until its research lint is clean, with a message that names what is missing; old tasks behave as before. The deny message is also the operator signal for this path (no separate observability ticket).
- **Acceptance criteria:**
  - AC-FR4.1, AC-FR4.2, AC-FR4.3
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T3.1 | negative | v2 research missing `edge`, approved v2 SPEC + DESIGN + review | Write `src/a.py` denied; message contains `edge` | integration (hook) |
  | TC-T3.2 | positive | v1 research with one answer, approved v1 SPEC | allowed | integration |
  | TC-T3.3 | positive | lite v2 research clean, approved lite v2 SPEC (no interview review needed) | allowed | integration |
  | TC-T3.4 | edge | lint raises inside the hook | exit 1, stderr warning, no deny | integration |
  | TC-T3.5 | negative | standard v2 research with 2 areas, waiver in research whose User text was never typed | Write denied; message lists the coverage finding (AC-FR3.11) | integration |
  | TC-T3.6 | negative | v2 grill-me research with 2 areas, one Q without `**Area:**`, approved v2 SPEC | Write denied; deny lists `[mode]` and `[qa-area]`, and no `coverage`, `premortem` or `interview-review` finding (AC-FR15.2, DESIGN UC3) | integration |

- **Out of scope:** interview review findings (T4).
- **Files:** `hooks/wf_hook.py`, `tests/hooks/test_wf_hook.py`
- **Verify:** `python3 -m unittest discover -s tests/hooks` exit 0
- **Edge cases:** EC3, EC8
- **Blocked by:** T2
- **Blocks:** —
- **Parallel?** no
- **Status:** done

### T4 — Interview review lint and accept for I gaps

- **Kind:** behavior
- **Priority:** Must
- **Size:** L
- **Covers:** FR14, FR18, BR7, BR10, BR15, AC-FR14.1, AC-FR14.2, AC-FR14.3, AC-FR14.4, AC-FR14.5, AC-FR14.6, AC-FR14.7, AC-FR14.8, AC-FR14.9, AC-FR18.1, AC-FR18.2, AC-FR18.3
- **Goal:** a standard/full SPEC cannot pass lint, and code cannot be edited, while the interview review is missing or has an open gap; only the user can accept a gap.
- **Acceptance criteria:**
  - AC-FR14.1–AC-FR14.9, AC-FR18.1–AC-FR18.3
  - Given an accept row logged for R9 before this change, when the gate runs after it, then R9 still counts as accepted.
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T4.1 | negative | standard v2 research, no review file | `[interview-review] … missing` in spec kind | unit |
  | TC-T4.2 | negative | I2 `open` | finding ends with `` `accept finding: I2 <reason>` `` | unit |
  | TC-T4.3 | negative | Last Q Q12, I3 closed by Q7 | finding "not after Q12" | unit |
  | TC-T4.4 | negative | I3 closed by Q40 (absent) | finding "missing Q40" | unit |
  | TC-T4.5 | negative | I2 `accepted`, no log row | finding as open | unit |
  | TC-T4.6 | negative | Reviewer output lists I4, table has I1–I3 | finding "I4 has no row" | unit |
  | TC-T4.7 | negative | header Last Q Q10, reviewer `Last Q read: Q12` | finding | unit |
  | TC-T4.8 | edge | user accepted I2, then Gap text reworded | open again | integration (hook) |
  | TC-T4.9 | edge | prompt `accept finding: I9 x` with no I9 | context says not found; fingerprint null | integration |
  | TC-T4.10 | positive | all gaps closed or user-accepted | no interview-review finding | unit |
  | TC-T4.11 | positive | prompt `accept finding: I2 out of scope this sprint` then I2 `accepted` | gate allows (other checks pass) | integration |
  | TC-T4.12 | positive | recorded rule\|finding pair | fingerprint equals the recorded hash | unit |
  | TC-T4.13 | negative | standard v2 research clean, approved SPEC + DESIGN + spec review, no interview review | Write `src/a.py` denied; message names the interview review (AC-FR14.1) | integration (hook) |
  | TC-T4.14 | negative | same with I2 `open` | deny text contains `` `accept finding: I2 `` (AC-FR14.2) | integration |
  | TC-T4.15 | negative | I2 `accepted` by the agent, no log row | Write denied (AC-FR14.4) | integration |
  | TC-T4.16 | positive | standard research with a typed waiver, no interview review file | spec kind has no `interview-review` finding (AC-FR3.10) | unit |

- **Out of scope:** the agent that produces the review (T6).
- **Files:** `scripts/spec_lint.py`, `hooks/wf_hook.py`, `templates/INTERVIEW-REVIEW.md`, `tests/lint/test_spec_lint.py`, `tests/hooks/test_wf_hook.py`
- **Verify:** both unit suites exit 0
- **Edge cases:** EC5, EC6, EC7, EC12, EC14
- **Blocked by:** T2
- **Blocks:** T6, T7
- **Parallel?** no
- **Status:** done

### T5 — Deferred areas and SPEC interview version

- **Kind:** behavior
- **Priority:** Must
- **Size:** M
- **Covers:** FR19, FR20, BR9, AC-FR3.9, AC-FR3.10, AC-FR19.1, AC-FR19.2, AC-FR19.3, AC-FR20.1, AC-FR20.2, AC-FR20.3, AC-FR20.4, AC-FR20.5
- **Goal:** a deferred area keeps the SPEC unapprovable until answered, and a new-template SPEC cannot sit on old research.
- **Acceptance criteria:**
  - AC-FR19.1–AC-FR19.3, AC-FR20.1–AC-FR20.4 (AC-FR20.5 example part in T8)
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T5.1 | negative | latest `edge` answer `defer`, no Open questions row | `[defer-open]` | unit |
  | TC-T5.2 | positive | later Q tagged `edge` with a real answer | no `defer-open` | unit |
  | TC-T5.3 | edge | `edge` answered `n.a.` | nothing required | unit |
  | TC-T5.4 | negative | SPEC `- **Interview:** v2`, research without it | `[interview-version]` | unit |
  | TC-T5.5 | positive | SPEC line + v2 research | ok | unit |
  | TC-T5.6 | positive | no SPEC line + old research | ok | unit |
  | TC-T5.7 | positive | `templates/SPEC.md` | carries the header; `--check-templates` ok | unit |
  | TC-T5.8 | positive | deferred `edge`, SPEC Open questions row `Which edge cases … (area: edge) \| yes \| tuanhm` | no `defer-open`; the existing `open-question` finding is present (AC-FR19.2) | unit |
  | TC-T5.9 | positive | typed waiver + a `defer` answer | no `defer-open` (AC-FR3.10, BR12) | unit |
  | TC-T5.10 | edge | `**A:** để sau` on `edge` | edge covered; no `defer-open` (AC-FR3.9) | unit |

- **Out of scope:** example update (T8).
- **Files:** `scripts/spec_lint.py`, `templates/SPEC.md`, `tests/lint/test_spec_lint.py`
- **Verify:** `python3 -m unittest discover -s tests/lint` and `python3 scripts/spec_lint.py --check-templates templates` exit 0
- **Edge cases:** EC15
- **Blocked by:** T2
- **Blocks:** T8
- **Parallel?** no
- **Status:** done

### T6 — interview-reviewer agent and rubrics

- **Kind:** behavior
- **Priority:** Must
- **Size:** M
- **Covers:** FR13, FR21, AC-FR13.1, AC-FR13.2, AC-FR13.3, AC-FR13.4, AC-FR13.5, AC-FR13.6, AC-FR13.7, AC-FR21.1
- **Goal:** an independent agent finds interview gaps the lint cannot see, and the requirements reviewer flags a SPEC without the interview line.
- **Acceptance criteria:**
  - AC-FR13.1–AC-FR13.7, AC-FR21.1
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T6.1 | negative | check-kit with an unknown `IV-FOO` cited | FAIL | kit |
  | TC-T6.2 | negative | interview-reviewer without IV rules | FAIL "must apply the IV-* rubric" | kit |
  | TC-T6.3 | positive | seeded fixtures for AC-FR13.1–13.6 | each yields its gap (manual run in verify) | manual |
  | TC-T6.4 | positive | fixture with a quoted confirmation | no gap (AC-FR13.7) | manual |
  | TC-T6.5 | negative | SPEC without `- **Interview:** v2` | requirements reviewer reports RQ-HEADER minor | manual |
  | TC-T6.6 | negative | `RQ-HEADER` row removed from `rubrics/requirements.md` | check-kit FAIL | kit |

- **Out of scope:** writing the review file (discover, T7).
- **Files:** `agents/interview-reviewer.md`, `skills/review-spec/rubrics/interview.md`, `skills/review-spec/rubrics/requirements.md`, `agents/requirements-reviewer.md`, `scripts/check_structure.py`, `tests/kit/test_check_structure.py`, `tests/fixtures/interview/`
- **Verify:** `python3 -m unittest discover -s tests/kit` exit 0; `bash scripts/check-kit.sh` ok
- **Edge cases:** EC1, EC2, EC16
- **Blocked by:** T4
- **Blocks:** T7
- **Parallel?** no
- **Status:** done

### T7 — Interview rules in the skills and router

- **Kind:** behavior
- **Priority:** Must
- **Size:** M
- **Covers:** FR5, FR6, FR7, FR8, FR9, FR10, FR11, FR12, FR15, FR21, BR3, BR4, BR5, AC-FR5.1, AC-FR5.2, AC-FR6.1, AC-FR6.2, AC-FR7.1, AC-FR7.2, AC-FR8.1, AC-FR8.2, AC-FR9.1, AC-FR9.2, AC-FR9.3, AC-FR9.4, AC-FR10.1, AC-FR10.2, AC-FR10.3, AC-FR11.1, AC-FR11.2, AC-FR12.1, AC-FR12.2, AC-FR15.1, AC-FR21.2
- **Goal:** the agent interviews deeper by following written rules, in the order the user chose, and shows progress, the summary and the interview version; for each deferred area it writes the SPEC Open questions row `… (area: <key>) | yes | <owner>`.
- **Acceptance criteria:**
  - AC-FR5.1, AC-FR15.1 (text), the live-run ACs listed in Covers (verify)
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T7.1 | positive | `skills/grilling/SKILL.md` | phrases: actor / number / failure, "đủ", 3 levels; check-kit passes, fails when removed | kit |
  | TC-T7.2 | negative | live run after 2 open questions | third question is an option question (AC-FR6.2) | manual |
  | TC-T7.3 | negative | live run, business-rule question | no "(Recommended)" (AC-FR7.2) | manual |
  | TC-T7.4 | positive | live standard run; from the n.a. question offering `nfr, screens` the user picks `nfr`; after 6 areas | research has one Q tagged `nfr` only with `**User:** nfr` and no entry for `screens` (AC-FR8.1); line `coverage 6/10 — còn: <4 areas>, premortem` (AC-FR9.1, A2); summary only after the review (AC-FR10.1, AC-FR10.3) | manual |
  | TC-T7.5 | positive | `skills/grill-me/SKILL.md`, `skills/to-spec/SKILL.md` | grill-me loads `wf:grilling`, names drill-down, open-question, Recommended and context-scan rules, says no coverage gate, writes Mode grill-me, After → discover; to-spec needs `--only research` or a waiver (AC-FR15.1) | kit |
  | TC-T7.6 | positive | live run, SPEC ready | the closing summary and the approval request both say `Interview: v2` (AC-FR21.2) | manual |
  | TC-T7.7 | negative | `Interview: v2` phrase removed from `skills/discover/SKILL.md` | check-kit FAIL | kit |
  | TC-T7.8 | positive | live run on the seeded repo | Known from context has a `path:line` fact before Q1 (AC-FR11.1); first question open with example (AC-FR6.1) | manual |
  | TC-T7.9 | negative | user types "admins can do it, limit 5 per day, show an error when exceeded" | no follow-up on that branch (AC-FR5.2) | manual |
  | TC-T7.10 | negative | user chooses no area in the n.a. question | every listed area still asked (AC-FR8.2) | manual |
  | TC-T7.11 | negative | user sends an aside ("đợi chút, câu trước là gì?") | no progress line that turn (AC-FR9.2); a drill-only turn keeps the count (AC-FR9.3) | manual |
  | TC-T7.12 | negative | user corrects a summary row | correction recorded as a new Q before the SPEC (AC-FR10.2) | manual |
  | TC-T7.13 | negative | agent asks about a fact in Known from context | asked only as a quoted confirmation (AC-FR11.2) | manual |
  | TC-T7.14 | positive | user answers the pre-mortem with 2 causes | each cause drilled, tagged premortem (AC-FR12.1) | manual |
  | TC-T7.17 | negative | user answers the pre-mortem itself with "không biết" | one option question with causes built from earlier `rules` / `edge` answers; no summary until a cause is recorded (AC-FR12.2) | manual |
  | TC-T7.18 | edge | after the review, gap I2 open | line `coverage 10/10 — còn: I2` (AC-FR9.4, A2); kit phrase check that discover documents `— còn: <areas>, premortem, I<n>` | manual + kit |
  | TC-T7.15 | positive | technical choice with a code fact | Recommended cites `path:line` (AC-FR7.1) | manual |
  | TC-T7.16 | positive | user defers `data`, later answers it | SPEC Open questions row `(area: data) \| yes` written by discover, removed after the later answer | manual |

- **Out of scope:** `/wf:bug` (FR17).
- **Files:** `skills/grilling/SKILL.md`, `skills/discover/SKILL.md`, `skills/grill-me/SKILL.md`, `skills/to-spec/SKILL.md`, `hooks/router.md`, `scripts/check_structure.py`
- **Verify:** `bash scripts/check-kit.sh` ok; live run recorded in verify
- **Edge cases:** EC5, EC11
- **Blocked by:** T4, T5, T6
- **Blocks:** T8
- **Parallel?** no
- **Status:** done (kit part; live-run TCs run in verify)

### T8 — Worked example and docs

- **Kind:** chore
- **Priority:** Should
- **Size:** S
- **Covers:** FR16, AC-FR16.1, AC-FR20.5
- **Goal:** the shipped example shows a full v2 interview and passes lint, and README tells users how the new gate behaves.
- **Acceptance criteria:**
  - AC-FR16.1, AC-FR20.5 (example SPEC line)
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T8.1 | positive | `templates/examples` team-invites | check-kit "worked example lint-clean" covers research + interview review + SPEC line | kit |
  | TC-T8.2 | negative | example research with premortem removed | lint fails (kit run shows it) | kit |

- **Out of scope:** new examples.
- **Files:** `templates/examples/research/team-invites.md`, `templates/examples/reviews/team-invites-interview-review.md`, `templates/examples/specs/team-invites.md`, `README.md`, `scripts/check_structure.py`
- **Verify:** `bash scripts/check-kit.sh` ok
- **Edge cases:** none
- **Blocked by:** T5, T7
- **Blocks:** —
- **Parallel?** no
- **Status:** done
