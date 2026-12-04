# Research: claude-native

- **Slug:** `claude-native`
- **Date:** `2026-12-04`
- **Mode:** discover
- **Question:** How should the kit become Claude Code–only, and which review findings does this change fix?

## Sources

| Source | Date seen | Taken | Fact or inference |
|--------|-----------|-------|-------------------|
| Chat: harness review (13 findings) | 2026-12-04 | Problem list | fact |
| Installer smoke test in scratchpad | 2026-12-04 | `--cursor-only` installs no templates/.gitignore; edited kit file is skipped forever on reinstall | fact |

## Confirmed

- User no longer uses Cursor. Target is Claude Code only; remove Cursor surface.
- User wants the workflow fixed "hoàn toàn" (all review findings in scope unless deferred below).

## Review findings (input)

1. `disable-model-invocation` skills cannot be chained by `/feature`; commands name skills without paths.
2. Iron laws are prose only — no hooks, no CI.
3. No "current task" pointer; no `/resume` or `/status`.
4. Kit's own last 3 commits have no artifacts.
5. `delivery-gates` run log: status table stale; dual-review/risk-assess skipped without waiver.
6. `--cursor-only` installs skills that reference missing `templates/`.
7. No upgrade path; manifest has no per-file hash.
8. `check-kit.sh` is phrase-grep only.
9. `--symlink` makes absolute links; install note repeats `.gitignore` advice.
10. No `.claude/agents` for dual-review; grilling ignores AskUserQuestion.
11. "Cursor command" naming in run log.
12. No behavior evals.
13. No in-kit security review; no light path for chores.

## Q&A log

Asked as one AskUserQuestion batch of four (deviation from one-question-per-turn; the batch tool is itself finding #10).

### Q1. How is the kit distributed once it is Claude-only?

**A:** Claude Code plugin (marketplace from this repo). `/plugin update` replaces the installer upgrade problem (#7). Project files (templates, GLOSSARY, artifacts dirs) are seeded by a setup skill.

### Q2. How hard do hooks enforce the iron laws?

**A:** Hard block. PreToolUse blocks Edit/Write outside `artifacts/` when the current task has no Q&A log or waiver. Stop hook reminds when verify is missing. Escape: `skip grill:` waiver or clearing the current slug.

### Q3. Scope of this round?

**A:** Findings 1–11. Defer 12 (behavior evals) and 13 (security/chore skills) to a later wayfinder.

### Q4. Projects already installed with the Cursor version?

**A:** Provide a migrate command: remove kit-installed `.cursor/` files using the old manifest (with backup), never touch project-owned `.cursor/` files, then set up the Claude version.

## Cited findings

Gathered 2026-12-04 by a `claude-code-guide` subagent from the official docs. Local CLI: Claude Code 2.1.336, `claude plugin validate` present.

| Finding | Source | Fact or inference |
|---------|--------|-------------------|
| Plugin = `.claude-plugin/plugin.json` (only `name` required) + root `skills/`, `agents/`, `hooks/hooks.json`. Commands are legacy; write skills. | code.claude.com/docs/en/plugins/manifest-reference.md, components.md | fact |
| `marketplace.json` needs `name`, `owner.name`, `plugins[{name, source}]`; `"."` = marketplace root. | plugins/marketplace-reference.md | fact (`"./"` unverified) |
| Plugin skills are namespaced: `/wf:feature`. Bare `/feature` is not documented. | skills.md "Plugin skill namespacing" | fact |
| A plugin-root `CLAUDE.md` is not loaded. Always-on text goes through a `SessionStart` hook `hookSpecificOutput.additionalContext` (≤10,000 chars). Matchers `startup`, `resume`, `clear`, `compact`. | hooks.md, plugins/components.md | fact |
| PreToolUse denies via exit 2 or `permissionDecision: "deny"`; deny holds even in bypass mode. Stop forces continuation via `{"decision":"block"}`. | hooks.md | fact |
| `${CLAUDE_PLUGIN_ROOT}` is substituted in hook commands and inside SKILL.md bodies; not set in Bash tool env. | plugins/manifest-reference.md "Where each variable resolves" | fact |
| `disable-model-invocation: true` stops Claude loading a skill itself; `user-invocable: false` hides it from `/` but Claude can still load it. | skills.md | fact; skill-to-skill chaining through a disabled skill is unverified |
| Plugin agents: `agents/<name>.md`, referenced as `wf:<name>`. | sub-agents.md | fact |
| Project can declare `extraKnownMarketplaces` + `enabledPlugins` in `.claude/settings.json`; each teammate still installs once. Third-party marketplaces do not auto-update by default. | plugins/install.md, settings.md | fact |
| `claude plugin validate <path>` lints plugin + marketplace; `claude --plugin-dir <path>` loads a plugin for one session. | plugins/create-marketplace.md, install.md | fact |

- **Recommendation:** ship one plugin named `wf` at the repo root, listed by a marketplace in the same repo. Router text via SessionStart hook. Gates via PreToolUse/Stop hooks. Orchestrator phase skills stay model-invocable so `/wf:feature` can chain them; only entry skills set `disable-model-invocation`.
- **Open unknowns:** bare slash names; `stop_hook_active` input key (handle defensively); whether teammates get an install prompt.

## Waiver

None.

## Decisions

| Decision | Alternatives rejected | Why |
|----------|----------------------|-----|
| Plugin distribution | copy script; both | Q1 |
| Hard-block hooks | warn; none | Q2 |
| Findings 1–11 now | all 13; 1–3 only | Q3 |
| Migrate command for Cursor installs | manual | Q4 |
