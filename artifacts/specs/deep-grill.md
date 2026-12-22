# SPEC: Deeper interview in discover

- **Slug:** `deep-grill`
- **Template:** v2
- **Profile:** standard
- **Status:** approved
- **Date:** `2026-12-22`
- **Owner:** tuanhm
- **Supersedes:** none
- **Research:** `artifacts/research/deep-grill.md`

## Problem & context [L S F]

The `discover` interview is shallow. The edit gate opens on a single answered `**A:**` line (`hooks/wf_hook.py:113-122`). `grilling` has no rule to follow up a vague answer. The agent writes every option and marks one "(Recommended)", so the user clicks it. The ten coverage areas in `discover` are advice that nothing records, and no one reviews the interview itself before the SPEC is written. Past tasks opened the gate after 0, 4 and 8 questions (research). The result: after grilling, the user rewrites the requirements by hand (business rules, error flows and edge cases, goals and scope, roles and screens — Q13, Q15).

## Goals & non-goals [S F]

**Goals**

- G1: a SPEC written after `discover` needs no rewrite of rules, error flows, scope or roles by the user.
- G2: the interview cannot end while a required area was never asked, and the user can see how much is left.
- G3: deeper interviewing does not make the user give up on it (fatigue, heavy small tasks, pointless follow-ups, typing cost — Q17).

**Non-goals**

- Changing the `/wf:bug` flow (Q4).
- Counting questions as a measure of depth (Q3).
- Machine-checking the meaning of an answer in the hook; meaning is the reviewer's job (Q22).

## Stakeholders & roles [S F]

| Role | Who / how many | Needs from this feature | Served when |
|------|----------------|-------------------------|-------------|
| User (requester) | 1 per task; tuanhm today | Be asked what matters, not more; see progress; mark areas n.a. or defer | SPEC needs no rewrite; interview ends with a summary they confirmed |
| Main agent | the session running `discover` / `grill-me` | Clear rules: what to ask, when to dig, when to stop | Every required area has an answered, tagged question |
| Interview reviewer | new read-only subagent `interview-reviewer` | Research file and its context section | Gaps listed with ids I1…, each with evidence |
| Hook + lint | `hooks/wf_hook.py`, `scripts/spec_lint.py` | A parseable research format | Gate decision follows coverage and open gaps |
| Approver | tuanhm | Agree scope and gate strictness | Approval recorded below |

## Success metrics [S F]

| Metric | Unit | Baseline | Target | Measured when / how |
|--------|------|----------|--------|---------------------|
| Findings of severity major or blocker in the first `requirements-reviewer` round | count per task | unmeasured (no real spec review in this repo yet) | ≤ 2 | first spec-review file of each of the next 3 standard tasks (window of 3: proposal, confirmed by approving this SPEC); recorded at retro |
| Requirement sections the user rewrote after approval of the interview summary | count per task | unmeasured (user reports "I rewrite the requirements", Q13) | 0 | user statement at retro of the next 3 tasks (target and window: proposal, confirmed by approving this SPEC) |
| `skip grill:` waivers plus "đủ" branch stops (G3) | count per task | unmeasured | ≤ 3 | run logs and research of the next 3 tasks (proposal, confirmed by approving this SPEC) |

- **Not success:** more questions asked per task with the same number of reviewer findings.

## Scope [L S F]

**In scope**

- Must: research v2 format with area tags and context section (FR1, FR2); coverage lint (FR3); coverage gate (FR4); drill-down rule (FR5); open-question rule (FR6); "(Recommended)" rule (FR7); batched n.a. (FR8); progress line (FR9); closing summary (FR10); context scan (FR11); pre-mortem (FR12); interview reviewer (FR13); interview-review gate and `accept finding: I<n>` (FR14); grill-me rules (FR15); SPEC blocked by an open interview review (FR18); deferred areas as blocking open questions (FR19).
- Should: worked example research in v2 form (FR16).

**Out of scope**

- Won't (this iteration): `/wf:bug` interview changes (FR17) — revisit if bug notes show the same rewrite problem.
- Won't: coverage in `/wf:status` or SessionStart (Q24 not chosen) — revisit if users lose track across sessions.
- Won't: a typed `skip area:` command (Q7).
- Won't: hook-level proof that an n.a. answer came from the user (Q22) — reviewer checks it.

## Use cases [S F]

### UC1 — Interview a feature to full coverage

- **Actor:** Main agent, with the User answering
- **Preconditions:** `/wf:feature` or `/wf:greenfield` started; slug set; no `skip grill:` waiver.
- **Trigger:** `discover` loads `wf:grilling`.
- **Main flow:**
  1. Agent scans code, artifacts and `GLOSSARY.md`, and writes `## Known from context` (FR11).
  2. Agent asks the problem area with one open question with an example answer (FR6).
  3. Agent proposes the profile with a reason under `## Profile` (BR8), and asks the required areas, up to 4 independent questions per call, tagging each Q with `**Area:**` (FR1).
  4. For each vague answer, agent asks a follow-up naming the missing criterion (FR5).
  5. Each turn ends with a progress line (FR9).
  6. standard/full: agent asks the pre-mortem as an open question and drills each cause (FR12).
  7. standard/full: the interview review runs and its gaps are closed (UC2).
  8. Agent shows the closing summary table, including the profile and its reason; user confirms or corrects (FR10).
