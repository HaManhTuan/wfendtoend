---
name: migrate
description: >-
  Move a project from the old Cursor install of this kit (.cursor/ rules, skills, commands,
  AGENTS.md, .claude symlinks) to the wf plugin. Dry-run first, backup always.
disable-model-invocation: true
---

# /wf:migrate

Removes only files whose content matches a released Cursor-era kit version. Edited kit files and files the kit never shipped stay, and are listed. `GLOSSARY.md`, `docs/agents/issue-tracker.md`, and `artifacts/` are project data and stay.

## Steps

1. Confirm the project root (`git rev-parse --show-toplevel`) and that `git status` is clean, or that the user accepts migrating a dirty tree.
2. Dry-run and show the full output to the user:

   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/scripts/migrate-from-cursor.sh" "<project-root>" --dry-run
   ```

3. Ask with AskUserQuestion: apply the migration? (Recommended: yes, once the remove list holds only kit files.)
4. On yes, run it without `--dry-run`. Show the summary and the backup path.
5. For every **keep** line under `.cursor/`: read the file and tell the user what it holds that the plugin does not (a team rule, an edited skill step). Offer to fold it into the project `CLAUDE.md` or a project skill under `.claude/skills/`; those edits are outside `artifacts/`, so the edit gate needs the user to type `skip gate: migrate harness` first. Do not delete kept files without the user's yes.
6. Seed what is still missing: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/setup-project.sh" "<project-root>"` (never overwrites a file; ask the tracker type first if `docs/agents/issue-tracker.md` is absent).
7. Suggest a commit of the removal (`wf:ship` rules apply: only if the user asks).

## Do not

- Delete `.wfendtoend-backup/` — the user removes it after checking.
- Touch `artifacts/`.
