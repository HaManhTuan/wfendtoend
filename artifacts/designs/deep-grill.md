# DESIGN: Deeper interview in discover

- **Slug:** `deep-grill`
- **Template:** v2
- **Status:** approved
- **Date:** `2026-12-22`
- **Owner:** tuanhm
- **SPEC:** `artifacts/specs/deep-grill.md`
- **ADRs:** none

## Summary [S F]

The research file becomes machine-readable: `**Interview:** v2`, `**Mode:**`, `**Profile:**`, `## Known from context`, and Q&A entries with `**Area:**` / `**User:**` / `**A:**`. `scripts/spec_lint.py` gains a fifth kind, `research`, that computes coverage, checks waivers and the interview-review file; the hook stops counting answers and asks lint instead, so there is one parser for both. A new read-only agent `interview-reviewer` with its own rubric (`IV-*`) reviews the Q&A before the summary. The interview rules themselves (drill-down, open questions, Recommended, n.a. batch, progress line) live in `skills/grilling`, with the ordering in `skills/discover`.
Riskiest part: the gate change — a bug either locks every v2 task or opens it silently; both are covered by hook tests on the deny message and by fail-open on crash (existing).
Left out: `/wf:bug` (FR17), coverage in `/wf:status` / SessionStart, hook-level proof of who chose n.a.

## Design drivers [S F]

| Driver | SPEC id | Design response |
|--------|---------|-----------------|
| Gate on coverage, not on one answer | FR3, FR4, BR1, BR2 | `research` lint kind computes covered areas from `**Area:**` tags; hook denies with its findings |
| Old tasks keep working | BR6, AC-FR4.2 | research without `**Interview:** v2` is not parsed by the new kind; hook keeps `qa_answered` for it |
| Interview review blocks the SPEC | FR14, FR18, BR10, BR15 | (A3) lint reads `artifacts/reviews/<slug>-interview-review.md`; the `interview-review` findings are emitted when the research kind or the spec kind is linted, **once per lint call**, so `--only research` and `--only spec` both fail and nothing is listed twice; the hook makes one `lint` call with all kinds it needs |
| Only the user accepts a gap | FR14, BR7 | `ACCEPT_RE` takes `R\d+|I\d+`; an `I` id is fingerprinted on Area + Gap and checked against `waivers.log` (same mechanism as R) |
| Waiver still works | BR12, AC-FR3.10 | waiver check moves into lint (`waiver_typed(art, slug)`), the hook calls it; a typed waiver short-circuits coverage, pre-mortem, review, FR19 |
| Agent cannot dodge by Mode / profile | BR8, BR14, EC10, EC13 | lint: SPEC exists ⇒ Mode discover; research profile = SPEC profile |
| n.a. / defer are unambiguous | BR13, FR19, BR9 | token at the start of `**A:**`; an area is deferred when its **latest** answered Q starts with `defer` ⇒ SPEC Open questions row with `area: <key>` and Blocks yes. Resolving it = a new Q tagged with that area and a real answer; the area is no longer deferred and the row can be removed (Q26: the SPEC waits until it is answered) |
| Interview behavior (no code can enforce it) | FR5–FR12, FR15 | written as numbered rules in `skills/grilling/SKILL.md` and ordered steps in `skills/discover/SKILL.md`; checked after the fact by `interview-reviewer` (IV-*) |
| Loading research | BR6 | `load_research` reads `artifacts/research/<slug>.md` when it has `- **Interview:** v2` (not `Template: v2`); research stays out of `TEMPLATE_FILES`, `SECTIONS`, `--check-templates` and `--hash`; `## Q&A log` stays the heading for Q entries so the 2.0.1 hook still reads `**A:**` (rollback) |
| Existing accepts keep matching | BR7 | `fingerprint(a, b)` keeps the current formula byte for byte: `re.sub(r"\s+"," ", f"{a}|{b}").strip().casefold()` → sha256 hex [:16]; regression test against a recorded hash |
| Deny names every missing area | FR4, AC-FR4.1, AC-FR14.2 | one `coverage` finding lists all missing areas; each open-gap finding ends with `` `accept finding: I<n> <reason>` `` in backticks (ignored by `ACCEPT_RE` when pasted back) |
| Constraints: stdlib only, router ≤ 6000 chars, check-kit green | Constraints | no new dependency; router gains ≤ 400 chars (now 5008); new agent + rubric registered in `check_structure.py` |

