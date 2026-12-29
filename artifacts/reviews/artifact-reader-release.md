# Release: wf plugin 2.1.0

- **Slug:** `artifact-reader` (also covers `edit-gate-status`, `hidden-blocker`, `chat-confirmed`, `context-cost`)
- **Verify:** `artifacts/reviews/artifact-reader-verify.md` and the `-verify.md` file of each slug above
- **Verify SHA:** `4aab224` (the verified working tree as committed), merged as `5c85c37`; CI `check-kit` green on both
- **Status:** ready
- **Audience:** Claude Code users who install `wf@wfendtoend` from GitHub `HaManhTuan/wfendtoend`
- **Version or tag:** `v2.1.0` (`.claude-plugin/plugin.json` version 2.1.0), to be tagged on `main` after the merge

Users can update once `main` carries version 2.1.0. Until then this release is **ready**, not released.

- **PR with the changes:** https://github.com/HaManhTuan/wfendtoend/pull/3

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
| merge `chore/release-2.1.0` into `main` | not run | — | GitHub |
| tag the merge commit `v2.1.0` and push the tag | not run | — | GitHub |

## How we will know it worked

After the update and `/reload-plugins`, `/plugin` shows 2.1.0. In a repo with a current task, a code edit is denied while the SPEC is `draft`, also when its body mentions `**Status:** approved`.

## Sensitive surface

none. Hooks run locally and fail open on an internal error.

## Human steps

- Commit, push, open the PR, merge it, then tag the merge commit.
- Update the plugin on each machine: `/plugin` → Installed → Update now, then `/reload-plugins`.

## Owner sign-off

- **Name:** pending
- **When:** pending
- **Statement:** pending
