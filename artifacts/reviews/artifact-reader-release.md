# Release: wf plugin 2.1.0

- **Slug:** `artifact-reader` (also covers `edit-gate-status`, `hidden-blocker`, `chat-confirmed`, `context-cost`)
- **Verify:** `artifacts/reviews/artifact-reader-verify.md` and the `-verify.md` file of each slug above
- **Verify SHA:** `4aab224` (the verified working tree as committed), merged as `5c85c37`; CI `check-kit` green on both
- **Status:** released
- **Audience:** Claude Code users who install `wf@wfendtoend` from GitHub `HaManhTuan/wfendtoend`
- **Version or tag:** `v2.1.0` (`.claude-plugin/plugin.json` version 2.1.0), tagged on `main` at merge commit `6404e27`

`main` carries version 2.1.0 since 2026-12-29T16:09:26+07:00, so users can update.

- **PR with the changes:** https://github.com/HaManhTuan/wfendtoend/pull/3
- **Release PR:** https://github.com/HaManhTuan/wfendtoend/pull/4 — merged as `6404e27`; CI on `main` green: https://github.com/HaManhTuan/wfendtoend/actions/runs/52488196868

## Changelog

**Gate fixes**

- A draft SPEC or DESIGN no longer opens the edit gate because its body mentions `**Status:** approved`. Only the header counts.
- An untouched RESEARCH template no longer counts as answered questions.
- A review blocker is found under any heading, in any findings table, and after a blank line inside a table.
- A review with no findings table keeps the gate closed.
- A `## Root cause` that holds only a listed placeholder or a comment no longer opens the gate.
- Research with `## Confirmed from chat` facts (the `to-spec` path) is accepted. The SPEC must still be approved.

**Less context**

- `spec_lint.py <slug> --scaffold <spec|design|plan|tickets> [--profile <p>]` prints only the template sections a profile needs. The authoring skills use it and read worked examples by section.
- Lint prints the first 30 findings; `--all` prints the rest.

**Internal**

- `scripts/wf_artifacts.py` is the one artifact reader, used by the hook and the linter.

## Migration

No command. A task in progress may be denied after the update if it passed only through one of the holes above; the denial says what is missing. Two cases to expect:

- A `-spec-review.md` that says "None" without a table: add the findings table header from `templates/SPEC-REVIEW.md`.
- Research with no answered question: fill the Q&A log or `## Confirmed from chat`, or type `skip grill: <reason>`.

Content hashes are unchanged, so existing reviews do not become stale.

- **Reversible:** yes

## Flag / default

none

## Rollback

- **Repo:** revert merge commit `5c85c37` against its first parent in a PR, and publish the result with a higher version, 2.1.1, so that installed copies see an update.
- **One user, at once:** `/plugin uninstall wf@wfendtoend`. The gates stop and `artifacts/` is untouched.
- **Approver if there is no rollback:** n/a

## Deploy

| Command | Exit | When | Where |
|---------|------|------|-------|
| merge PR #4 into `main` (by the owner) | merged | 2026-12-29T16:09 | GitHub |
| annotated tag `v2.1.0` on `6404e27`, pushed (by the owner) | present on the remote | 2026-12-29 | GitHub |

## How we will know it worked

After the update and `/reload-plugins`, `/plugin` shows 2.1.0. In a repo with a current task, a code edit is denied while the SPEC is `draft`, also when its body mentions `**Status:** approved`.

## Sensitive surface

none. Hooks run locally and fail open on an internal error.

## Human steps

- Update the plugin on each machine: `/plugin` → Installed → Update now, then `/reload-plugins`.

## Owner sign-off

- **Name:** tuanhm
- **When:** 2026-12-29T16:11:06+07:00
- **Statement:** "tôi xác nhận phát hành 2.1.0"