## Current state [S F]

- `hooks/wf_hook.py:113-122` `qa_answered` — gate passes on one non-placeholder `**A:**`; `:124-130` `waiver_typed`; `:33` `ACCEPT_RE` matches `R\d+` only; `:170-176` `finding_fingerprint` (rule|finding); `:183-230` `v2_problems` imports lint in-process and runs it for `spec`/`design`; `:240-295` `pre_tool`.
- `scripts/spec_lint.py:21-24` `KINDS`/`DIRS`/`TEMPLATE_FILES` (no research); `:425-438` `check_open_questions`; `:713-745` `load` / `lint`; `:747-753` `content_hash`.
- `skills/grilling/SKILL.md` (35 lines), `skills/discover/SKILL.md` § Interview coverage, `skills/grill-me/SKILL.md`, `templates/RESEARCH.md`.
- `scripts/check_structure.py:131-147` rubric ids limited to RQ/DS/PL; agents list fixed to three reviewers.
- Unchanged: SPEC / DESIGN / PLAN / TICKETS lint, spec-review gate, done gate, bug path (`root_cause`), `skip gate:`.

## System context [S F]

```mermaid
flowchart LR
  user([User]) -->|answers, đủ, accept finding: I n, skip grill| cc[Claude Code session]
  cc -->|loads| skills[grilling / discover / grill-me skills]
  cc -->|Agent call| ivr[interview-reviewer agent]
  cc -->|writes| art[(artifacts/research, reviews, specs)]
  hook[wf_hook.py] -->|imports| lint[spec_lint.py]
  lint -->|reads| art
  lint -->|reads| log[(artifacts/.wf/waivers.log)]
  hook -->|appends user-typed rows| log
  cc -->|Edit / Write| hook
```

Trust boundary: only `UserPromptSubmit` text reaches `waivers.log`; everything under `artifacts/` except `.wf/` is agent-writable, so every check that matters for honesty either reads the log (waiver, accept) or is the reviewer's job (tags, n.a.).

## Components [S F]

