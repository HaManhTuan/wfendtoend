# Run log: Claude-native workflow (drop Cursor)

- **Slug:** `claude-native`
- **Started:** `2026-12-04`

The status table is updated in place (one row per phase). **Entries are append-only.**

## Status

| Phase | Skill | Entry command | Status | Notes |
|-------|-------|----------------|--------|-------|
| discover | `discover` | `/feature` (implicit) | done | Q1–Q4 + cited plugin findings; SPEC draft awaiting approval |
| lock-scope | `lock-scope` | | done | confirmed in SPEC (no second file) |
| plan | `write-plan` | | done | approved by tuanhm |
| risks | `risk-assess` | | done | in plan Risks table |
| tickets | `to-tickets` | | done | T1–T9, serial |
| implement | `implement` | | done | T1–T9; hooks + migrate test-first |
| review | `dual-review` | | done | 2 parallel sub-agents; 10 should-fix + nits fixed; `artifacts/reviews/claude-native.md` |
| verify | `verify` | | done | check-kit exit 0; live smoke; A1–A3 approved |
| ship | `ship` | | done | 65f0df6 on feat/claude-plugin-v2, together with pro-templates |
| release | `release` | `/wf:release` | doing | v2.0.0 ready; see artifacts/reviews/pro-templates-release.md |
| retro | `retro` | | todo | |

## Entries

### 2026-12-04T22:45:00+07:00 — discover

- **Cursor command:** _(implicit — user said “tôi muốn sửa hoàn toàn cho wf này và chuyển hẳn sang claude và bỏ cursor đi”)_
- **Skill:** `discover`
- **Outcome:** Discover started from the harness review in chat (13 findings). Grilling the open design choices.
- **Artifacts:** `artifacts/research/claude-native.md`

### 2026-12-04T23:05:00+07:00 — discover

- **Cursor command:** _(same)_
- **Skill:** `discover` → `research` (claude-code-guide subagent)
- **Outcome:** Q1–Q4 answered (plugin, hard-block hooks, findings 1–11, migrate). Plugin docs cited. SPEC draft written, waiting for approval.
- **Artifacts:** `artifacts/research/claude-native.md`, `artifacts/specs/claude-native.md`

### 2026-12-04T23:20:00+07:00 — lock-scope → plan → risks → tickets

- **Cursor command:** _(same; user approved SPEC and plugin name `wf`)_
- **Skill:** `lock-scope`, `write-plan`, `risk-assess`, `to-tickets`
- **Outcome:** SPEC approved by tuanhm. Scope edges live in the SPEC. Plan S1–S9 with risks; tickets T1–T9 run serially. Waiting for go-ahead to implement.
- **Artifacts:** `artifacts/specs/claude-native.md`, `artifacts/plans/claude-native.md`, `artifacts/tickets/claude-native.md`

### 2026-12-05T00:05:00+07:00 — implement

- **Entry command:** _(same; user said “duyệt plan, implement luôn cho tôi”)_
- **Skill:** `implement` (+ `tdd` for T3 hooks and T7 migrate, red runs recorded)
- **Outcome:** T1–T9 done. Plugin `wf` validates; marketplace source `"./"` accepted. Hook tests 28/28 (red first: 13 failures, 4 errors). Migrate test red (script missing) then 22/22. check-kit rewritten; it caught a broken chain (`greenfield` → `wf:setup` entry) and missing glossary terms, fixed. Live smoke with `claude -p --plugin-dir` in a scratch repo: status, edit deny, `skip gate:`, router injection, Stop gate all observed.
- **Artifacts:** see `artifacts/tickets/claude-native.md`

### 2026-12-05T00:40:00+07:00 — review

- **Entry command:** _(same)_
- **Skill:** `dual-review` (Standards ‖ Spec sub-agents, in parallel)
- **Outcome:** Findings reproduced by reviewers; all should-fix fixed test-first (waiver forgery by substring, case-insensitive state path, pasted deny message as waiver, migrate exit 1, bare entry-skill references, Cursor leftovers, FR9 claim words). Live smoke found `/wf:setup` gating itself; replaced by `scripts/setup-project.sh` + test. SPEC Amendments A1–A3 recorded, pending approval.
- **Artifacts:** `artifacts/reviews/claude-native.md`, `artifacts/specs/claude-native.md`

### 2026-12-05T00:50:00+07:00 — verify

- **Entry command:** _(same)_
- **Skill:** `verify`
- **Outcome:** pass. `bash scripts/check-kit.sh` exit 0 (validate, 43 skills, 38 hook tests, migrate, setup). Hook latency ≤ 72 ms. Live smoke on final code: setup, deny, status, skip gate, done gate. CI not run yet. Not committed (ship waits for the user).
- **Artifacts:** `artifacts/reviews/claude-native-verify.md`

### 2026-12-05T01:00:00+07:00 — approval

- **Entry command:** _(implicit — user said “ok. Duyệt. Chưa cần chạy 3,4 đâu”)_
- **Skill:** `run-log`
- **Outcome:** tuanhm approved SPEC amendments A1–A3 and the LICENSE holder rename. Ship (commit) and release deferred by the user; working tree left uncommitted.
- **Artifacts:** `artifacts/specs/claude-native.md`, `artifacts/reviews/claude-native-verify.md`

### 2026-12-05T10:50:00+07:00 — ship

- **Entry command:** _(implicit — user chose “Two commits on a new branch”, then “One commit, message covers both” after learning the split is not clean)_
- **Skill:** `ship`
- **Outcome:** Committed on branch `feat/claude-plugin-v2`, one commit with pro-templates (shared files cannot be split). check-kit ok (CI mode) before commit.