- **Alternate flows:**
  - 3a. Several areas plausibly do not apply → one multiSelect "which areas do NOT apply?"; each chosen area is recorded as n.a. by the user (FR8).
  - 4a. User answers "đủ" → the branch stops; the answer records "đủ" and the missing criterion (FR5).
  - 1a. Greenfield with no code → `## Known from context` says `greenfield: no code yet`.
- **Exception flows:**
  - 3b. User types `skip grill: …` → existing waiver path; neither coverage nor the interview review is required.
  - 8a. User corrects the summary → agent asks or records the correction as a new Q before writing the SPEC.
- **Postconditions:** research lint for coverage passes (FR3).

### UC2 — Review the interview (standard/full)

- **Actor:** Main agent, Interview reviewer, User
- **Preconditions:** UC1 reached step 7 (coverage complete, summary not yet shown); profile is standard or full.
- **Trigger:** agent believes coverage is complete.
- **Main flow:**
  1. Agent runs `interview-reviewer` with the slug (FR13).
  2. Reviewer returns gaps I1…; agent writes `artifacts/reviews/<slug>-interview-review.md` with the last Q-id present at review time.
  3. Agent asks the user about each open gap; each answered gap is closed with the new Q-id that closed it (BR10).
  4. With no open gap, agent returns to UC1 step 8 (summary), then writes the SPEC.
- **Alternate flows:**
  - 3a. User types `accept finding: I2 <reason>` → hook logs it; gap I2 becomes `accepted` (FR14).
- **Exception flows:**
  - 2a. Reviewer fails or returns nothing parseable → agent reports it; spec lint stays failed until a review file exists (FR18).
  - 3b. User types `accept finding: I9 …` for an id not in the file → hook says it was not found; nothing changes.
- **Postconditions:** interview review has no open gap; the summary may be shown.

### UC3 — Gate a code edit on coverage

- **Actor:** Hook
- **Preconditions:** current slug's research has `**Interview:** v2`.
- **Trigger:** Edit / Write outside `artifacts/`, `docs/adr/`, `GLOSSARY.md`.
- **Main flow:**
  1. Hook runs the research lint for the slug.
  2. Coverage complete, and for standard/full no open interview gap → existing SPEC / DESIGN / review checks follow.
- **Alternate flows:**
  - 1a. Research has no `**Interview:** v2` → old rule (one answered `**A:**`).
- **Exception flows:**
  - 2a. A required area has no answered Q → deny, naming the missing areas.
  - 2b. Lint crashes → fail open with a warning (existing behavior).
- **Postconditions:** edit allowed or denied with a reason the user can act on.

### UC4 — Grill a non-code decision

- **Actor:** Main agent via `grill-me`
- **Preconditions:** user asked to be grilled on a decision.
- **Trigger:** `grill-me` loads `wf:grilling`.
- **Main flow:**
  1. Agent scans context, asks with the drill-down, open-question and "(Recommended)" rules (FR15).
  2. Agent records answers in `artifacts/research/<slug>.md` with `**Mode:** grill-me` (BR11).
- **Alternate flows:**
  - 2a. The decision turns into software → agent offers `discover`, which then applies the coverage rules.
- **Exception flows:**
  - 1a. A question is answerable from Known from context → agent asks only to confirm it (FR11).
- **Postconditions:** decisions recorded; no coverage gate applies.

## Functional requirements [L S F]