| Component | Responsibility | New / changed | Path | Interface |
|-----------|----------------|---------------|------|-----------|
| Research parser | parse header, Known from context, Q entries (id, areas, user, answer, line) | new (in lint) | `scripts/spec_lint.py` | `parse_research(doc) -> Research` |
| Research checks | FR3, BR1, BR2, BR8, BR11–BR14 | new | `scripts/spec_lint.py` | `check_research(doc, slug, art, spec)` → findings, rules `research-header`, `research-context`, `qa-area`, `qa-user`, `coverage`, `premortem`, `na-area`, `profile-match`, `mode` |
| Interview-review checks | FR14, FR18, BR7, BR10, BR15 | new | `scripts/spec_lint.py` | `check_interview_review(art, slug, research)` → rule `interview-review` |
| Deferred-area check | FR19, BR9 | new (in spec kind) | `scripts/spec_lint.py` | rule `defer-open` |
| Shared gate facts | waiver match, accept fingerprint | moved from hook | `scripts/spec_lint.py` | `waiver_typed(art, slug)`, `fingerprint(a, b)`, `accepted(art, slug, id, fp)` |
| Edit gate | v2 research ⇒ lint `research`; else old rule | changed | `hooks/wf_hook.py` `pre_tool`, `v2_problems` | deny message lists findings |
| Accept capture | `accept finding: R<n>|I<n>` | changed | `hooks/wf_hook.py` `prompt`, `ACCEPT_RE` | I ids looked up in `<slug>-interview-review.md` |
| interview-reviewer | IV-* rubric over research | new | `agents/interview-reviewer.md` | input: slug, repo root, rubric path; output: gaps table + verbatim reply |
| Requirements rubric | add `RQ-HEADER` (minor): SPEC lacks `- **Interview:** v2` (FR21) | changed | `skills/review-spec/rubrics/requirements.md` | rubric row |
| Interview rubric | IV-TAG, IV-NA, IV-DRILL, IV-PREMORTEM, IV-CONTEXT, IV-THIN | new | `skills/review-spec/rubrics/interview.md` | table `| Rule | Checks | … |` |
| grilling rules | for every caller: context scan, open questions ≤ 2 with example, Recommended rule, drill-down (BR3, BR4), record format (Area, User, A) | changed | `skills/grilling/SKILL.md` | prose rules |
| discover order | states `Interview: v2` / `Interview: old — old gate` in the summary and approval request (FR21); coverage-only rules live here: profile → areas with n.a. batch (FR8) and progress line (FR9) → pre-mortem (FR12) → interview review → summary → SPEC; a run-log entry counts Qs and "đủ" stops (metric 3) | changed | `skills/discover/SKILL.md` | prose steps |
| grill-me | Mode grill-me; After → offer `discover` (not `to-spec`) when software follows | changed | `skills/grill-me/SKILL.md` | prose |
| to-spec | requires v2 discover research that passes `--only research`, or a `skip grill:` waiver; otherwise routes to `discover` | changed | `skills/to-spec/SKILL.md` | prose |
| Templates | research v2; interview review; SPEC header `- **Interview:** v2` (FR20) | changed / new | `templates/RESEARCH.md`, `templates/INTERVIEW-REVIEW.md`, `templates/SPEC.md` | files |
| Worked example | v2 research + interview review | changed / new | `templates/examples/research/team-invites.md`, `templates/examples/reviews/team-invites-interview-review.md` | files |
| Kit checks | IV prefix, interview-reviewer agent, phrases (grilling: "đủ", "3 levels"; grill-me: "Mode:** grill-me"; to-spec: "--only research") | changed | `scripts/check_structure.py`, `tests/kit/` | |
| Router, README, GLOSSARY | coverage gate line, docs | changed | `hooks/router.md`, `README.md` | |

## Key flows [S F]

### UC1 — Interview a feature to full coverage (FR1–FR12)

```mermaid
sequenceDiagram
  actor U as User
  participant A as Main agent (discover + grilling)
  participant R as research file
  participant L as spec_lint --only research
  A->>A: scan code, artifacts, GLOSSARY
  A->>R: header (Interview v2, Mode discover, Profile + reason), Known from context
  A->>U: open problem question with example (open 1 of 2)
  U-->>A: short answer
  loop until coverage complete
    A->>U: ≤ 4 option questions (Recommended only with path:line / standard)
    U-->>A: choices or typed text
    A->>R: Q entries: Area, User (verbatim), A
    alt answer lacks actor / number / failure
      A->>U: follow-up naming the missing criterion (≤ 3 levels, stops on "đủ")
    else several areas may not apply
      A->>U: multiSelect "which areas do NOT apply?"
      A->>R: one n.a. entry per chosen area
    end
    A->>U: coverage x/y — còn: areas, premortem, gaps
  end
  A->>U: pre-mortem open question (standard/full, open 2 of 2)
  A->>L: lint research
  alt findings
    L-->>A: missing areas / tags → ask more
  else clean
    A->>A: UC2 (standard/full), then summary
    A->>U: summary: profile + reason, area → decision → Q-ids
  end
```

### UC2 — Review the interview (FR13, FR14, FR18)

