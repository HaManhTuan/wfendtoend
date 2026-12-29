# Bug: authoring phases load text they do not use

- **Slug:** `context-cost`
- **Date:** `2026-12-29`
- **Reported by:** user ("improve the places that use too much context")

## Symptom

A `/wf:feature` run spends context on kit files whose content does not apply to the task. The same loads repeat after a compaction and in each new session.

## Repro

1. Run `/wf:feature` for a `lite` or `standard` change and list the kit files each phase tells the agent to read.
2. Count their size with `wc -c`.

- **Expected:** a phase loads the sections its profile needs.
- **Actual:** every profile loads the full template, then a full worked example.

## Evidence

- `templates/SPEC.md` is 9,645 bytes for every profile, although lite requires 8 of its 24 sections.
- `discover`, `write-design`, `write-plan` and `to-tickets` each say "Depth to aim for" and name a worked example: 16,326 + 13,262 + 7,002 + 9,097 = 45,687 bytes.
- `scripts/spec_lint.py` prints every finding. A raw template or early draft prints one line per placeholder, and the skills run lint in a loop.
- `hooks/router.md` (5,008 bytes) enters every session. Its gate section repeats what the deny message says at the moment it applies.
- `implement` does not say what to read per ticket, so an agent may re-read the whole SPEC, DESIGN and TICKETS for each one.

## Hypotheses

| # | Hypothesis | Check that falsifies it | Result |
|---|------------|-------------------------|--------|
| H1 | The skills point at whole files because nothing can print the part a profile needs | Look for such a command in `scripts/` | confirmed: `SECTIONS` in `spec_lint.py` holds the data, but only lint uses it |

## Root cause

The kit has the per-profile section table, but no command that prints a template from it, and the skills name whole files without saying when a part is enough. So every phase loads the largest version (H1).

## Fix

- `spec_lint.py --scaffold <kind> --profile <p> --slug <slug>` prints only the sections that profile needs. The four authoring skills use it.
- Worked examples become a lookup of one section, not a required read.
- Lint prints the first 30 findings and the number left; `--all` prints the rest.
- Shorter gate text in the router. `implement` reads one ticket block and the ids it covers. `verify` and `tdd` keep long command output in a file.
- No gate, lint rule or review step changes.

## Regression check

- **Command:** `python3 -m unittest discover -s tests/lint`
- **Assertion:** the `Scaffold` tests: a scaffold has every section its profile requires and no others, lints with placeholder-type findings only, and the lite SPEC scaffold is under half the size of the template.
