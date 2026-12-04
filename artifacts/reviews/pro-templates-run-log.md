# Run log: Professional SPEC / DESIGN / PLAN / TICKETS templates

- **Slug:** `pro-templates`
- **Started:** `2026-12-05`

The status table is updated in place (one row per phase). **Entries are append-only.**

## Status

| Phase | Skill | Entry command | Status | Notes |
|-------|-------|---------------|--------|-------|
| discover | `discover` | _(implicit)_ | done | Q1–Q8; SPEC approved by tuanhm 2026-12-05; A1 approved 2026-12-05 |
| lock-scope | `lock-scope` | | done | scope lives in SPEC (In/Out of scope); no second file |
| plan | `write-plan` | | done | `artifacts/plans/pro-templates.md` (v1 shape: SPEC is v1) |
| risks | `risk-assess` | | done | 7 rows in plan; top: approve-stales-review, forged accept |
| tickets | `to-tickets` | | done | T1–T8 |
| implement | `implement` | | done | T1–T8 done; check-kit ok |
| review | `dual-review` | | done | 2 + 8 findings; all fixed except one nit (accept matched by R-id) |
| verify | `verify` | | done | check-kit ok; 62 hook + 23 lint tests; live runs recorded |
| ship | `ship` | | done | branch feat/claude-plugin-v2, one commit with claude-native (shared files cannot be split) |
| release | `release` | `/wf:release` | doing | v2.0.0 tagged + pushed; released when merged to main |
| retro | `retro` | | todo | |

## Entries

### 2026-12-05T01:10:00+07:00 — discover

- **Entry command:** _(implicit — user said “các template hiện tại format có quá sơ sài … Tôi cần các template phải thật chuyên nghiệp và đúng trọng tâm”)_
- **Skill:** `discover`
- **Outcome:** Assessed all templates against ISO/IEC/IEEE 29148, Google design doc / RFC, arc42 / C4, MADR. Gaps recorded in research. Grilling the structure decisions.
- **Artifacts:** `artifacts/research/pro-templates.md`

### 2026-12-05T01:25:00+07:00 — discover

- **Entry command:** _(same)_
- **Skill:** `discover` → `grilling` (2 AskUserQuestion batches)
- **Outcome:** Q1–Q6 answered: separate DESIGN.md, 3 profiles, lint gate, Mermaid, SPEC+DESIGN gate for standard/full, English headings + user-language body. SPEC draft written.
- **Artifacts:** `artifacts/research/pro-templates.md`, `artifacts/specs/pro-templates.md`

### 2026-12-05T01:40:00+07:00 — discover (follow-up)

- **Entry command:** _(implicit — user asked whether dedicated agents should review spec + plan in parallel, or extra commands)_
- **Skill:** `discover` → `grilling`
- **Outcome:** Q7–Q8: automatic parallel reviewers + `/wf:review-spec`; gate requires a current, blocker-free review for standard/full. SPEC draft updated (FR11–FR13, NFR6, failure modes). Still awaiting approval.
- **Artifacts:** `artifacts/research/pro-templates.md`, `artifacts/specs/pro-templates.md`

### 2026-12-05T01:55:00+07:00 — SPEC approved

- **Entry command:** _(implicit — user said “tôi duyệt. Nhưng review thì phải theo quan điểm nào, rule nào, skill nào”)_
- **Skill:** `discover`
- **Outcome:** SPEC approved by tuanhm. User asked which viewpoint/rules/skills reviewers follow → Amendment A1 (rubrics with rule ids, severity scale, preloaded skills) proposed, pending approval.
- **Artifacts:** `artifacts/specs/pro-templates.md`

### 2026-12-05T02:05:00+07:00 — A1 approved, plan + tickets

- **Entry command:** _(implicit — user said “Tôi thấy làm như bạn được đó. Triển khai đầy đủ cho tôi”)_
- **Skill:** `lock-scope` → `write-plan` → `risk-assess` → `to-tickets`
- **Outcome:** A1 approved by tuanhm. Scope confirmed from the SPEC. Plan S1–S8 with risks; tickets T1–T8. The user's message is the go-ahead to implement in full.
- **Artifacts:** `artifacts/specs/pro-templates.md`, `artifacts/plans/pro-templates.md`, `artifacts/tickets/pro-templates.md`

### 2026-12-05T03:30:00+07:00 — implement

