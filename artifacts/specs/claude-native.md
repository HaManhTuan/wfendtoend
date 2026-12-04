# SPEC: Claude-native workflow plugin (drop Cursor)

- **Slug:** `claude-native`
- **Profile:** full
- **Status:** approved
- **Date:** `2026-12-04`
- **Owner:** tuanhm
- **Supersedes:** Cursor install path (`.cursor/`, `scripts/install-to-project.sh`, `scripts/link-claude.sh`)

## Problem

The owner now works only in Claude Code. The kit is a Cursor kit with a symlink bridge. In Claude Code, `/feature` names phase skills it cannot load (`disable-model-invocation`), the iron laws are prose that nothing enforces, there is no notion of the current task, and the installer cannot upgrade a project or install a working `--cursor-only` set. Every new session re-derives where work stands, and "done" can be claimed with no verify file.

## Users / stakeholders

| Who | Need | Served when |
|-----|------|-------------|
| Developer in Claude Code (owner, teammates) | Start `/wf:feature`, get grilled, then build with gates | Phase skills load in order; code edits are blocked until gates pass |
| Same developer, next session | Resume without restating | Session starts with slug + phase status injected |
| Project with old Cursor install | Move to the plugin without losing own files | Migrate removes only kit-owned unchanged files, with backup |
| Kit maintainer | Change the kit safely | `scripts/check-kit.sh` + CI fail on drift |

## Success looks like

- **Metric:** gate escapes in a scripted session — production-file edits that succeed before an approved SPEC (or bug root cause) exists.
- **Baseline:** unmeasured (no gate exists, so every edit escapes).
- **Target:** 0 escapes through Edit/Write/MultiEdit/NotebookEdit in hook tests.
- **When measured:** at verify (hook test suite) and one live `claude --plugin-dir .` smoke.
- **Not success:** a rule that says "do not edit" with no hook behind it.

## Happy path

1. Developer runs `/plugin marketplace add HaManhTuan/wfendtoend`, `/plugin install wf@wfendtoend`, then `/wf:setup` in the app repo.
2. `/wf:setup` seeds `artifacts/`, `GLOSSARY.md`, `docs/agents/issue-tracker.md`, `.gitignore` lines, and optional project `.claude/settings.json` (`extraKnownMarketplaces` + `enabledPlugins`).
3. Developer types `/wf:feature add login`. The skill sets the current slug, logs the run, and loads `discover`, which grills with AskUserQuestion.
4. Claude tries to edit `src/…` before SPEC approval → PreToolUse denies with the missing gate named.
5. SPEC approved → plan → tickets → implement. Edits pass the gate.
6. Claude says "done" with no verify file → Stop hook blocks once and asks for `verify`.
7. Next day, a new session shows: current slug, phase table, next action.

## Failure modes

| Trigger | User-visible result | System behavior |
|---------|---------------------|-----------------|
| Plugin enabled in a repo with no `artifacts/` | Nothing | Hooks inert; no gate, no injected status beyond the short router |
| No current slug, code edit attempted in a set-up repo | Deny: "no current task — start /wf:feature, /wf:bug, or type `skip gate: <reason>`" | Edit refused |
| Agent writes a fake `## Waiver` | Deny | Waiver counts only if the UserPromptSubmit hook logged the same `skip grill:` text from the user |
| Agent writes `artifacts/.wf/*` state to unblock itself | Deny | Hook protects `artifacts/.wf/gate-*` and `waivers.log` from Edit/Write |
| Hook crashes (python error) | Edit allowed, warning on stderr | Fail open with a visible message; never brick the session |
| Stop hook loops | — | Blocks at most once per stop (`stop_hook_active` respected; absent key treated as false) |
| Migrate meets a kit file the project edited | Kept, listed in report | Removed only when hash matches a known kit version; everything removed is backed up |

## Functional requirements

