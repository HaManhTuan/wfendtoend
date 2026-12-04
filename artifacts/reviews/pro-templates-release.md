# Release: wf plugin 2.0.1 (claude-native + pro-templates)

- **Slug:** `pro-templates` (also covers `claude-native`)
- **Verify:** `artifacts/reviews/pro-templates-verify.md`, `artifacts/reviews/claude-native-verify.md`
- **Verify SHA:** `3feb198` (check-kit ok in CI mode; round-3 fixes on top of `65f0df6`)
- **Status:** released
- **Audience:** Claude Code users who install `wf@wfendtoend` from GitHub `HaManhTuan/wfendtoend`
- **Version or tag:** `v2.0.1` (`.claude-plugin/plugin.json` version 2.0.1), tagged on `main` after the merge

`v2.0.0` was tagged and pushed on `aab3d1a` before the round-3 fixes. It never reached users (not on `main`). The tag is kept, not moved — deleting a pushed tag cannot be undone for anyone who fetched it — and is superseded by `v2.0.1`.

Users receive it only when the default branch (`main`) carries this commit: the marketplace installs from the repo's default branch. Until the branch is merged, this release is **ready**, not released.

- **PR:** https://github.com/HaManhTuan/wfendtoend/pull/1 — merged as `103b2d9`

## Changelog

- The kit is a Claude Code plugin: install with `/plugin marketplace add HaManhTuan/wfendtoend` and `/plugin install wf@wfendtoend`; slashes are `/wf:<name>`.
- Gates are enforced by hooks: no code edits before grill + approved SPEC (or a bug root cause); waivers only when the user types them; "done" without verify is sent back once.
- Cursor support removed. `/wf:migrate` removes an old Cursor install (hash-matched, with backup).
- SPEC / DESIGN / PLAN / TICKETS / ADR templates v2 with lite / standard / full profiles and a worked example.
- `spec_lint.py` checks completeness and traceability; the gate requires it for v2 SPECs.
- Independent reviewer agents (requirements, design, plan) with rubrics; `/wf:review-spec`; `accept finding: R<n> …` for a blocker the user keeps, bound to that exact finding.
- 2.0.1 over the unreleased 2.0.0 tag: accept bound to the finding, tested structure checks, CI on every push, plugin update docs.

## Migration

Repos with the Cursor kit: `/wf:migrate` (dry-run first, backup to `.wfendtoend-backup/`). New repos: `/wf:setup`. Existing v1 artifacts keep the old gate rules.

- **Reversible:** yes — migrate keeps a backup; uninstall with `/plugin uninstall wf@wfendtoend`.

## Flag / default

none

## Rollback

Users: `/plugin uninstall wf@wfendtoend` (hooks stop; `artifacts/` is untouched). Repo: revert the merge commit on `main`, or do not merge the branch.

- **Approver if there is no rollback:** n/a

## Deploy

| Command | Exit | When | Where |
|---------|------|------|-------|
| `git push -u origin feat/claude-plugin-v2` | see run log | 2026-12-05 | GitHub |
| `git tag -a v2.0.0` + `git push origin v2.0.0` (on `aab3d1a`, superseded) | 0 | 2026-12-05 | GitHub |
| `git push origin feat/claude-plugin-v2` + `gh pr create --base main` | 0 (CI green on push and PR) | 2026-12-05 | GitHub |
| `git tag -a v2.0.1 103b2d9` + `git push origin v2.0.1` | 0 | 2026-12-05 | GitHub |

## How we will know it worked

The first GitHub Actions run of `check-kit` on the branch is green; after merge, `/plugin install wf@wfendtoend` in a fresh repo followed by `/wf:setup` and a code edit is denied by the edit gate.

## Sensitive surface

none (both SPECs). Hooks run locally and fail open; migrate deletes only hash-matched kit files after a backup.

## Human steps

- Merge `feat/claude-plugin-v2` into `main` (PR) once CI is green — that is when users receive 2.0.1. Then tag `v2.0.1` on the merge commit.
- Windows users: untested; hooks need Python 3 (`python3` or `python`).

## Owner sign-off

- **Name:** tuanhm
- **When:** 2026-12-05
- **Statement:** chose "Push + tag v2.0.0" for SHA 65f0df6; after round 3 said "2,3 làm như nào hợp lý là được" → keep `v2.0.0`, release as 2.0.1 via PR. Status stays `ready` until merged to `main`. Merged by tuanhm ("Đã merge MR", 2026-12-05) → `released`.