| ID | Requirement | Priority | Source | Use case |
|----|-------------|----------|--------|----------|
| FR1 | The research template shall carry `**Interview:** v2` and `**Profile:**` header lines, and every Q&A entry shall carry one or more `**Area:**` keys from: problem, roles, flows, rules, data, screens, edge, nfr, scope, constraints, premortem, and a `**User:**` line with the user's reply verbatim (the chosen option labels, or the typed text). | Must | Q5, Q11, Q18, Q22 | UC1 |
| FR2 | The research template shall have a `## Known from context` section holding facts with `path:line`, or `greenfield: no code yet`. | Must | Q12 | UC1 |
| FR3 | The lint shall check a v2 research file: header lines present, non-empty Known from context, every Q tagged with known area keys and carrying a non-placeholder `**User:**` line; and, for mode discover without a waiver (BR11, BR12): known profile, every required area (BR1) answered, for standard/full a premortem Q answered, an n.a. or defer answer tagged with exactly one area (BR2), and the research profile equal to the SPEC profile when a SPEC exists (BR8); and Mode discover whenever a SPEC exists (BR14). | Must | Q3, Q5, Q9, Q11, Q12, Q28, Q30 | UC1, UC3 |
| FR4 | The edit gate shall, for v2 research, replace the "one answered `**A:**`" rule with "research lint clean, or a user-typed waiver (BR12)" and name the missing areas when it denies. | Must | Q3, Q18 | UC3 |
| FR5 | `grilling` shall require a follow-up when an answer lacks a criterion of BR3, shall name that criterion in the follow-up, shall forbid a follow-up when all criteria are met, and shall stop a branch on "đủ" or after 3 follow-up levels. | Must | Q8, Q19 | UC1 |
| FR6 | `grilling` shall ask the problem area and the pre-mortem as open free-text questions with an example answer, at most 2 open questions per task, and drill further with options built from the user's own answer. | Must | Q6, Q19 | UC1 |
| FR7 | `grilling` shall mark an option "(Recommended)" only when its description names a technical basis (code `path:line`, a standard, a measured fact), never for business or preference questions. | Must | Q6 | UC1, UC4 |
| FR8 | `grilling` shall offer one multiSelect question "which areas do NOT apply?" to close several areas as n.a. at once, recording one Q entry per chosen area, each tagged with that area only; unchosen areas get no entry from that question. | Must | Q7, Q19 | UC1 |
| FR9 | `discover` shall end each interview turn with a progress line `coverage <done>/<required areas> — còn: <areas>`, then (standard/full) `premortem` while it is not answered and open interview gaps by id; neither is counted (A2). | Must | Q19, Q24, Q35 | UC1 |
| FR10 | `discover` shall, after coverage is complete and (standard/full) every interview gap is closed or accepted, show one closing summary table (profile with its reason, then area → decision → Q-ids) and wait for the user to confirm or correct it before writing the SPEC. | Must | Q24, Q29 | UC1 |
| FR11 | `discover` and `grill-me` shall scan code, existing artifacts and `GLOSSARY.md` before the first question, record facts under Known from context, and not ask what is recorded there except to confirm it. | Must | Q2, Q12 | UC1, UC4 |
| FR12 | `discover` shall, for standard/full, ask the pre-mortem ("3 months later this failed or nobody uses it — why?") and treat each cause as a branch to drill. | Must | Q11 | UC1 |
| FR13 | A read-only agent `interview-reviewer` shall read the research file and return gaps with ids I1…, each with area, evidence (Q-id or missing area) and a suggested question, checking: area tags that do not match the question; n.a. or defer answers whose `**User:**` line does not show the user choosing it; answers missing a BR3 criterion with no follow-up and no "đủ"; pre-mortem causes with no drilled Q; questions answerable from Known from context that do not quote the recorded fact as a confirmation; and thin areas — a required area whose answers give no actor, number or failure behavior for any rule, flow or edge case it feeds (BR3). | Must | Q2, Q10, Q22 | UC2 |
| FR14 | For standard/full v2 research, lint and the edit gate shall require `artifacts/reviews/<slug>-interview-review.md` with every gap `closed` (BR10) or `accepted`; the hook shall accept `accept finding: I<n> <reason>` typed by the user, log it bound to the gap's Area + Gap text, and treat an `accepted` gap without a matching log row as open; lint shall fail when an `I<n>` in `## Reviewer output` has no row in the gaps table (BR15). `skip grill:` waives this review too. | Must | Q10, Q23, Q27, Q31 | UC2, UC3 |
| FR15 | `grill-me` shall apply FR5, FR6, FR7 and FR11 and write `**Mode:** grill-me`; lint and gate shall apply coverage, the interview review and FR18 only to research with mode `discover` (BR11). | Must | Q4 | UC4 |
| FR16 | The worked example `team-invites` (standard) shall be rewritten in v2 form with a premortem Q, and gain an example `team-invites-interview-review.md`, all lint-clean. | Should | Q5, Q10, Q11 | UC1, UC2 |
| FR17 | The `/wf:bug` flow shall get the same interview rules. | Won't | Q4 | UC1 |
| FR18 | For standard/full v2 discover research without a user-typed waiver (BR12), spec lint (kind spec) shall fail while `<slug>-interview-review.md` is missing or has an open gap, so the SPEC cannot pass lint or be approved. | Must | Q10 | UC2 |
| FR20 | (A1) Spec lint shall fail when the SPEC header has `- **Interview:** v2` and the research for that slug lacks `**Interview:** v2`; the SPEC template shall carry that header line. | Must | Q32, Q33 | UC3 |
| FR21 | (A1) `discover` shall state the interview version (`Interview: v2` or `Interview: old — old gate`) in the closing summary and the SPEC approval request, and `requirements-reviewer` shall report a minor finding when the SPEC lacks `- **Interview:** v2`. | Must | Q34 | UC1 |
| FR19 | For a deferred area, spec lint shall require an Open questions row with Blocks = yes naming that area; an n.a. area needs nothing. | Must | Q26 | UC1 |

## Acceptance criteria [L S F]

