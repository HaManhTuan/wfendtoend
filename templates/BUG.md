# Bug: <title>

- **Slug:** `<slug>`
- **Date:** `<YYYY-MM-DD>`
- **Reported by:** `<who or where>`

## Symptom

`<What the user sees. Error text verbatim.>`

## Repro

1. `<step>`
2. `<step>`

- **Expected:** `<…>`
- **Actual:** `<…>`

## Evidence

- `<log line, stack frame, git bisect result — with a pointer>`

## Hypotheses

| # | Hypothesis | Check that falsifies it | Result |
|---|------------|-------------------------|--------|
| H1 | `<…>` | `<command>` | confirmed / rejected |

## Root cause

`<The confirmed cause, with the evidence row that proved it. Leave this heading empty until a hypothesis is confirmed: the edit gate opens when it is filled.>`

## Fix

`<What changes and why it addresses the root cause, not the symptom.>`

## Regression check

- **Command:** `<exact command>`
- **Assertion:** `<what fails before the fix and passes after>`
