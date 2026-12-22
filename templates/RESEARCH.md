# Research: <title>

- **Slug:** `<slug>`
- **Interview:** v2
- **Mode:** discover | grill-me | cited | evidence
- **Profile:** lite | standard | full
- **Date:** `<YYYY-MM-DD>`
- **Question:** `<one sentence this file answers>`

<!--
Interview v2 (discover and grill-me): lint reads this file —
  python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only research
Keep `- **Interview:** v2`. Profile is required for mode discover (grill-me may delete the line).
Every Q&A entry carries **Area:** (one or more of: problem, roles, flows, rules, data, screens, edge,
nfr, scope, constraints, premortem), **User:** (the user's reply verbatim: chosen option labels or
typed text) and **A:** (the answer as recorded). An answer that starts with `n.a.` or `defer`
(English token, whatever the chat language) marks that one area not applicable or deferred, and
must carry exactly one area. Q ids only grow; never renumber.
-->

Discover mode requires **Q&A log** or **Waiver**. Cited mode requires **Findings** with a source on every non-obvious claim. Evidence mode requires **Authorization** and a pointer on every claim. Delete sections that the mode does not use, and say which mode you kept.

## Profile

`<lite | standard | full — why (one line). Discover only; the SPEC must use the same profile.>`

## Known from context

Read before the first question: code, existing artifacts, `GLOSSARY.md`. Do not ask the user what is here, except to confirm it by quoting it.

- `<fact — path:line>` (or `greenfield: no code yet`)

## Sources

| Source | Date seen | Taken | Fact or inference |
|--------|-----------|-------|-------------------|
| `<chat, path, URL, or ticket>` | `<YYYY-MM-DD>` | `<what we used>` | fact / inference |

## Spec snapshot

`<Five to ten bullets a planner can trust without re-reading chat. Empty until the design tree is resolved.>`

## Confirmed

- `<decision the user stated>`

## Assumptions

- `<only items the user accepted, or items listed under Waiver>`

## Ambiguities

| Item | Status | Resolution |
|------|--------|------------|
| `<open design choice>` | open / closed | `<answer or "deferred to wayfinder">` |

## Q&A log

Required for discover mode unless Waiver is filled. Questions come from `grilling` (AskUserQuestion, up to 4 independent per turn). Keep every answer on an `**A:**` line — the edit gate reads them.

### Q1. `<question>`

**Area:** `<problem>`

**User:** `<the user's reply, verbatim>`

**A:** `<answer>`

### Q2. `<question>`

**Area:** `<nfr>`

**User:** `<nfr>`

**A:** `<n.a. — why, or the answer>`

## Waiver

Delete this section unless the user typed `skip grill: …`.

- **User text:** `<the exact waiver>`
- **Assumptions accepted:** `<list>`
- **Recorded in run log:** yes

## Decisions

| Decision | Alternatives rejected | Why |
|----------|----------------------|-----|
| `<what we chose>` | `<what we did not>` | `<reason>` |

## Cited findings

Required for mode `cited`. Separate fact from inference. If sources conflict, say so in the row.

| Finding | Source | Fact or inference |
|---------|--------|-------------------|
| `<claim>` | `<URL or path, with version and date>` | fact / inference |

- **Recommendation:** `<what the SPEC should do with this>`
- **Open unknowns:** `<what we could not prove>`

## Evidence

Required for mode `evidence`. Stop if authorization is missing.

- **Target:** `<app, binary, or site>`
- **Authorization:** `<who confirmed ownership or permission, and when>`
- **Method and tools:** `<browser, source path, HAR, or other>`
- **Findings:** `<claim — pointer (file, symbol, screenshot, request id)>`
- **Unknowns:** `<what you could not prove>`
- **Limits:** `<obfuscation, missing symbols, dynamic-only behavior>`
- **Feed into SPEC:** `<which requirement this supports>`