| ID | FR | Type | Given | When | Then |
|----|----|------|-------|------|------|
| AC-FR1.1 | FR1 | positive | `templates/RESEARCH.md` after the change | it is read | it has `**Interview:** v2`, `**Profile:**`, and the Q block shows `**Area:**` |
| AC-FR1.2 | FR1 | negative | v2 research with `### Q3.` whose `**Area:**` is `pricing` | lint runs | finding "unknown area `pricing`" on that line |
| AC-FR1.3 | FR1 | negative | v2 research with `### Q4.` without an `**Area:**` line | lint runs | finding "Q4 has no area" |
| AC-FR2.1 | FR2 | positive | v2 research with Known from context `greenfield: no code yet` | lint runs | no finding for that section |
| AC-FR2.2 | FR2 | negative | v2 research with an empty Known from context | lint runs | finding "Known from context is empty" |
| AC-FR3.1 | FR3 | positive | lite v2 research with answered Qs tagged problem, flows, rules, edge, scope, constraints | lint runs | `research` part clean |
| AC-FR3.2 | FR3 | negative | standard v2 research where no answered Q is tagged `data` | lint runs | finding "area not covered: data" |
| AC-FR3.3 | FR3 | negative | standard v2 research covering all 10 areas, no `premortem` Q | lint runs | finding "pre-mortem missing" |
| AC-FR3.4 | FR3 | edge | standard v2 research where `screens` is only covered by `**A:** n.a. — CLI only` | lint runs | `screens` counts as covered |
| AC-FR3.5 | FR3 | negative | v2 research with `**Area:** nfr, screens` on an answer `n.a.` | lint runs | finding "an n.a. / defer answer must carry exactly one area" |
| AC-FR3.6 | FR3 | negative | v2 research `**Profile:** lite`, SPEC `**Profile:** standard` | lint runs | finding "research profile lite ≠ SPEC profile standard" |
| AC-FR3.8 | FR3 | negative | v2 research with `### Q4.` without a `**User:**` line | lint runs | finding "Q4 has no User line" |
| AC-FR3.9 | FR3 | edge | v2 discover standard research with `**A:** để sau, chưa rõ` tagged `edge` | lint runs | treated as a normal answer (no defer token): `edge` covered, no FR19 check |
| AC-FR3.10 | FR3 | positive | v2 standard discover research with only 2 areas, a `## Waiver` whose User text the user typed as `skip grill: …` | research lint and spec lint run | no coverage, pre-mortem or interview-review finding |
| AC-FR3.11 | FR3 | negative | same, but the waiver User text was never typed by the user | edit attempted | denied; coverage findings listed |
| AC-FR3.12 | FR3 | negative | `artifacts/specs/x.md` exists; v2 research for `x` says `**Mode:** grill-me` | lint runs | finding "a task with a SPEC needs Mode discover" |
| AC-FR3.7 | FR3 | negative | v2 research with no `**Profile:**` line, or `**Profile:** medium` | lint runs | finding "profile missing or unknown" |
| AC-FR4.1 | FR4 | negative | current slug with v2 research missing area `edge`, approved SPEC | agent writes `src/a.py` | denied; message lists `edge` |
| AC-FR4.2 | FR4 | positive | v1 research (no Interview line) with one answered Q and an approved v1 SPEC | agent writes `src/a.py` | allowed (old rule) |
| AC-FR4.3 | FR4 | edge | v2 research and a lint crash | agent writes `src/a.py` | allowed with a fail-open warning |
| AC-FR5.1 | FR5 | positive | `skills/grilling/SKILL.md` after the change | it is read | it states the three criteria, the "name the missing one" rule, "đủ" and the 3-level limit |
| AC-FR5.2 | FR5 | negative | live run: user answers "admins can do it, limit 5 per day, show an error when exceeded" | agent continues | no follow-up on that branch (all criteria met) |
| AC-FR6.1 | FR6 | positive | live `/wf:feature` run | the first question is asked | it is free text about the problem with an example answer, not an option list |
| AC-FR6.2 | FR6 | negative | live run after 2 open questions | agent asks a third | it is an option question (no third open question) |
| AC-FR7.1 | FR7 | positive | live run, a technical choice with a code fact | agent asks | the Recommended option cites `path:line` or a standard |
| AC-FR7.2 | FR7 | negative | live run, a business rule question (e.g. expiry days) | agent asks | no option carries "(Recommended)" |
| AC-FR8.1 | FR8 | positive | live run, lite task; user picks `nfr` from the n.a. question listing `nfr, screens` | agent records | one Q entry tagged `nfr` only, its `**User:**` line shows `nfr`; no entry for `screens` |
| AC-FR8.2 | FR8 | negative | live run, user chooses none in the n.a. question | agent continues | every listed area is still asked |
| AC-FR9.1 | FR9 | positive | live run, standard, 6 areas answered | turn ends | (A2) last line `coverage 6/10 — còn: <4 open areas>, premortem` |
| AC-FR9.2 | FR9 | negative | live run, a turn that asks no interview question (e.g. only answers the user's aside) | turn ends | no progress line, so the count is never shown for a turn that did not move the interview |
| AC-FR9.4 | FR9 | edge | (A2) standard live run, 10 areas and the pre-mortem done, interview review run with gap I2 open | turn ends | `coverage 10/10 — còn: I2` |
| AC-FR9.3 | FR9 | edge | live run, a turn that only drills an existing area | turn ends | progress line still shown, count unchanged |
| AC-FR10.1 | FR10 | positive | standard live run, coverage complete and interview gaps closed | agent closes the interview | one table (profile + reason, then area → decision → Q-ids) is shown and the agent waits |
| AC-FR10.3 | FR10 | negative | standard live run, coverage complete, interview review not yet run | agent continues | no summary yet; the interview reviewer runs first |
| AC-FR10.2 | FR10 | negative | user corrects a row in the summary | agent continues | correction recorded as a new Q before any SPEC write |
| AC-FR11.1 | FR11 | positive | repo with code | discover starts | Known from context has ≥ 1 fact with `path:line` before the first question |
| AC-FR11.2 | FR11 | negative | a fact is already in Known from context | agent asks about it | only as a confirmation that quotes the fact |
| AC-FR12.1 | FR12 | positive | standard live run | (A2) all 10 areas covered (`coverage 10/10 — còn: premortem`) | pre-mortem asked open; each cause answered appears as a drilled Q tagged `premortem` |
| AC-FR12.2 | FR12 | negative | standard live run, user answers the pre-mortem with "không biết" | agent continues | one option question offers causes built from the user's earlier answers (e.g. a limit from `rules`, a failure from `edge`); the interview does not close with an empty pre-mortem |
| AC-FR12.3 | FR12 | edge | lite live run | coverage complete | pre-mortem not required; lint clean without it |
| AC-FR13.1 | FR13 | positive | seeded research where Q5 tagged `roles` asks about expiry days | reviewer runs | gap "area tag does not match question" citing Q5 |
| AC-FR13.2 | FR13 | negative | seeded research where the `nfr` entry says `**A:** n.a.` but `**User:** screens` | reviewer runs | gap "n.a. not chosen by the user" citing the Q |
| AC-FR13.4 | FR13 | negative | seeded research: `**A:** admins approve requests` (no number, no failure), no follow-up, no "đủ" | reviewer runs | gap "not drilled" naming the missing criteria |
| AC-FR13.5 | FR13 | negative | seeded standard research: pre-mortem answer names 2 causes, only 1 has a drilled Q | reviewer runs | gap "pre-mortem cause not drilled" for the other cause |
| AC-FR13.6 | FR13 | edge | seeded research: `rules` covered only by `**A:** the usual rules` | reviewer runs | gap "thin area: rules" |
| AC-FR13.3 | FR13 | edge | seeded research asking what Known from context already states, without quoting it | reviewer runs | gap "answerable from context" |
| AC-FR13.7 | FR13 | positive | seeded research: a Q quotes a Known-from-context fact and asks the user to confirm it | reviewer runs | no gap for that Q |
| AC-FR14.1 | FR14 | negative | standard v2 research, interview review missing | lint runs / edit attempted | finding "interview review missing"; edit denied |
| AC-FR14.2 | FR14 | negative | interview review with I2 `open` | edit attempted | denied, naming I2 and `accept finding: I2 <reason>` |
| AC-FR14.3 | FR14 | positive | user typed `accept finding: I2 out of scope this sprint`; I2 set `accepted` | edit attempted (other checks pass) | allowed |
| AC-FR14.4 | FR14 | negative | I2 set `accepted` by the agent, no logged user text | edit attempted | denied as open |
| AC-FR14.5 | FR14 | edge | user types `accept finding: I9 …`, I9 not in the file | prompt submitted | hook says I9 was not found; nothing logged as accepted |
| AC-FR14.6 | FR14 | negative | review ran when the last Q was Q12; I3 set `closed` by Q7 | lint runs | finding "I3 closed by Q7, which is not after Q12" |
| AC-FR14.7 | FR14 | negative | I3 set `closed` by Q40, which does not exist | lint runs | finding "I3 closed by a missing Q40" |
| AC-FR14.9 | FR14 | negative | `## Reviewer output` lists I1–I4; gaps table has I1–I3 | lint runs | finding "I4 from the reviewer has no row" |
| AC-FR14.8 | FR14 | edge | I2 accepted by the user, then the agent rewrites I2's Gap text | edit attempted | denied as open (binding broken) |
| AC-FR15.1 | FR15 | positive | `skills/grill-me/SKILL.md` after the change | it is read | it loads grilling with drill-down, open-question, Recommended and context-scan rules, and states no coverage gate |
| AC-FR15.2 | FR15 | negative | research from the new template with `**Mode:** grill-me`, only 2 areas tagged, no profile, no interview review | lint and edit gate run | no coverage, profile, review or FR18 finding; a Q without `**Area:**` still gets a finding |
| AC-FR16.1 | FR16 | positive | `templates/examples/research/team-invites.md` and `templates/examples/reviews/team-invites-interview-review.md` | check-kit runs | v2 form with a premortem Q, lint-clean |
| AC-FR20.1 | FR20 | negative | SPEC with `- **Interview:** v2`, research without the line | `spec_lint.py <slug> --only spec` | finding `interview-version`; exit 1 |
| AC-FR20.2 | FR20 | positive | SPEC with the line, v2 research | spec lint runs | no `interview-version` finding |
| AC-FR20.3 | FR20 | positive | SPEC without the line (2.0.x), old research | spec lint runs | no `interview-version` finding (BR6) |
| AC-FR20.4 | FR20 | edge | research written under 2.0.x, SPEC written after the upgrade from the new template | spec lint runs | finding `interview-version` until the research is converted to v2 and the missing areas asked (Q33) |
| AC-FR20.5 | FR20 | positive | `templates/SPEC.md` and the worked example SPEC after the change | they are read / check-kit runs | both carry `- **Interview:** v2`; example passes |
| AC-FR21.1 | FR21 | negative | SPEC without `- **Interview:** v2` | requirements reviewer runs | minor finding naming the missing line |
| AC-FR21.2 | FR21 | positive | live run, SPEC ready | agent asks for approval | the request and the summary say `Interview: v2` (or `Interview: old — old gate`) |
| AC-FR18.1 | FR18 | negative | standard v2 discover research, SPEC written, no interview review file | `spec_lint.py <slug> --only spec` | finding "interview review missing"; exit 1 |
| AC-FR18.2 | FR18 | negative | interview review with I1 `open` | `spec_lint.py <slug> --only spec` | finding naming I1; exit 1 |
| AC-FR18.3 | FR18 | positive | interview review with every gap closed or user-accepted | `spec_lint.py <slug> --only spec` | no interview-review finding |
| AC-FR19.1 | FR19 | negative | Q9 `**Area:** edge`, `**A:** defer`; SPEC Open questions has no row naming `edge` | spec lint runs | finding "deferred area edge has no blocking open question" |
| AC-FR19.2 | FR19 | positive | same, SPEC has `| Which edge cases … (area: edge) | yes | tuanhm |` | spec lint runs | no FR19 finding (the existing open-question rule still blocks approval) |
| AC-FR19.3 | FR19 | edge | Q9 `**A:** n.a.` for `edge` | spec lint runs | no open question needed |

## Business rules [S F]

| ID | Rule | Applies to | Source |
|----|------|------------|--------|
| BR1 | Required areas: lite = problem, flows, rules, edge, scope, constraints; standard and full = all 10 (problem, roles, flows, rules, data, screens, edge, nfr, scope, constraints). standard/full also need one answered `premortem` Q. | FR3, FR12 | Q9, Q11 |
| BR2 | An area is covered when at least one Q tagged with it has a non-placeholder `**A:**`. An n.a. or defer answer (BR13) chosen by the user counts, and such an answer carries exactly one area. n.a. = the area does not apply; defer = it applies but is undecided (BR9). | FR3, FR8 | Q5, Q7, Q26 |
| BR3 | An answer is concrete when it names the actor, gives a number or threshold where one applies, and says what happens on failure. | FR5 | Q8 |
| BR4 | A branch gets at most 3 follow-up levels; "đủ" from the user ends it at once. | FR5 | Q8, Q19 |
| BR5 | At most 2 open free-text questions per task: problem and pre-mortem. | FR6 | Q19 |
| BR6 | The new rules apply only to research files with `**Interview:** v2`; others keep the old rule. | FR3, FR4, FR14, FR18 | Q18 |
| BR7 | A gap counts as accepted only when the user typed `accept finding: I<n> …` for that slug while the gap's Area + Gap text was what it is now; otherwise `accepted` is treated as open. | FR14 | Q23 |
| BR8 | The agent proposes the profile and writes the reason under `## Profile`; the research and SPEC profiles must be equal. | FR3, FR10 | Q28 |
| BR9 | A deferred area must appear in the SPEC as an Open questions row with Blocks = yes naming the area, so the SPEC cannot be approved until it is answered. | FR19 | Q26 |
| BR10 | A gap is closed only by a Q-id that exists in the log and is numbered after the last Q present when the review ran (recorded in the review file). The reviewer is not run again. | FR14 | Q27 |
| BR11 | Coverage, profile, pre-mortem, interview review, FR18 and FR19 apply only to v2 research with `**Mode:** discover`; `grill-me` writes `**Mode:** grill-me`, where only header, Known from context, Area and User checks run. | FR3, FR15 | Q4 |
| BR12 | A v2 research whose `## Waiver` User text matches a `skip grill:` the user typed (existing hook check) skips coverage, pre-mortem, interview review, FR18 and FR19. | FR3, FR4, FR14, FR18 | Q25, existing waiver rule (router iron law 1) |
| BR14 | When `artifacts/specs/<slug>.md` exists, a v2 research for that slug must have `**Mode:** discover`. | FR3 | Q30 |
| BR15 | The interview-review file keeps the reviewer's reply verbatim under `## Reviewer output`; every `I<n>` in it must have a row in the gaps table. | FR14 | Q31 |
| BR13 | An n.a. or defer answer is recognized only when its `**A:**` value starts with the token `n.a.` or `defer` (case-insensitive), whatever the chat language; the explanation follows the token. Any other answer is a normal answer. | FR3, FR8, FR19 | Q7, Q26; SPEC template rule "ids stay in English" |

## Roles & permissions [S F]

| Action / resource | User | Main agent | Interview reviewer | Hook / lint |
|-------------------|------|------------|--------------------|-------------|
| Answer a question, incl. n.a. / defer | ✅ | ❌ (AC-FR13.2) | ❌ | ❌ |
| Write Q&A log and area tags | ❌ | ✅ (`**User:**` copies the user's reply) | ❌ | ❌ |
| Propose the profile | ❌ (sees it in the summary) | ✅ with a reason (BR8) | ❌ | checks it equals the SPEC (AC-FR3.6) |
| Say "đủ" to end a branch | ✅ | ❌ | ❌ | ❌ |
| Write interview-review file | ❌ | ✅ (from reviewer output) | ❌ read-only | ❌ |
| Accept a gap | ✅ typed `accept finding: I<n>` | ❌ (AC-FR14.4) | ❌ | logs it |
| Allow or deny a code edit | ❌ | ❌ | ❌ | ✅ (AC-FR4.1) |

## Data requirements [S F]

| Entity | Field | Type | Required | Constraints / validation | Notes |
|--------|-------|------|----------|--------------------------|-------|
| Research (v2) | Interview | header line | yes | value `v2` | switch for BR6 |
| SPEC | Interview | header line `- **Interview:** v2` | yes in the new template (A1) | value `v2` | FR20; absent in 2.0.x SPECs |
| Research (v2) | Mode | header line | yes | discover / grill-me / cited / evidence | BR11 |
| Research (v2) | Profile | header line | yes for discover | lite / standard / full; equals SPEC (BR8) | missing or unknown → lint finding |
| Research (v2) | Known from context | section | yes | non-empty; facts with `path:line` or `greenfield: no code yet` | |
| Q&A entry | Area | line `**Area:** k1, k2` | yes | keys from FR1 | many per Q allowed |
| Q&A entry | User | line `**User:**` | yes | the user's reply verbatim: chosen option labels or typed text | evidence for FR13 |
| Q&A entry | A | line `**A:**` | yes | non-placeholder; `n.a.` / `defer` carry one area | existing |
| Interview review | ID | `I<n>` | yes | unique, stable across rounds | |
| Interview review | Area, Gap, Evidence, Suggested question | text | yes | Evidence = Q-id or missing area | |
| Interview review | Reviewer output | section `## Reviewer output` | yes | the reviewer's reply verbatim | BR15 |
| Interview review | Last Q at review | header line `**Last Q at review:** Q<n>` | yes | existing Q-id | BR10 |
| Interview review | Closed by | Q-id | when closed | exists, > Last Q at review (BR10) | |
| Interview review | Status | enum(open, closed, accepted) | yes | closed needs Closed by; accepted needs a logged user accept bound to Area + Gap (BR7) | |
| Waiver log row | kind `accept` | JSON line | — | existing format, R or I id | `artifacts/.wf/waivers.log` |

```mermaid
erDiagram
  RESEARCH ||--o{ QA_ENTRY : has
  QA_ENTRY }o--o{ AREA : tagged
  RESEARCH ||--o| INTERVIEW_REVIEW : reviewed_by
  INTERVIEW_REVIEW ||--o{ GAP : lists
  GAP }o--o| QA_ENTRY : closed_by
  GAP }o--o| WAIVER_ROW : accepted_by
```

- **Retention / deletion:** artifacts are committed with the task; waivers.log stays local (existing).
- **Migration of existing data:** none; old research keeps the old rule (BR6).

## Interfaces [S F]

| Kind | Name | Direction | Consumer / provider | FRs |
|------|------|-----------|---------------------|-----|
| File | `templates/RESEARCH.md` (v2) | outbound | agent | FR1, FR2 |
| CLI | `spec_lint.py <slug> --only research` | inbound | agent, hook | FR3, FR14 |
| CLI | `spec_lint.py <slug> --only spec` (interview review, deferred areas) | inbound | agent, hook | FR18, FR19 |
| Hook | PreToolUse edit gate | internal | Claude Code | FR4, FR14 |
| Hook | UserPromptSubmit `accept finding: I<n>` | inbound | user | FR14 |
| Agent | `interview-reviewer` | internal | main agent | FR13 |
| Skill | `grilling`, `discover`, `grill-me` | internal | main agent | FR5–FR12, FR15 |

## UI & screens [S F]

| ID | Screen | Roles | States | FRs |
|----|--------|-------|--------|-----|
| SCR1 | Question dialog (AskUserQuestion) or open question in chat | User | option question, open question with example, n.a. multiSelect, follow-up naming the missing criterion | FR5, FR6, FR7, FR8 |
| SCR2 | Progress line at the end of an interview turn | User | in progress (`coverage x/y — còn: <areas>, premortem, I<n>`), complete (`coverage y/y`, nothing left) | FR9 |
| SCR3 | Closing summary table in chat | User | shown and waiting, corrected (new Q recorded), confirmed | FR10 |

- **Copy that must not change:** the existing waiver phrases `skip grill:`, `skip gate:`, `accept finding:`.
- **Accessibility:** n/a — text in the Claude Code terminal and dialog only.

## Non-functional requirements [S F]

n/a — the user answered n.a. for NFRs (Q21); existing fail-open on hook errors and the 10 s hook timeout stay unchanged.

## Edge cases & failure modes [L S F]

| ID | Case | Expected behavior | Covers |
|----|------|-------------------|--------|
| EC1 | Agent tags a question with an area it does not ask about, to pass coverage | lint passes; interview reviewer reports a tag-mismatch gap (standard/full); lite accepts the risk | AC-FR13.1 |
| EC2 | Agent writes an n.a. the user never chose | reviewer reports "n.a. not chosen by the user" | AC-FR13.2 |
| EC3 | Research created before this change (no Interview line) | old one-answer rule | AC-FR4.2 |
| EC4 | One Q covers several areas | `**Area:** rules, edge` counts for both | AC-FR3.1 |
| EC5 | User says "đủ" before the criteria are met | branch closes; reviewer may raise a gap; user may accept it | AC-FR14.3 |
| EC6 | Agent sets a gap `accepted` itself | treated as open | AC-FR14.4 |
| EC7 | Accept typed for an unknown gap id | hook reports not found | AC-FR14.5 |
| EC8 | Lint crash during the gate | fail open with a warning | AC-FR4.3 |
| EC9 | Profile line missing or unknown | lint finding | AC-FR3.7 |
| EC10 | Agent proposes lite for a change that needs standard, to skip areas and the reviewer | research and SPEC must match (lint); the profile and reason are in the closing summary the user confirms; residual risk accepted (Q28) | AC-FR3.6, AC-FR10.1 |
| EC11 | One n.a. question lists several areas, user picks some | one Q entry per picked area; unpicked areas stay uncovered | AC-FR8.1, AC-FR3.5 |
| EC12 | Agent closes a gap with an old Q | lint finding | AC-FR14.6 |
| EC13 | Agent writes `**Mode:** grill-me` on a feature task to dodge coverage | lint finding once a SPEC exists | AC-FR3.12 |
| EC15 | Research from before the upgrade, SPEC written after it | locked until the research is converted to v2 (Q33 overrides Q18 for this case) | AC-FR20.4 |
| EC16 | Agent leaves `**Interview:** v2` out of both research and SPEC | old gate applies; the approval request and summary say `Interview: old — old gate`, and the reviewer reports the missing line (residual risk, Q34) | AC-FR21.1, AC-FR21.2 |
| EC14 | Agent drops a reviewer gap when copying it | lint finding (deliberate edits of both sections remain possible) | AC-FR14.9 |

## Constraints & assumptions [S F]

- **Constraints:** Python standard library only in hook and lint; router `hooks/router.md` ≤ 6000 chars; `bash scripts/check-kit.sh` passes; skill classes unchanged (grilling stays a primitive, new agent read-only); templates referenced via `${CLAUDE_PLUGIN_ROOT}`.
- **Assumptions:** none beyond the research; this task itself uses the old gate and no interview review (Q25).

## Sensitive surface [L S F]

none

The edit gate is an integrity control of the kit, not a new trust boundary; the accept mechanism reuses the existing user-typed log.

## Open questions [L S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## Verification approach [L S F]

- **Automated seam:** `tests/lint/` for the research lint (AC-FR1–FR3, FR14 lint side, FR16); `tests/hooks/` for the gate and accept (AC-FR4, AC-FR14); `bash scripts/check-kit.sh` (structure, references, router size).
- **Manual:** one live `/wf:feature` run with `claude --plugin-dir .` on a scratch repo covering AC-FR5.2, FR6–FR12; one `interview-reviewer` run on seeded research (AC-FR13.x). Results go to `artifacts/reviews/deep-grill-verify.md`.
- **Unacceptable waiver:** AC-FR14.4 (agent-set accept stays open) and AC-FR4.2 (old research keeps working).

## Amendments [opt]

| Date | Change | Approved by |
|------|--------|-------------|
| 2026-12-22 | A1 (Q32–Q34; reviews R26, R36–R40): add FR20 (spec lint `interview-version`, SPEC template header `- **Interview:** v2`) and FR21 (interview version shown at approval; reviewer minor finding) with AC-FR20.1–20.5, AC-FR21.1–21.2, EC15, EC16 and a SPEC data row. BR6 now reads with this exception: a SPEC carrying `- **Interview:** v2` requires v2 research even when the research predates the upgrade (Q33). FR16's example also carries the SPEC line (AC-FR20.5). | tuanhm, 2026-12-22 |
| 2026-12-22 | A2 (Q35; plan review R54, R56; spec review R61–R63): the progress count is areas only, as in the user's own example in Q19 (`6/10`); the pre-mortem (standard/full) and open gaps are listed after `còn:`, not counted. This reverses the R22 fix's "counts as one more required item". Rows rewritten and marked (A2): FR9, AC-FR9.1, AC-FR9.4, AC-FR12.1. "Coverage" keeps its GLOSSARY meaning (areas only). | tuanhm, 2026-12-22 |

## Approval [opt]

- **Approved by:** tuanhm
- **Date:** 2026-12-22
- **Notes:** approved in chat ("duyệt") after the interview summary; the three success-metric proposals (window of 3 tasks, 0 rewrites, ≤ 3 skips/"đủ") are accepted with this approval.
