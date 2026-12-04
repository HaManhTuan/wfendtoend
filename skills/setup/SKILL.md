---
name: setup
description: >-
  One-time setup of the wf workflow in an app repo: artifacts folders, GLOSSARY, issue-tracker notes,
  .gitignore lines, optional team settings. Use once per repository before the first /wf:feature.
disable-model-invocation: true
---

# /wf:setup

Seed project files from `${CLAUDE_PLUGIN_ROOT}/templates/`. Never overwrite an existing file; report what was kept.

## Steps

1. Confirm the repo root (`git rev-parse --show-toplevel`) and that Python 3 runs (`python3 --version`, else `python --version`). The gate hooks are Python: without it they fail silently and nothing is gated — tell the user to install Python 3 first.
2. Ask with one AskUserQuestion (skip any the user already answered in the prompt):
   - Issue tracker: local markdown / GitHub / GitLab / other.
   - Team install: add the marketplace + `enabledPlugins` keys to `.claude/settings.json` so teammates are offered the plugin?
   - FE / UI app? If yes, mention the optional skills in the README (`frontend-design`, browser smoke). Do not install them.
3. Run the seeding script — it never overwrites a file, and creates `artifacts/` last because the gate hooks switch on when `artifacts/` exists:

   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/scripts/setup-project.sh" "<repo-root>" --tracker <local-markdown|github|gitlab|other> [--team]
   ```

   Exit 2 means the repo still has the Cursor install: tell the user to run `/wf:migrate` first.
4. Show the script output. If the user named 3–5 project terms, add them under **Project-specific terms** in `GLOSSARY.md` (allowed by the gate).
5. Tell the user what now happens: `/wf:feature` grills before code, the edit gate blocks code until the SPEC is approved, `/wf:status` shows where work stands.

## Done when

`artifacts/` exists (that turns the hooks on), `.gitignore` has the block, and the user knows the next slash.