| ID | Requirement | Acceptance |
|----|-------------|------------|
| FR1 | Repo is a valid Claude Code plugin `wf` and its own marketplace `wfendtoend` | Given the repo, when `claude plugin validate .` runs, then it passes (warnings listed in verify) |
| FR2 | Cursor surface removed | Given the tree, when searched, then no `.cursor/`, no `.claude/skills` or `.claude/commands` symlinks, no `install-to-project.sh` / `link-claude.sh`, and no "Cursor" outside migrate docs, history artifacts, and ATTRIBUTION |
| FR3 | Entry skills replace commands: `feature`, `greenfield`, `bug`, `ask`, `architecture`, `setup`, `status`, `migrate` (+ existing `handoff`, `prototype`, `teach`, `triage`, `wayfinder`, `release`) | Given `/wf:<entry>`, then the skill exists with `disable-model-invocation: true` |
| FR4 | Phase skills chain | Given any skill an entry skill tells Claude to run, then that skill is not `disable-model-invocation`; primitives set `user-invocable: false`. `check-kit` enforces it |
| FR5 | Current task state | Given `/wf:feature|greenfield|bug`, then `artifacts/.wf/current` holds the slug; `/wf:status` prints slug + phase table + next action; `/wf:status done` clears it |
| FR6 | SessionStart injects router + status | Given a session start/resume/clear/compact in a set-up repo, then context holds the router (≤10,000 chars total) and the current slug's phase table |
| FR7 | Edit gate | Given a set-up repo, when Edit/Write/MultiEdit/NotebookEdit targets a path inside the project but outside `artifacts/`, `docs/adr/`, `GLOSSARY.md`, then it is allowed only if (a) current slug has research with a real Q&A answer or a hook-logged waiver, **and** an approved SPEC, **or** (b) `artifacts/research/<slug>-bug.md` has a filled Root cause, **or** (c) a `skip gate:` the user typed this session |
| FR8 | Waiver provenance | Given the user types `skip grill: …` or `skip gate: …`, then UserPromptSubmit appends it to `artifacts/.wf/waivers.log` with session id + time; Edit/Write to `artifacts/.wf/` is denied |
| FR9 | Done-claim gate | Given the final assistant message claims done/fixed/pass/xong/hoàn thành and there are uncommitted changes outside `artifacts/` and no `artifacts/reviews/<slug>-verify.md` newer than those changes, then Stop blocks once with "run verify" |
| FR10 | Dual review uses plugin agents | `agents/standards-reviewer.md` and `agents/spec-reviewer.md` exist; `dual-review` launches both in parallel |
| FR11 | Grilling in Claude Code | `grilling` asks through AskUserQuestion, up to 4 independent questions per batch with a recommended option; dependent questions stay one per turn |
| FR12 | Run log is tool-neutral | Template and skills say **Entry command**, not "Cursor command" |
| FR13 | Migrate from Cursor install | Given a project with the old kit, when `scripts/migrate-from-cursor.sh <path> --dry-run` then without it, then kit-owned files whose hash matches any historical kit version are removed (backed up under `.wfendtoend-backup/<ts>/`), kit symlinks under `.claude/` removed, edited files kept and listed, project `.cursor/` files not from the kit untouched |
| FR14 | Kit checks | `scripts/check-kit.sh` runs: plugin validate, frontmatter (name = dir, description present), FR4 chaining rule, template references resolve, hook tests, no Cursor leftovers, `shellcheck` when installed. `.github/workflows/check.yml` runs it |
| FR15 | Own audit trail | `delivery-gates` run log status table brought up to date with the skipped phases marked; this change keeps a full run log |
| FR16 | Docs | README (Vietnamese) rewritten for the plugin: install, `/wf:` cheat sheet, gates and escapes, migrate. `examples/cv-intro-site.md` updated to `/wf:` slashes |

## Non-functional requirements