```mermaid
sequenceDiagram
  actor U as User
  participant A as Main agent
  participant V as interview-reviewer
  participant F as interview-review file
  participant H as hook (prompt)
  participant L as spec_lint
  A->>V: slug, repo root, rubric path (nothing else)
  V-->>A: gaps I1..In + reply
  A->>F: Last Q at review, gaps table, Reviewer output (verbatim)
  loop each open gap
    A->>U: question from the gap
    alt user answers
      A->>F: closed by Q(n) where n > Last Q
    else user types accept finding: I2 reason
      U->>H: prompt
      H->>F: read gap I2 (Area, Gap)
      H->>H: log accept with fingerprint(Area|Gap)
      A->>F: I2 accepted + exact user text
    end
  end
  A->>L: lint research (and spec later)
  alt gap open / old Q / unlisted reviewer id / unlogged accept
    L-->>A: interview-review finding
  else clean
    L-->>A: ok → summary, then SPEC
  end
```

### UC3 — Gate a code edit on coverage (FR4, FR14, FR18)

```mermaid
sequenceDiagram
  participant C as Claude Code
  participant H as pre_tool
  participant L as spec_lint (in-process)
  C->>H: Edit src/a.py
  H->>H: free path / skip gate / root cause? (unchanged)
  H->>L: research_v2(slug)?
  alt not v2
    H->>H: qa_answered or waiver_typed (old rule)
  else v2
    H->>L: lint kinds research (+ spec, design when SPEC v2)
    alt lint raises
      H-->>C: exit 1, warning (fail open)
    else findings
      H-->>C: deny, list findings (missing areas, open gaps)
    end
  end
  H-->>C: allow when nothing is missing
```

### UC4 — Grill a non-code decision (FR15)

```mermaid
sequenceDiagram
  actor U as User
  participant A as Main agent (grill-me + grilling)
  participant L as spec_lint --only research
  A->>A: context scan → Known from context
  A->>U: questions with drill-down, ≤ 2 open, Recommended rule
  A->>A: research with Mode grill-me
  A->>L: lint research
  alt a SPEC exists for this slug
    L-->>A: mode finding (BR14) → switch to discover
  else no SPEC
    L-->>A: only header / context / Area / User checks
  end
```

## Data design [S F]

No database. File formats:

| Table | Column | Type | Null | Default | Index / constraint |
|-------|--------|------|------|---------|--------------------|
| research header | `- **Interview:** v2` | line | no | — | switch BR6 |
| research header | `- **Mode:** discover \| grill-me \| cited \| evidence` | line | no | — | BR11, BR14 |
| research header | `- **Profile:** lite \| standard \| full` | line | yes for grill-me | — | BR8; reason under `## Profile` |
| research | `## Known from context` | section | no | — | non-empty |
| Q entry | `### Q<n>. <question>` | heading | no | — | n unique, increasing |
| Q entry | `**Area:** k1, k2` | line | no | — | keys ∈ 11 area keys; n.a./defer ⇒ exactly 1 |
| Q entry | `**User:** <verbatim>` | line | no | — | non-placeholder |
| Q entry | `**A:** <answer>` | line | no | — | `n.a.` / `defer` token at start (BR13) |
| interview review header | `- **Last Q at review:** Q<n>` | line | no | — | existing Q; equals the `Last Q read: Q<n>` line the reviewer prints in `## Reviewer output` |
| interview review `## Gaps` | ID, Rule, Area, Gap, Evidence, Suggested question, Closed by, Status | table | no | — | ID `I<n>` unique; Status open/closed/accepted; Closed by `Q<m>`, m > n |
| interview review | `## Reviewer output` | section | no | — | every `I<n>` in it has a Gaps row |
| interview review | `## Accepted gaps` | table | yes | — | exact user text |
| waivers.log row | `{"kind":"accept","finding":"I2","slug":…,"fingerprint":…}` | JSON line | — | — | existing file, existing shape |

- **Migration:** none. Old research (no Interview line) stays on the old rule; the worked example is rewritten in place (FR16).

## API & event contracts [S F]

### `spec_lint.py <slug> [--only research,spec,…]`

