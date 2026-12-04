# Tickets: Claude-native workflow plugin (drop Cursor)

- **Slug:** `claude-native`
- **Plan:** `artifacts/plans/claude-native.md`
- **SPEC:** `artifacts/specs/claude-native.md`

## Graph overview

```text
T1 → T2
T1 → T3
T1 → T7
T3 → T4
T2 → T5
T2 → T6
T2 → T8
T3 → T8
T7 → T8
T4 → T9
T5 → T9
T6 → T9
T8 → T9
```

## Ready frontier

- T1

Single agent, one working tree: tickets run serially in graph order (T1, T2, T3, T4, T5, T6, T7, T8, T9). No worktrees.

---

### T1 — Repo loads as plugin `wf`; Cursor files gone

- **Kind:** contract
- **AC:** FR1, FR2 (layout part), FR3 (files exist)
- **Goal:** Claude Code loads the repo as a plugin and every former command is a skill.
- **Done when:** Given the repo, when `claude plugin validate .` runs, then it passes, and `.cursor/`, `.claude/skills`, `.claude/commands`, `install-to-project.sh`, `link-claude.sh` are gone.
- **Test first:** `claude plugin validate .` fails today (no manifest).
- **Files:** `.claude-plugin/*`, `skills/**`, `.cursor/**`, `.claude/**`, `scripts/install-to-project.sh`, `scripts/link-claude.sh`
- **Verify:** `claude plugin validate .` → "Validation passed"
- **Blocked by:** —
- **Blocks:** T2, T3, T7
- **Parallel?** no
- **Status:** done
- **Notes:** record whether `"."` or `"./"` was accepted

### T2 — Invocation policy + Claude wording

- **Kind:** contract
- **AC:** FR3, FR4, FR12
- **Goal:** `/wf:feature` can chain every phase skill; nothing says Cursor.
- **Done when:** Given entry, phase, primitive lists in the plan, when frontmatter is read, then each skill matches its class, and `grep -rni cursor skills templates` hits only `skills/migrate`.
- **Test first:** the grep above returns many hits today.
- **Files:** `skills/*/SKILL.md`, `templates/*.md`, `hooks/router.md` (draft)
- **Verify:** grep + frontmatter scan script
- **Blocked by:** T1
- **Blocks:** T5, T6, T8
- **Parallel?** no
- **Status:** done
- **Notes:** none

### T3 — Hooks with tests

- **Kind:** behavior
- **AC:** FR6, FR7, FR8, FR9, NFR1, NFR2, NFR3, NFR5
- **Goal:** Gates are enforced by Claude Code, not by prose.
- **Done when:** Given fixture stdin JSON for each case in SPEC Failure modes and FR7–FR9, when `wf_hook.py` runs, then allow/deny/block and message text match.
- **Test first:** `tests/hooks/test_wf_hook.py` written and run red before `hooks/wf_hook.py` exists.
- **Files:** `hooks/hooks.json`, `hooks/wf_hook.py`, `hooks/router.md`, `tests/hooks/**`, `templates/BUG.md` (fixed `## Root cause` heading the gate reads)
- **Verify:** `python3 -m unittest discover -s tests/hooks -v` exit 0
- **Blocked by:** T1
- **Blocks:** T4, T8
- **Parallel?** no
- **Status:** done
- **Notes:** fail open on internal error

### T4 — Current task + `/wf:status`

- **Kind:** behavior
- **AC:** FR5
- **Goal:** A new session knows the slug and next action without the user restating it.
- **Done when:** Given `artifacts/.wf/current` = slug with a run log, when SessionStart fires, then context has the phase table; `/wf:status` skill documents show/switch/done.
- **Test first:** hook test for status injection (red until T3 code reads run log).
- **Files:** `skills/status/SKILL.md`, `skills/{feature,greenfield,bug,handoff}/SKILL.md`
- **Verify:** hook tests
- **Blocked by:** T3
- **Blocks:** T9
- **Parallel?** no
- **Status:** done
- **Notes:** none

### T5 — Review agents + AskUserQuestion grilling