| ID | Area | Requirement | How verified |
|----|------|-------------|--------------|
| NFR1 | performance | Each hook finishes < 300 ms on this repo | time the hook tests |
| NFR2 | reliability | Hooks fail open with a stderr warning on internal error; never on a gate decision | test with corrupt state file |
| NFR3 | security | Hooks only read project files and write `artifacts/.wf/`; no network; migrate backs up before delete | review + tests |
| NFR4 | accessibility | n/a — no UI | — |
| NFR5 | operability | Every deny names the missing gate and the escape | hook tests assert message text |

## Data and contracts

- **Entities:** `artifacts/.wf/current` (one line: slug); `artifacts/.wf/waivers.log` (JSON lines: time, session_id, kind, text). Both untracked (gitignore keeps only `*.md`).
- **APIs / events touched:** Claude Code hook events SessionStart, UserPromptSubmit, PreToolUse (Edit|Write|MultiEdit|NotebookEdit), Stop.
- **Compatibility:** slash names change from `/feature` to `/wf:feature`. Artifact paths and templates stay the same.
- **Migration:** FR13. Reversible: backup folder.

## UX notes

Deny and block messages are one short paragraph: what is missing, the file to fill, the escape. Router text stays factual and under the cap.

## Constraints

Hooks in Python 3 standard library (python3 is on macOS and in CI). Bash for scripts. No jq dependency in hooks.

## Sensitive surface

none in the product sense. The plugin runs code on the user's machine (hooks) and migrate deletes files: mitigated by NFR2, NFR3, dry-run and backup.

## In scope

- Findings 1–11 from the review in `artifacts/research/claude-native.md`.
- Plugin layout, entry skills, hooks, agents, migrate script, check-kit + CI, README/example rewrite, run-log rename, delivery-gates log fix.

## Out of scope

- Behavior evals with `claude -p` (finding 12) → later wayfinder.
- New security-review and chore skills (finding 13) → later wayfinder.
- Guarding shell redirection (`echo > file` through Bash). Documented as a known limit.
- Publishing a release / version tag (that is `/wf:release`, asked separately).

## Assumptions

- Plugin name `wf`, marketplace name `wfendtoend` — confirmed by tuanhm 2026-12-04.
- GitHub repo stays `HaManhTuan/wfendtoend`.

## Open questions

| Question | Blocks plan? | Owner |
|----------|--------------|-------|
| ~~Plugin name `wf` OK?~~ Closed: yes (tuanhm, 2026-12-04) | no | tuanhm |
| Does bare `/feature` also work for plugin skills? | no — checked in live smoke, docs use `/wf:` | Claude |

## Verification approach

- **Automated seam:** hook scripts fed recorded JSON on stdin (allow/deny/block cases per FR7–FR9); `claude plugin validate .`; `check-kit.sh`; migrate script against a scratch project built from an old kit commit.
- **Manual:** one live `claude --plugin-dir .` session: `/wf:status`, a denied edit, router present.
- **Unacceptable waiver:** shipping hooks without the deny/allow tests.

## Amendments

| Date | Change | Approved by |
|------|--------|-------------|
| 2026-12-05 | **A1 (FR8):** Edit/Write to `artifacts/.wf/` is denied **except `artifacts/.wf/current`**, which entry skills and `/wf:status` must write. Paths are compared case-insensitively. | tuanhm, 2026-12-05 |
| 2026-12-05 | **A2 (FR8):** a typed waiver counts anywhere in the prompt except right after a backtick (quoted text) or with a placeholder reason such as `<reason>`; a research Waiver counts only when its User text equals a logged grill waiver exactly. Tightens, does not widen. | tuanhm, 2026-12-05 |
| 2026-12-05 | **A3 (FR9):** claim words include `pass/passes/passed/passing`; a claim negated earlier in its sentence does not count; code committed after the task started counts as a change. | tuanhm, 2026-12-05 |

## Approval

- **Approved by:** tuanhm
- **Date:** 2026-12-04
- **Notes:** plugin name `wf` confirmed. Scope edges (In/Out/Assumptions/Open questions) confirmed with the SPEC; no separate scope file.