- **Auth:** local CLI; reads `artifacts/` and `artifacts/.wf/waivers.log`.
- **Request:** slug; `--only` now accepts `research`; default kinds = research, spec, design, plan, tickets.
- **Response:** exit 0 `spec-lint: ok (…)`; exit 1 with `path:line [rule] message` lines.
- **Errors:** exit 2 usage; research findings: `research-header`, `research-context`, `qa-area` (unknown / missing area), `qa-user`, `coverage` ("area not covered: data"), `premortem`, `na-area` (n.a./defer with > 1 area), `profile-match`, `mode` ("a task with a SPEC needs Mode discover"), `interview-review` (missing file, open gap, closed by old or missing Q, unlisted reviewer id, unlogged accept), `defer-open` (spec kind).
- **Idempotency / pagination:** read-only, idempotent.
- **FRs:** FR3, FR14, FR18, FR19; AC-FR1.2, AC-FR1.3, AC-FR2.2, AC-FR3.2–3.12, AC-FR14.6–9, AC-FR18.1–3, AC-FR19.1–3.

### Hook `UserPromptSubmit` — `accept finding: <R|I><n> <reason>`

- **Auth:** only text the user typed (existing).
- **Request:** prompt text; `ACCEPT_RE = (?<!`)\baccept finding:[ \t]*([RI]\d+)\b…`.
- **Response:** additionalContext telling the agent to set the item `accepted` and copy the exact text; for `I` into `<slug>-interview-review.md` `## Accepted gaps`.
- **Errors:** id not in the file → "was not found … does not count" (AC-FR14.5); placeholder reason ignored.
- **Idempotency / pagination:** each prompt appends one row; duplicates are harmless.
- **FRs:** FR14, BR7.

### Hook `PreToolUse` edit gate

- **Auth:** n/a (local).
- **Request:** Edit/Write payload.
- **Response:** deny JSON with `Missing:` lines; allow = no output.
- **Errors:** lint exception → stderr warning, exit 1 (fail open, existing).
- **Idempotency / pagination:** stateless.
- **FRs:** FR4, FR14, FR18; AC-FR4.1–4.3, AC-FR14.1–4, AC-FR14.8.

### Agent `interview-reviewer`

- **Auth:** tools Read, Grep, Glob, Bash; never edits.
- **Request:** slug, repo root, rubric path; optionally the previous review (stable ids).
- **Response:** first line `Last Q read: Q<n>`, then a `### Gaps` table (`| ID | Rule | Area | Gap | Evidence | Suggested question |`) or `No interview gaps.`
- **Errors:** unparseable reply → main agent writes no review; lint stays failed (UC2-2a).
- **Idempotency / pagination:** run once per task (Q27).
- **FRs:** FR13; AC-FR13.1–13.7.

## Concurrency & consistency [S F]

Single-user, single-session files; no locks. `waivers.log` is append-only and read whole (existing). The one ordering rule: an accept fingerprint is computed from the gap row at prompt time, so the gap must be written before the user types the accept (same as R findings today); rewording Area or Gap afterwards breaks the binding on purpose (AC-FR14.8). Gap closure uses Q numbers, not timestamps, so editing order inside the file cannot fake it (BR10).

## Error handling [S F]

| Failure | Detected by | Response to user | System action |
|---------|-------------|------------------|---------------|
| Research malformed (no Q heading shape) | `parse_research` | lint finding with line | gate denies with that finding |
| Lint crash inside the hook | `main` except | stderr "internal error, gate skipped" | allow (fail open, NFR unchanged) |
| Reviewer agent fails / no table | main agent | told the review did not run | no review file ⇒ `interview-review` finding (UC2-2a) |
| Accept for unknown I id | `prompt` | "not found … does not count" | row logged with fingerprint null ⇒ never matches |
| Non-UTF-8 bytes | `read` (replace) | none | parse continues (existing) |

## Security design [S F]

