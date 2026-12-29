# Run log: authoring phases load text they do not use

- **Slug:** `context-cost`
- **Started:** `2026-12-29`

## Status

| Phase | Skill | Entry command | Status | Notes |
|-------|-------|----------------|--------|-------|
| diagnose | `diagnose` | implicit | done | measured sizes in the bug note |
| implement | `tdd` | | done | |
| verify | `verify` | | done | |
| ship | `ship` | | todo | not requested |

## Entries

### 2026-12-29T15:48:00+07:00 — diagnose, implement, verify

- **Entry command:** _(implicit — user asked to improve the places that use too much context)_
- **Skill:** steps of `diagnose`, `tdd` and `verify` followed by hand; the skills were not loaded. Handled as a bug note, not a SPEC, because no gate, lint rule or review step changes.
- **Outcome:** profile-aware scaffold, capped lint output, examples read by section, shorter router. `check-kit.sh` exit 0.
- **Artifacts:** `artifacts/research/context-cost-bug.md`, `artifacts/reviews/context-cost-verify.md`
