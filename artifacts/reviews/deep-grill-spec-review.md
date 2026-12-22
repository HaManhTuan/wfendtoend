# Spec review: Deeper interview in discover

- **Slug:** `deep-grill`
- **Template:** v2
- **Profile:** standard
- **Round:** 5
- **Date:** `2026-12-22`
- **Reviewers run:** round 3: design reviewer (DESIGN) and requirements reviewer (amendment A1), both as general-purpose agents following `agents/*.md`. Rounds 1–2 (confirming the R1 blocker fix): requirements reviewer (general-purpose agent following `agents/requirements-reviewer.md`; the `wf` plugin is not loaded in this session)
- **Lint:** `spec-lint: ok (spec, design, plan, tickets)`

## Reviewed artifacts

| Artifact | Content sha256 |
|----------|----------------|
| artifacts/specs/deep-grill.md | `87900207f89aee10d1af256979606aa0d494efe2f42a14a5e5e05dfdffa5fb57` |
| artifacts/designs/deep-grill.md | `b6fb6ac630a7bfddc06a45a6934cea14523ca0d2ce8ad1aa0c7533f618c82840` |

## Findings

| ID | Severity | Rule | Location | Finding | Evidence | Suggested fix | Status |
|----|----------|------|----------|---------|----------|---------------|--------|
| R1 | blocker | RQ-TRACE | `specs/deep-grill.md:150` | Q10 says the interview review blocks the SPEC, but FR14 only blocks code edits; writes under `artifacts/` are never gated (`hooks/wf_hook.py:21`), so a SPEC can be written and approved before the review | Q10; specs :150, :256, :100 | FR + AC: for standard/full v2, spec lint fails while the interview review is missing or has an open gap | fixed — FR18 + AC-FR18.1–3; UC2-2a cites FR18 |
| R2 | major | RQ-COMP | `specs/deep-grill.md:149` | "n.a. not chosen by the user" (FR13, AC-FR13.2) is untestable: research keeps no record of options offered or the user's own reply | Q22; specs :231-232 | Q&A entry keeps the user's reply verbatim (`**User:**`), reviewer compares it | fixed — `**User:**` line (FR1, data); AC-FR13.2 uses it |
| R3 | major | RQ-EDGE | `specs/deep-grill.md:206` | A multiSelect n.a. Q tagged with every candidate area covers the areas the user did not choose (this research's Q21 is the case: screens) | Q21; specs :144, :178, :206 | n.a. question records one Q per chosen area; lint AC for the unchosen area | fixed — FR8 one entry per chosen area; BR2 one area per n.a./defer; AC-FR3.5, AC-FR8.1, EC11 |
| R4 | major | RQ-EDGE | `specs/deep-grill.md:73` | The agent picks the profile, which sets required areas and whether the reviewer runs; research and SPEC profiles are not tied | Q20, Q22 | Question for the user (RQ-c) | fixed — Q28: BR8, AC-FR3.6, permissions row, EC10 (residual risk accepted by the user) |
| R5 | major | RQ-AMB | `specs/deep-grill.md:206` | defer and n.a. both count as covered; a deferred `rules` or `edge` area passes with nothing in the SPEC | Q7, Q15 | Question for the user (RQ-a) | fixed — Q26: BR9, FR19, AC-FR19.1–3 |
| R6 | major | RQ-VER | `specs/deep-grill.md:149` | FR13 lists six checks, ACs exist for three; "too thinly" has no criterion | specs :149, :189-191 | ACs for not-drilled, missing pre-mortem branch, thin area; define thin via BR3 | fixed — FR13 defines thin via BR3; AC-FR13.4–6 |
| R7 | major | RQ-CONS | `specs/deep-grill.md:137` | grill-me writes research from the same template, so it becomes v2 and gets the coverage gate, contradicting FR15 / UC4 | specs :137, :151, :198 | Mark grill-me research `**Mode:** grill-me`; lint and gate apply coverage only to mode discover; AC | fixed — BR11 `**Mode:** grill-me`; FR15; AC-FR15.2 rewritten |
| R8 | major | RQ-EDGE | `specs/deep-grill.md:235` | A gap is `closed` by any Q-id; nothing checks the Q exists or was asked after the review | Q10; specs :95, :235 | Question for the user (RQ-b) | fixed — Q27: BR10, data rows, AC-FR14.6–7, EC12 |
| R9 | major | RQ-CONS | `specs/deep-grill.md:89` | Summary (FR10) is confirmed before the review; gaps closed later never appear in a confirmed summary | Q10, Q24 | Question for the user (RQ-d) | fixed — Q29: UC1 steps 7–8, UC2, FR10, AC-FR10.3 |
| R10 | minor | RQ-TRACE | `specs/deep-grill.md:187` | AC-FR12.2 invents a fixed list of causes; FR6 says options come from the user's answer | Q19(4) | Options built from the user's answer | fixed — AC-FR12.2 builds options from earlier answers |
| R11 | minor | RQ-TRACE | `specs/deep-grill.md:289` | EC9, EC10, UC4-1a and success metric 2 numbers have no Q and cite ACs that do not test them | specs :44-45, :130, :229, :289-290 | Add ACs or drop; mark numbers as assumptions | fixed — EC9 → AC-FR3.7; old EC10 and UC4-1a dropped; metric windows marked as proposals confirmed by approval |
| R12 | minor | RQ-VER | `specs/deep-grill.md:22` | G3 has no success metric | Q17 | Measurable signal (waivers / "đủ" stops per task) | fixed — third success metric for G3 (proposal, confirmed by approval) |
| R13 | minor | RQ-COMP | `specs/deep-grill.md:150` | What an `I<n>` accept binds to is unstated; whether `skip grill:` also skips the review is unstated | `hooks/wf_hook.py:171, :327-336` | Fingerprint = Area + Gap text; `skip grill:` skips the review too | fixed — FR14: accept bound to Area + Gap; `skip grill:` waives the review; AC-FR14.8 |
| R14 | minor | RQ-COMP | `specs/deep-grill.md:199` | Example `team-invites` is standard: needs a premortem Q and an interview-review example to stay lint-clean | `templates/examples/research/team-invites.md:7` | Add both to FR16 / AC | fixed — FR16, AC-FR16.1 |
| R15 | minor | RQ-AMB | `specs/deep-grill.md:149` | Glossary lacks coverage, area, gap, interview review, pre-mortem, drill-down, Known from context; "Accepted finding" is R-only | `GLOSSARY.md:14, :35` | Add terms; one word "gap"; extend Accepted finding and Edit gate | fixed — GLOSSARY: Area, Coverage, Drill-down, Known from context, Pre-mortem, Interview review, Gap; Accepted finding and Edit gate extended |
| R16 | blocker | RQ-CONS | `specs/deep-grill.md:156` | The R13 fix says `skip grill:` waives the review, but FR3, FR4 and FR18 have no waiver exception: a waived standard task fails research and spec lint and can never edit code | specs :85, :141, :142, :152, :156; `hooks/wf_hook.py:277` | Waiver exception in FR3/FR4/FR18 + ACs | fixed — BR12; FR3, FR4, FR18; AC-FR3.10, AC-FR3.11 |
| R17 | major | RQ-EDGE | `specs/deep-grill.md:235` | A `/wf:feature` task whose research says `**Mode:** grill-me` or `cited` falls back to the one-answer rule; the mode is agent-written | Q3, Q4; `hooks/wf_hook.py:277` | Question for the user (RQ-e) | fixed — Q30: BR14; FR3; AC-FR3.12; EC13 |
| R18 | major | RQ-AMB | `specs/deep-grill.md:226` | How lint recognizes n.a. / defer is undefined (token, language) | Q7, Q26 | Define the token | fixed — BR13 (`n.a.` / `defer` token, any chat language); AC-FR3.9 |
| R19 | major | RQ-CONS | `specs/deep-grill.md:202` | A confirmation question allowed by FR11 becomes a blocking "answerable from context" gap under FR13 | Q12 | Exclude quoted confirmations | fixed — FR13 wording; AC-FR13.3 narrowed; AC-FR13.7 |
| R20 | minor | RQ-AMB | `specs/deep-grill.md:153` | Which FR3 checks run for grill-me research is unstated | specs :153, :255 | List them + AC | fixed — BR11 lists them; FR3; AC-FR15.2 |
| R21 | minor | RQ-COMP | `specs/deep-grill.md:258` | `**User:**` is required by data but not linted | specs :141, :258 | Lint + AC | fixed — FR3; AC-FR3.8 |
| R22 | minor | RQ-AMB | `specs/deep-grill.md:147` | Progress line shows 10/10 while pre-mortem and gaps remain | G2; FR9 | Count pre-mortem, list gaps | fixed — FR9; SCR2; AC-FR9.4 |
| R23 | minor | RQ-VER | `specs/deep-grill.md:46` | Metric 3 counts "đủ that ends a whole interview", which does not exist | specs :46 | Count "đủ" branch stops | fixed — metric 3 counts waivers + "đủ" branch stops, target ≤ 3 (proposal) |
| R24 | minor | RQ-EDGE | `specs/deep-grill.md:245` | Nothing checks the review file lists every gap the reviewer returned | Q22, Q27 | Question for the user (RQ-f) | fixed — Q31: BR15; FR14; AC-FR14.9; EC14 |
| R25 | major | DS-CONTRACT | `designs/deep-grill.md:27` | Deferred area has no exit: the blocking Open questions row fails lint forever | BR9, FR19; `scripts/spec_lint.py:425-433` | Latest answered Q decides; a later real answer resolves it | fixed — design driver: latest Q for the area; test `test_defer_resolved_by_later_answer` |
| R26 | major | DS-SEC | `designs/deep-grill.md:22` | Agent can drop `**Interview:** v2` and fall back to the one-answer gate | `hooks/wf_hook.py:113-122` | Question for the user | fixed — Q32: SPEC amendment A1 (`interview-version`), STRIDE row, test row |
| R27 | major | DS-FIT | `designs/deep-grill.md:71` | `to-spec` and grill-me's After route a grill-me research into a SPEC that then fails `mode` / FR18 | `skills/to-spec/SKILL.md`, `skills/grill-me/SKILL.md` | Route to discover; to-spec requires v2 discover research or a waiver | fixed — components to-spec, grill-me After; phrase checks |
| R28 | minor | DS-FIT | `designs/deep-grill.md:69` | Coverage-only rules put in grilling, which other skills load | SPEC FR8, FR9 | Put them in discover | fixed — grilling keeps caller-neutral rules; discover owns n.a. batch, progress line, pre-mortem |
| R29 | minor | DS-FIT | `designs/deep-grill.md:34` | How research loads and whether it joins TEMPLATE_FILES / --hash is unstated | `scripts/spec_lint.py:21-24, :713-745` | State it | fixed — driver "Loading research" |
| R30 | minor | DS-CONTRACT | `designs/deep-grill.md:264` | Deny truncates at 8 findings; accept hint not promised | `hooks/wf_hook.py:34` | One coverage finding; backticked accept hint | fixed — driver "Deny names every missing area" |
| R31 | minor | DS-SIMPLE | `designs/deep-grill.md:23` | Interview-review findings could be listed twice | `hooks/wf_hook.py:183-230` | One owner | fixed — spec kind owns them; one lint call |
| R32 | minor | DS-SEC | `designs/deep-grill.md:200` | Agent can lower `Last Q at review` | BR10, BR15 | Reviewer prints `Last Q read`; lint compares | fixed — data row, agent contract, test |
| R33 | minor | DS-DATA | `designs/deep-grill.md:64` | Moving the fingerprint could change existing R hashes | `hooks/wf_hook.py:170-175` | Same formula + regression test | fixed — driver "Existing accepts keep matching"; test |
| R34 | minor | DS-OBS | `designs/deep-grill.md:283` | No component writes the metric-3 counts | SPEC metric 3 | discover run-log entry or count from research | fixed — discover writes it; cross-check from `**User:** đủ` |
| R35 | minor | DS-DATA | `designs/deep-grill.md:329` | Rollback needs `## Q&A log` heading kept | `hooks/wf_hook.py:114` | State it | fixed — driver "Loading research" |
| R36 | major | RQ-CONS | `specs/deep-grill.md:366` | A1 pointed at FR3 (research lint, which never loads non-v2 research) and had no FR id | A1 vs FR3, BR6 | New spec-kind FR | fixed — FR20, data row, BR6 exception in A1 |
| R37 | major | RQ-EDGE | `specs/deep-grill.md:366` | Research from before the upgrade + SPEC from the new template is locked, contrary to Q18 | Q18, Q32 | Question for the user (RQ-g) | fixed — Q33: lock and convert; AC-FR20.4, EC15 |
| R38 | major | RQ-EDGE | `specs/deep-grill.md:366` | Agent can still drop the line from both files | Q32, R26 | Question for the user (RQ-h) | fixed — Q34: FR21 (shown at approval, reviewer RQ-HEADER minor); EC16 |
| R39 | minor | RQ-VER | `specs/deep-grill.md:366` | A1's ACs had unparsed ids and no positive case | SPEC template id rule | Number under the new FR | fixed — AC-FR20.1–20.5, AC-FR21.1–21.2 |
| R40 | minor | RQ-COMP | `specs/deep-grill.md:154` | Example SPEC does not show the A1 header | FR16 | Extend the example | fixed — AC-FR20.5 |
| R41 | blocker | PL-TRACE | `tickets/deep-grill.md:76-87` | Must AC-FR3.4 (n.a. covers its area) has no test | AC-FR3.4, BR2 | Add a case | fixed — TC-T2.11; plan S2 Tests |
| R42 | major | PL-TRACE | `tickets/deep-grill.md:172-180` | AC-FR19.2 (row present) not in T5 | AC-FR19.2 | Add a case | fixed — TC-T5.8 |
| R43 | major | PL-TRACE | `tickets/deep-grill.md:139-145` | Negative edit-gate ACs tested only at lint level | AC-FR14.1/14.2/14.4, AC-FR3.11, AC-FR15.2 | Hook integration cases | fixed — TC-T3.5, TC-T3.6, TC-T4.13–TC-T4.15; AC-FR3.11 in Covers |
| R44 | major | PL-TEST | `tickets/deep-grill.md:84` | Waiver skipping review / FR19 never proven | BR12, AC-FR3.10 | Cases in T4, T5 | fixed — TC-T4.16, TC-T5.9 |
| R45 | major | PL-TEST | `tickets/deep-grill.md:230-237` | Live-run ACs have no stated input | T7 | Scripted live run | fixed — TC-T7.7–TC-T7.16 with inputs (scripted run chosen; confirm at plan approval) |
| R46 | minor | PL-ENV | `plans/deep-grill.md:184` | Scratch repo contents unstated | AC-FR11.1 | Name the seed | fixed — seeded repo with `src/notes.py` and a standard feature request |
| R47 | minor | PL-ORDER | `plans/deep-grill.md:180` | S3/S4/S5 order unstated; S3 fixture breaks after S4 | `hooks/wf_hook.py:203` | Order + lite fixture | fixed — S3 → S4 → S5; TC-T3.3 lite; S4 updates standard fixtures |
| R48 | minor | PL-TEST | `plans/deep-grill.md:89` | S2 Run misses hook tests | S2 Files | Add hook suite | fixed |
| R49 | minor | PL-TRACE | `plans/deep-grill.md:41` | FR11 row cites the wrong case | FR11 | Cite live-run cases | fixed — TC-T7.8, TC-T7.13 |
| R50 | minor | PL-TEST | `tickets/deep-grill.md:232-236` | FR21 kit checks and AC-FR3.9 defer half untested | DESIGN test strategy | Kit cases + T5 case | fixed — TC-T6.6, TC-T7.7, TC-T5.10 |
| R51 | minor | PL-TRACE | `plans/deep-grill.md:147` | No skill step writes the `(area: <key>)` open-question row | DESIGN driver | discover writes it | fixed — S7 Change, T7 Goal, TC-T7.16, phrase check |
| R52 | minor | PL-RISK | `plans/deep-grill.md:195-204` | Release 2.1.0 not placed | DESIGN rollout | Won't do line | fixed — separate `/wf:release` task; rollback row points to it |
| R53 | minor | PL-DOD | `plans/deep-grill.md:191` | DoD lacks verify recording and metric-3 log | `.claude/CLAUDE.md` | DoD items | fixed |
| R54 | blocker | PL-TRACE | `tickets/deep-grill.md:257` | AC-FR9.4's state (pre-mortem not asked, gap open) is unreachable under the UC1 order | SPEC AC-FR9.4, UC1 steps 6–7 | Reword the AC or test at a seam | fixed — amendment A2 rewords AC-FR9.4 to `11/11 — còn: I2`; TC-T7.18 + kit phrase check |
| R55 | major | PL-TRACE | `tickets/deep-grill.md:256` | AC-FR12.2 not run with its input | AC-FR12.2 | Split the case | fixed — TC-T7.17 |
| R56 | major | PL-TRACE | `tickets/deep-grill.md:246` | AC-FR9.1 says `6/10`, FR9 counts pre-mortem (`/11`) | FR9, AC-FR9.1 | SPEC amendment | fixed — A2 (`6/11 — còn: <4 areas>, premortem`); TC-T7.4 |
| R57 | major | PL-TRACE | `tickets/deep-grill.md:117` | TC-T3.6 expects the old rule for v2 grill-me research, contrary to DESIGN UC3 | DESIGN UC3, BR11 | Test lint findings via the gate | fixed — TC-T3.6 rewritten; plan test renamed |
| R58 | minor | PL-TRACE | `tickets/deep-grill.md:246` | AC-FR8.1's Then not asserted; script acts on nfr twice | AC-FR8.1 | Assert entries; defer another area | fixed — TC-T7.4 asserts; TC-T7.16 uses `data` |
| R59 | minor | PL-ORDER | `plans/deep-grill.md:145` | S7 writes the row S5 parses but does not depend on S5 | plan order rule | Add the edge | fixed — S5 → S7, T5 → T7 |
| R60 | minor | PL-TRACE | `tickets/deep-grill.md:247` | TC-T7.5 / TC-T7.6 assert only part of AC-FR15.1 / AC-FR21.2 | AC-FR15.1, AC-FR21.2 | Extend | fixed |
| R61 | major | RQ-CONS | `specs/deep-grill.md:193` | A2 text not applied to the AC rows | specs :193, :195 vs :379 | Rewrite the rows marked (A2) | fixed — FR9, AC-FR9.1, AC-FR9.4, AC-FR12.1 rewritten (A2) |
| R62 | minor | RQ-AMB | `specs/deep-grill.md:202` | "Coverage" meant areas in GLOSSARY but areas + pre-mortem in FR9 | GLOSSARY:16; FR9 | One meaning | fixed — Q35: count = areas only, matching GLOSSARY; AC-FR12.1 When fixed |
| R63 | minor | RQ-TRACE | `specs/deep-grill.md:379` | A2 moved the format away from the user's own Q19 example | Q19 | Ask the user | fixed — Q35 keeps `/10` |

## Notes

- The fixes for R16–R24 (including Q30, Q31) were made after round 2 and were not re-reviewed: `artifact-review` allows one confirming re-run per round. The hash covers the SPEC after those fixes.
- Round 1: 1 blocker, 8 major, 6 minor. Round 2: 1 blocker (R16, introduced by the R13 fix), 3 major, 5 minor. Against this task's own target (≤ 2 major+ in round 1) the interview that produced this SPEC — run under the old rules — failed.

- Round 3: design 0 blocker / 3 major / 8 minor (R25–R35); amendment 0 blocker / 3 major / 2 minor (R36–R40). All fixed after the reviewers ran; no blocker, so no confirming re-run (artifact-review step 4). Hashes cover the files after those fixes.
- SPEC hash refreshed after the review only because the A1 Amendments row's "Approved by" cell changed from `pending` to `tuanhm, 2026-12-22` (the hash does not exclude the Amendments table). No reviewed text changed.
- Round 4 (plan): 1 blocker, 5 major, 7 minor (R41–R53); confirming re-run: R41–R53 hold, new 1 blocker, 3 major, 3 minor (R54–R60), fixed after it; per artifact-review no further plan re-run. R54/R56 needed SPEC amendment A2, sent to the requirements reviewer.
- Round 5 (requirements reviewer on A2): 0 blocker, 1 major, 2 minor (R61–R63), fixed after it (Q35); no blocker, so no further re-run. SPEC hash covers the file after those fixes.
- SPEC hash refreshed again only because A2's "Approved by" cell changed from `pending` to `tuanhm, 2026-12-22`.

## Questions for the user

| ID | Question | From finding | Answer (Q-id) |
|----|----------|--------------|---------------|
| RQ-a | What must a deferred area produce in the SPEC; do defer and n.a. differ? | R5 | Q26 |
| RQ-b | Closing a gap: a later Q-id (lint-checked) is enough, or re-run the reviewer? | R8 | Q27 |
| RQ-c | Who picks the profile; must research and SPEC profiles match? | R4 | Q28 |
| RQ-d | Review before the summary, or re-show the summary after gaps close? | R9 | Q29 |
| RQ-e | Tie coverage to feature/greenfield tasks regardless of the Mode line, or accept the risk? | R17 | Q30 |
| RQ-g | Research before the upgrade + SPEC after: lock or omit the line? | R37 | Q33 |
| RQ-h | Agent drops the line from both files: accept or show at approval? | R38 | Q34 |
| RQ-i | Progress count: /10 with premortem listed, or /11? | R63 | Q35 |
| RQ-f | Accept that a reviewer gap could be left out of the file, or record and lint the reviewer's raw output? | R24 | Q31 |

## Accepted findings

| ID | User text | Date |
|----|-----------|------|
- DESIGN hash refreshed for amendment A3 (dual-review P2, approved by tuanhm 2026-12-22): one driver row reworded to match FR14/FR18 and the DESIGN's own API contract; not re-reviewed (a wording fix that removes a contradiction, no new behavior).