- **Authentication:** none new; the user is whoever types into the session.
- **Authorization points:** answer / "đủ" / n.a. — user only; enforced after the fact by `IV-NA` (reviewer compares `**User:**` with `**A:**`), not by code (Q22, accepted for lite). Accept a gap — `prompt` writes the log (`hooks/wf_hook.py` `prompt`); `check_interview_review` requires the log row (`accepted(art, slug, id, fp)`). Allow/deny edits — `pre_tool` only. Profile — agent proposes; `profile-match` binds it to the SPEC; user sees it in the summary.
- **Input validation / output encoding:** area keys from a fixed set; Q ids `Q\d+`; gap ids `I\d+`; deny text truncated to `LINT_SHOWN` findings (existing).
- **Secrets / tokens:** none.

| Threat (STRIDE) | Where | Mitigation |
|-----------------|-------|------------|
| Spoofing | agent writes `**User:**` / n.a. as if from the user | reviewer IV-NA (standard/full); lite accepted (Q22) |
| Tampering | agent edits waivers.log | existing: `.wf/` not writable by edit tools |
| Repudiation | who accepted a gap | log row with session id, time, exact text |
| Information disclosure | none new | — |
| Denial of service | gate always denying after a lint bug | hook tests on clean v2 research; fail open on crash |
| Elevation of privilege | `**Mode:** grill-me` / lite to dodge coverage | `mode` and `profile-match` rules (BR14, BR8) |
| Elevation of privilege | research without `**Interview:** v2` to fall back to the one-answer gate | FR20: SPEC template carries `- **Interview:** v2`; spec lint `interview-version` requires v2 research then. Residual (EC16): dropping the line from both files — FR21 shows `Interview: old — old gate` in the approval request and summary, and the requirements reviewer reports it (new rubric row `RQ-HEADER`, minor) |

## Observability [S F]

| Signal | Kind | Where | Alert / used for |
|--------|------|-------|------------------|
| deny message listing missing areas / gaps | hook output | session | user sees why the gate is closed |
| `waivers.log` accept rows for `I` ids | file | `artifacts/.wf/` | audit of accepted gaps |
| interview review + spec review findings per task | files | `artifacts/reviews/` | success metrics 1 and 3 at retro |
| run-log discover entry (Q count, "đủ" stops) written by `discover` at the summary step; cross-checked by counting `**User:** đủ` lines | file | `artifacts/reviews/<slug>-run-log.md`, research | success metric 3 |

## Alternatives considered [S F]

| Option | Pros | Cons | Why not chosen |
|--------|------|------|----------------|
| Separate coverage table the agent ticks | easy to read | agent can tick without a question | rejected by the user (Q5) |
| Separate `research_lint.py` | small file | second parser; hook would import two modules | one lint module already shared by hook and CLI (`v2_problems`) |
| PostToolUse hook recording AskUserQuestion answers | proves who chose n.a. | new hook event, payload shape not under our control, larger change | out of scope (Q22: reviewer instead) |
| Re-run the reviewer to confirm closed gaps | stronger | one more agent run per task | user chose lint-checked Q ids (Q27) |
| Interview rules as a new skill | separate file | grilling is already the primitive every interviewer loads | keep one primitive (skill-chain rule) |

## Test strategy [S F]

| Level | Scope | Tool / command |
|-------|-------|----------------|
| unit (lint) | research parser and every research / interview-review / defer rule, by mutation of a clean fixture | `python3 -m unittest discover -s tests/lint` |
| unit (hook) | gate on v2 research, old research, waiver, accept I ids, fail open | `python3 -m unittest discover -s tests/hooks` |
| kit | rubric IV ids, agent registered, phrases, example lint-clean | `bash scripts/check-kit.sh` |
| manual (live) | interview behavior in a scratch repo with `claude --plugin-dir .` | recorded in `artifacts/reviews/deep-grill-verify.md` |
| manual (agent) | interview-reviewer on seeded research fixtures | same file |