- **Entry command:** _(same)_
- **Skill:** `implement` → `tdd`
- **Outcome:** T1 `spec_lint.py` (26 rules) + 20 lint tests (one mutation per rule). T2 templates v2 (SPEC, DESIGN, PLAN, TICKETS, ADR/MADR, SPEC-REVIEW) — `--check-templates` ok. T3 worked example `team-invites` (research, SPEC, DESIGN, PLAN, TICKETS, review) lint-clean. T4 gate: 18 new hook tests written first (9 failures + 2 errors red), then green (57). T5 three reviewer agents + rubrics (RQ/DS/PL). T6 skills `write-design`, `review-spec` (entry), `artifact-review` (primitive; renamed from spec-review to avoid the GLOSSARY "Spec review" clash), 10 skills updated, router 4.9k chars, README, GLOSSARY, setup `designs/`. T7 check-kit: lint tests, template drift, example lint, rubric ids — two deliberate breaks failed it. T8 live smoke: incomplete approved SPEC denied; `/wf:review-spec spec` on a seeded SPEC found the invented FR8 (R1) and the dropped Q8 (R2); its review surfaced 4 real defects in the worked example, fixed.
- **Artifacts:** see tickets; verify to follow

### 2026-12-05T04:10:00+07:00 — dual-review + verify

- **Skill:** `dual-review` → `verify`
- **Outcome:** Standards: 2 should-fix (bold severity bypass, code flagged as placeholder) + 3 nits — fixed test-first. Spec: verify missing, scoped hashes, DESIGN-side tests, A1 preload, NFR1 evidence — fixed; reviewer agents now preload skills via `skills:` (verified live). Nit left open: accept matched by slug + R-id. check-kit ok.
- **Artifacts:** `artifacts/reviews/pro-templates.md`, `artifacts/reviews/pro-templates-verify.md`

### 2026-12-05T10:30:00+07:00 — pre-commit review, round 2

- **Entry command:** _(implicit — user said “review lại lượt nữa trước khi commit và release”)_
- **Skill:** `dual-review` (+ docs consistency reviewer) → `verify`
- **Outcome:** 3 independent reviewers over the whole uncommitted tree. ~25 findings; all should-fix fixed (shellcheck, pycache, non-UTF-8 fail-open, migrate foreign symlinks, Windows python, broken skill chains, stale docs). 4 nits open (see review). check-kit ok in CI mode; shellcheck ok.
- **Artifacts:** `artifacts/reviews/pro-templates.md`, `artifacts/reviews/pro-templates-verify.md`

### 2026-12-05T10:50:00+07:00 — ship

- **Entry command:** _(implicit — user chose “Two commits on a new branch”, then “One commit, message covers both” after learning the split is not clean)_
- **Skill:** `ship`
- **Outcome:** Committed on branch `feat/claude-plugin-v2`, one commit with claude-native (shared files cannot be split). check-kit ok (CI mode) before commit.

### 2026-12-05T11:00:00+07:00 — release

- **Entry command:** _(implicit — user chose “Push + tag v2.0.0”)_
- **Skill:** `release`
- **Outcome:** Release file written (status ready). Branch pushed and tag v2.0.0 created; users receive it after the merge to `main`.
- **Artifacts:** `artifacts/reviews/pro-templates-release.md`

### 2026-12-05T12:00:00+07:00 — fix all open items (round 3)

- **Entry command:** _(implicit — user said “các điều còn mở cần sửa lại hết cho tôi. Tôi muốn hoàn hảo nhất”, after asking why the branch was pushed with open items)_
- **Skill:** `implement` → `tdd` → `verify`
- **Outcome:** structure checks extracted + tested (11 seeded defects); accept bound to a finding fingerprint (tests first, live E2E ok); README update instructions verified against the docs; CI runs on every push; Amendment A2 written (pending approval). Committed locally only — no push, tag untouched, waiting for the user.

### 2026-12-05T13:00:00+07:00 — release 2.0.1 via PR

- **Entry command:** _(implicit — user said “duyệt a. 2,3 làm như nào hợp lý là được”)_
- **Skill:** `release`
- **Outcome:** Amendment A2 approved. Version 2.0.1; `v2.0.0` tag kept (superseded, never on `main`). Branch pushed, PR to `main` opened; `v2.0.1` to be tagged on the merge commit.

### 2026-12-05T13:30:00+07:00 — 2.0.1 released

- **Entry command:** _(implicit — user said “ok. Đã merge MR”)_
- **Skill:** `release`
- **Outcome:** PR #1 merged as `103b2d9`; `v2.0.1` tagged on it and pushed; release record set to released.