- **Kind:** behavior
- **AC:** FR10, FR11
- **Goal:** Dual review runs two independent reviewers; grilling costs fewer turns.
- **Done when:** Given the plugin, when validated, then `wf:standards-reviewer` and `wf:spec-reviewer` load and `dual-review`/`grilling` reference them / AskUserQuestion.
- **Test first:** validate shows no agents today.
- **Files:** `agents/*.md`, `skills/{dual-review,grilling,discover,grill-me}/SKILL.md`
- **Verify:** `claude plugin validate .`
- **Blocked by:** T2
- **Blocks:** T9
- **Parallel?** no
- **Status:** done
- **Notes:** none

### T6 — `/wf:setup` seeds a project

- **Kind:** behavior
- **AC:** Happy path 1–2
- **Goal:** One command turns an app repo into a gated workflow repo.
- **Done when:** Given an empty git repo, when `/wf:setup` runs, then dirs, GLOSSARY, issue tracker, gitignore block exist and existing files are untouched.
- **Test first:** manual smoke checklist in verify.
- **Files:** `skills/setup/SKILL.md`, `templates/{GLOSSARY,ISSUE-TRACKER}.md`, `templates/project-settings.json`, `scripts/setup-project.sh` + `tests/setup/test_setup.sh` (added after the live smoke showed a prose-only setup gated itself)
- **Verify:** live smoke in T9
- **Blocked by:** T2
- **Blocks:** T9
- **Parallel?** no
- **Status:** done
- **Notes:** none

### T7 — Migrate from Cursor install

- **Kind:** migration
- **AC:** FR13, NFR3
- **Goal:** Old installs move to the plugin without losing project files.
- **Done when:** Given a scratch repo installed with kit `337b232` plus one edited kit file and one foreign rule, when migrate runs, then kit files are removed and backed up, edited + foreign files remain and are listed.
- **Test first:** `tests/migrate/test_migrate.sh` red before the script exists.
- **Files:** `scripts/migrate-from-cursor.sh`, `scripts/legacy-kit-hashes.txt`, `scripts/gen-legacy-hashes.sh` (generator for the hash list), `skills/migrate/SKILL.md`, `tests/migrate/test_migrate.sh`
- **Verify:** `bash tests/migrate/test_migrate.sh` exit 0
- **Blocked by:** T1
- **Blocks:** T8
- **Parallel?** no
- **Status:** done
- **Notes:** reversible via backup dir

### T8 — check-kit + CI

- **Kind:** chore
- **AC:** FR4, FR14
- **Goal:** Drift fails fast locally and in CI.
- **Done when:** Given the tree, when `check-kit.sh` runs, then exit 0; when one SKILL.md name is broken, then exit 1.
- **Test first:** break-a-frontmatter check run red.
- **Files:** `scripts/check-kit.sh`, `.github/workflows/check.yml`
- **Verify:** `bash scripts/check-kit.sh` exit 0
- **Blocked by:** T2, T3, T7
- **Blocks:** T9
- **Parallel?** no
- **Status:** done
- **Notes:** CI status will be "local pre-check only" until a run exists

### T9 — Docs, glossary, audit trail, live smoke

- **Kind:** chore
- **AC:** FR2, FR15, FR16
- **Goal:** A teammate can install and use `/wf:` from the README alone; the kit's own trail is honest.
- **Done when:** Given README, when followed in a scratch repo with `claude --plugin-dir`, then `/wf:status` works and a premature edit is denied.
- **Test first:** smoke run before docs are final.
- **Files:** `README.md`, `examples/cv-intro-site.md`, `CLAUDE.md` → `.claude/CLAUDE.md` (plugin validate warns that a root CLAUDE.md is not loaded for plugins), `AGENTS.md` (removed), `GLOSSARY.md`, `LICENSE` (holder name), `artifacts/reviews/delivery-gates-run-log.md`
- **Verify:** live smoke recorded in `artifacts/reviews/claude-native-verify.md`
- **Blocked by:** T4, T5, T6, T8
- **Blocks:** —
- **Parallel?** no
- **Status:** done
- **Notes:** none