| FR / AC | Test level | Test |
|---------|------------|------|
| FR1 (AC-FR1.1–1.3) | unit | `tests/lint` `test_research_template_shape`, mutations `qa-area` unknown / missing |
| FR2 (AC-FR2.1–2.2) | unit | mutation `research-context` empty; greenfield line passes |
| FR3 (AC-FR3.1–3.12) | unit | `test_lite_coverage_ok`, mutations `coverage`, `premortem`, `na-area`, `profile-match`, `qa-user`, `mode`; `test_defer_token_only`, `test_waiver_skips_coverage` |
| FR20 (AC-FR20.1–20.5) | unit + kit | mutation `interview-version`; v2 pair passes; old SPEC + old research passes; pre-upgrade research + new SPEC fails; template + example carry the line (check-kit) |
| FR21 (AC-FR21.1–21.2) | manual + kit | reviewer run on a SPEC without the line; live approval request; `check_structure` phrase check in `skills/discover` ("Interview: v2") and RQ rubric row |
| FR4 (AC-FR4.1–4.3) | unit | `tests/hooks` `test_v2_research_missing_area_denied`, `test_v1_research_old_rule`, `test_research_lint_crash_fails_open` |
| FR5 (AC-FR5.1–5.2) | manual + kit | phrase check in `check_structure.py` (criteria, "đủ", 3 levels); live run |
| FR6 (AC-FR6.1–6.2) | manual | live run: first question open; no third open question |
| FR7 (AC-FR7.1–7.2) | manual | live run |
| FR8 (AC-FR8.1–8.2) | manual + unit | live run; lint `na-area` mutation |
| FR9 (AC-FR9.1–9.4) | manual | live run |
| FR10 (AC-FR10.1–10.3) | manual | live run |
| FR11 (AC-FR11.1–11.2) | manual + unit | live run; `research-context` mutation |
| FR12 (AC-FR12.1–12.3) | manual + unit | live run; `premortem` mutation; lite passes without it |
| FR13 (AC-FR13.1–13.7) | manual (agent) | seeded fixtures under `tests/fixtures/interview/` run through `interview-reviewer` |
| FR14 (AC-FR14.1–14.9) | unit | lint `interview-review` mutations (missing, open, old Q, missing Q, unlisted id, unlogged accept, Last Q header ≠ reviewer's Last Q read); `test_fingerprint_unchanged_for_r_ids` (recorded hash); hook `test_accept_interview_gap`, `test_accept_unknown_gap`, `test_reworded_gap_voids_accept` |
| FR15 (AC-FR15.1–15.2) | unit + kit | `test_grill_me_mode_checks_subset`; phrase check in `skills/grill-me/SKILL.md` |
| FR16 (AC-FR16.1) | kit | check-kit "worked example lint-clean" now includes research + interview review |
| FR18 (AC-FR18.1–18.3) | unit | `test_spec_kind_fails_without_interview_review`, `test_spec_kind_ok_with_closed_review` |
| FR19 (AC-FR19.1–19.3) | unit | mutation `defer-open`; n.a. needs nothing; `test_defer_resolved_by_later_answer` (latest Q for the area is not defer → no row needed) |

## Rollout & rollback [S F]

- **Rollout:** one PR; version bump to 2.1.0 through `/wf:release` (minor: new behavior, old research untouched). Repos in flight keep the old rule until they start a new task.
- **Rollback:** revert the commit or reinstall 2.0.1; research files written as v2 stay readable (extra header lines and `**Area:**`/`**User:**` lines are ignored by the old hook, which only reads `**A:**`).

## Open questions [S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## Amendments [opt]

| Date | Change | Approved by |
|------|--------|-------------|
| 2026-12-22 | A3 (dual-review P2): the design driver "Interview review blocks the SPEC" said only the spec kind emits `interview-review` findings; it now says research or spec kind, once per lint call — as FR14 ("lint and the edit gate"), FR18, this DESIGN's API contract and discover step 6 require. | tuanhm, 2026-12-22 |

## Approval [opt]

- **Approved by:** tuanhm
- **Date:** 2026-12-22
- **Notes:** approved in chat ("Duyệt") together with SPEC amendment A1; version 2.1.0 at release accepted.
