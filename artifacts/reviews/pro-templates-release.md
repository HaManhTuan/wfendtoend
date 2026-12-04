# Release: wf plugin 2.0.0 (claude-native + pro-templates)

- **Slug:** `pro-templates` (also covers `claude-native`)
- **Verify:** `artifacts/reviews/pro-templates-verify.md`, `artifacts/reviews/claude-native-verify.md`
- **Verify SHA:** `65f0df6` (check-kit ok in CI mode on the clean commit)
- **Status:** ready
- **Audience:** Claude Code users who install `wf@wfendtoend` from GitHub `HaManhTuan/wfendtoend`
- **Version or tag:** `v2.0.0` (`.claude-plugin/plugin.json` version 2.0.0)

Users receive it only when the default branch (`main`) carries this commit: the marketplace installs from the repo's default branch. Until the branch is merged, this release is **ready**, not released.

## Changelog

- The kit is a Claude Code plugin: install with `/plugin marketplace add HaManhTuan/wfendtoend` and `/plugin install wf@wfendtoend`; slashes are `/wf:<name>`.
- Gates are enforced by hooks: no code edits before grill + approved SPEC (or a bug root cause); waivers only when the user types them; "done" without verify is sent back once.
- Cursor support removed. `/wf:migrate` removes an old Cursor install (hash-matched, with backup).
- SPEC / DESIGN / PLAN / TICKETS / ADR templates v2 with lite / standard / full profiles and a worked example.
- `spec_lint.py` checks completeness and traceability; the gate requires it for v2 SPECs.
- Independent reviewer agents (requirements, design, plan) with rubrics; `/wf:review-spec`; `accept finding: R<n> …` for a blocker the user keeps.

## Migration

Repos with the Cursor kit: `/wf:migrate` (dry-run first, backup to `.wfendtoend-backup/`). New repos: `/wf:setup`. Existing v1 artifacts keep the old gate rules.

- **Reversible:** yes — migrate keeps a backup; uninstall with `/plugin uninstall wf@wfendtoend`.

## Flag / default

none

## Rollback

Users: `/plugin uninstall wf@wfendtoend` (hooks stop; `artifacts/` is untouched). Repo: `git revert 65f0df6` on `main` after merge, or do not merge the branch.

- **Approver if there is no rollback:** n/a

## Deploy

| Command | Exit | When | Where |
|---------|------|------|-------|
| `git push -u origin feat/claude-plugin-v2` | see run log | 2026-12-05 | GitHub |
| `git tag -a v2.0.0` + `git push origin v2.0.0` | see run log | 2026-12-05 | GitHub |

## How we will know it worked

The first GitHub Actions run of `check-kit` on the branch is green; after merge, `/plugin install wf@wfendtoend` in a fresh repo followed by `/wf:setup` and a code edit is denied by the edit gate.

## Sensitive surface

none (both SPECs). Hooks run locally and fail open; migrate deletes only hash-matched kit files after a backup.

## Human steps

- Merge `feat/claude-plugin-v2` into `main` (PR) once CI is green — that is when users receive 2.0.0.
- Windows users: untested; hooks need Python 3 (`python3` or `python`).

## Owner sign-off

- **Name:** tuanhm
- **When:** 2026-12-05
- **Statement:** chose "Push + tag v2.0.0" for SHA 65f0df6; status stays `ready` until merged to `main`.
