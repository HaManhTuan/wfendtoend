# Run log: gate and lint read the same artifacts by different rules

- **Slug:** `artifact-reader`
- **Started:** `2026-12-29`

## Status

| Phase | Skill | Entry command | Status | Notes |
|-------|-------|----------------|--------|-------|
| diagnose | `diagnose` | implicit | done | root cause in the bug note |
| implement | `tdd` | | done | |
| verify | `verify` | | done | |
| ship | `ship` | | done | PR #3, merged by the user as `5c85c37` |
| release | `release` | `/wf:release` | done | 2.1.0 released, tag `v2.1.0` on `6404e27` |

## Entries

### 2026-12-29 — diagnose, implement, verify

- **Entry command:** _(implicit — user asked for the to-spec fix, then the shared artifact module)_
- **Skill:** steps of `diagnose`, `tdd` and `verify` followed by hand; the skills were not loaded
- **Outcome:** `scripts/wf_artifacts.py` is the only artifact reader; hook and linter call it. All kit checks exit 0.
- **Artifacts:** `artifacts/research/artifact-reader-bug.md`, `artifacts/reviews/artifact-reader-verify.md`

### 2026-12-29T16:03:34+07:00 — release

- **Entry command:** `/wf:release 2.1.0`
- **Skill:** `release`
- **Outcome:** version set to 2.1.0 on `chore/release-2.1.0`; release file written with status `ready`. Not merged, not tagged.
- **Artifacts:** `artifacts/reviews/artifact-reader-release.md`

### 2026-12-29T16:04:22+07:00 — verify

- **Entry command:** _(implicit — done gate asked for a fresh verify after the version bump)_
- **Skill:** `verify`
- **Outcome:** release tree checked, all steps exit 0. Merge, tag and sign-off are still open.
- **Artifacts:** `artifacts/reviews/artifact-reader-verify.md`

### 2026-12-29T16:11:06+07:00 — release

- **Entry command:** _(implicit — owner confirmed the release)_
- **Skill:** `release`
- **Outcome:** PR #4 merged, tag `v2.1.0` points at the merge commit, CI on `main` green. The tagged hook denied a draft SPEC in a throwaway repo. Owner signed. An installed copy has not been updated yet.
- **Artifacts:** `artifacts/reviews/artifact-reader-release.md`
