# Run log: gate and lint read the same artifacts by different rules

- **Slug:** `artifact-reader`
- **Started:** `2026-12-29`

## Status

| Phase | Skill | Entry command | Status | Notes |
|-------|-------|----------------|--------|-------|
| diagnose | `diagnose` | implicit | done | root cause in the bug note |
| implement | `tdd` | | done | |
| verify | `verify` | | done | |
| ship | `ship` | | todo | not requested |

## Entries

### 2026-12-29 — diagnose, implement, verify

- **Entry command:** _(implicit — user asked for the to-spec fix, then the shared artifact module)_
- **Skill:** steps of `diagnose`, `tdd` and `verify` followed by hand; the skills were not loaded
- **Outcome:** `scripts/wf_artifacts.py` is the only artifact reader; hook and linter call it. All kit checks exit 0.
- **Artifacts:** `artifacts/research/artifact-reader-bug.md`, `artifacts/reviews/artifact-reader-verify.md`
