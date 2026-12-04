# PLAN: Claude-native workflow plugin (drop Cursor)

- **Slug:** `claude-native`
- **SPEC:** `artifacts/specs/claude-native.md`
- **Status:** approved
- **Owner:** tuanhm

## Task / scope

Turn the repo into Claude Code plugin `wf` (marketplace `wfendtoend`), remove the Cursor surface, and enforce the iron laws with hooks. The SPEC's In scope / Out of scope bound this plan (findings 1–11).

## Current state

- 36 skills in `.cursor/skills/`, 11 commands in `.cursor/commands/`, 9 always-on rules in `.cursor/rules/`; `.claude/skills|commands` are symlinks into `.cursor/`.
- `CLAUDE.md` imports `AGENTS.md` + rules. `scripts/install-to-project.sh` + `link-claude.sh` install into projects. `scripts/check-kit.sh` greps phrases.
- Templates in `templates/` stay; their content is kept, only "Cursor command" wording changes.
- Skill bodies are kept; they are moved, not rewritten, except where they name Cursor, slashes, or template paths.

## Requirements traceability

| Requirement / AC | Plan step | Ticket |
|------------------|-----------|--------|
| FR1 | S1 | T1 |
| FR2 | S1, S9 | T1, T9 |
| FR3 | S1, S2 | T1, T2 |
| FR4 | S2, S8 | T2, T8 |
| FR5 | S4 | T4 |
| FR6 | S3 | T3 |
| FR7 | S3 | T3 |
| FR8 | S3 | T3 |
| FR9 | S3 | T3 |
| FR10 | S5 | T5 |
| FR11 | S5 | T5 |
| FR12 | S2 | T2 |
| FR13 | S7 | T7 |
| FR14 | S8 | T8 |
| FR15 | S9 | T9 |
| FR16 | S9 | T9 |
| NFR1, NFR2, NFR5 | S3 | T3 |
| NFR3 | S3, S7 | T3, T7 |

## Seams

| Seam | Module | Hidden behind it |
|------|--------|------------------|
| Hook CLI `wf_hook.py <event>` (stdin JSON → stdout JSON / exit code) | `hooks/wf_hook.py` | gate rules, state file format, transcript parsing |
| State dir `artifacts/.wf/` (`current`, `waivers.log`) | written by skills (current) and hook (waivers) | skills never read waivers; hook never writes `current` |
| Router text | `hooks/router.md` | the full skill catalog stays in skills; router ≤ 6,000 chars |
| Migrate CLI `scripts/migrate-from-cursor.sh <project> [--dry-run]` | `scripts/` + `scripts/legacy-kit-hashes.txt` | how kit ownership is decided |

## Order constraints

Layout (S1) before everything. Frontmatter policy (S2) before check-kit (S8). Hooks (S3) before status skill (S4) because status reads the same state convention. Docs (S9) last so they describe what exists.

## Plan steps

- [x] **S1** — Make the repo a valid plugin and remove Cursor files
  - **Kind:** contract
  - **Depends on:** —
  - **Files:** `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `skills/**` (git mv from `.cursor/skills/**`), rename `ask-workflow→ask`, `improve-architecture→architecture`, `setup-project→setup`; new `skills/{feature,greenfield,bug}/SKILL.md` from `.cursor/commands/*`; delete `.cursor/`, `.claude/skills`, `.claude/commands`, `scripts/install-to-project.sh`, `scripts/link-claude.sh`
  - **Change:** Claude Code can load the repo with `--plugin-dir .`; every former command is a skill
  - **Run:** `claude plugin validate .` and `claude plugin validate . --json`
  - **Expected:** "Validation passed" (warnings recorded); if `"."` source fails, use `"./"` and record which worked
  - **Done when:** FR1 passes and `find . -path ./.git -prune -o -name '*.mdc' -print` is empty

- [x] **S2** — Invocation policy and Claude wording in every skill/template
  - **Kind:** contract
  - **Depends on:** S1
  - **Files:** `skills/*/SKILL.md`, `templates/RUN-LOG.md`, `templates/HANDOFF.md`
  - **Change:** entry skills (`feature, greenfield, bug, ask, architecture, setup, status, migrate, handoff, prototype, teach, triage, wayfinder, release, retro`) have `disable-model-invocation: true`; phase skills (`discover, grill-me, to-spec, lock-scope, write-plan, to-tickets, implement, implement-spec, parallel-worktrees, ship, evidence-research, to-questionnaire, wizard, wait-what, writing-for-agents`) are model-invocable; primitives (`run-log, grilling, domain-modeling, codebase-design, risk-assess, tdd, tidy-refactor, diagnose, research, dual-review, verify, pr, publish-tickets`) set `user-invocable: false`. Template paths become `${CLAUDE_PLUGIN_ROOT}/templates/X.md`. "Cursor command" → "Entry command"; slashes → `/wf:<name>`. Always-on rule content folded into `hooks/router.md` and the skills that own it.
  - **Run:** `bash scripts/check-kit.sh` (after S8) — interim: `grep -rni cursor skills templates`
  - **Expected:** no Cursor mentions outside `skills/migrate`
  - **Done when:** FR3, FR4, FR12 hold

- [x] **S3** — Hooks: router + status injection, edit gate, waiver provenance, done-claim gate (test first)
  - **Kind:** behavior
  - **Depends on:** S1
  - **Files:** `hooks/hooks.json`, `hooks/wf_hook.py`, `hooks/router.md`, `tests/hooks/test_wf_hook.py`, `tests/hooks/fixtures/`
  - **Change:** SessionStart(startup|resume|clear|compact) injects router + phase table; UserPromptSubmit logs `skip grill:`/`skip gate:`; PreToolUse(Edit|Write|MultiEdit|NotebookEdit) applies FR7/FR8; Stop applies FR9 once. Inert when `<git root>/artifacts/` is missing. Internal errors fail open with stderr.
  - **Run:** `python3 -m unittest discover -s tests/hooks -v`
  - **Expected:** exit 0; tests written and seen failing before `wf_hook.py` exists
  - **Done when:** every FR7–FR9 row and NFR1/2/5 has a test

- [x] **S4** — Current task + `/wf:status`
  - **Kind:** behavior
  - **Depends on:** S3
  - **Files:** `skills/status/SKILL.md`, `skills/{feature,greenfield,bug}/SKILL.md`, `skills/handoff/SKILL.md`
  - **Change:** entry skills write `artifacts/.wf/current`; status prints slug, phase table, next action, latest handoff; `status done` clears; `status <slug>` switches
  - **Run:** hook test that SessionStart output contains the run-log table for the current slug
  - **Expected:** exit 0
  - **Done when:** FR5 holds

- [x] **S5** — Review agents and AskUserQuestion grilling
  - **Kind:** behavior
  - **Depends on:** S2
  - **Files:** `agents/standards-reviewer.md`, `agents/spec-reviewer.md`, `skills/dual-review/SKILL.md`, `skills/grilling/SKILL.md`, `skills/discover/SKILL.md`, `skills/grill-me/SKILL.md`
  - **Change:** dual-review spawns `wf:standards-reviewer` and `wf:spec-reviewer` in one message; grilling batches ≤4 independent questions via AskUserQuestion with a recommended option
  - **Run:** `claude plugin validate .`
  - **Expected:** agents listed, no errors
  - **Done when:** FR10, FR11 hold

- [x] **S6** — `/wf:setup` seeds a project
  - **Kind:** behavior
  - **Depends on:** S2
  - **Files:** `skills/setup/SKILL.md`, `templates/GLOSSARY.md`, `templates/ISSUE-TRACKER.md`, `templates/project-settings.json`
  - **Change:** setup creates `artifacts/{research,specs,plans,tickets,reviews,handoffs,teach}/`, `docs/adr/`, copies GLOSSARY and issue-tracker seeds if absent, appends gitignore block if absent, offers project `.claude/settings.json` with `extraKnownMarketplaces` + `enabledPlugins`
  - **Run:** manual in the live smoke (S9)
  - **Expected:** files created, existing files untouched
  - **Done when:** Happy path steps 1–2 work

- [x] **S7** — Migrate from Cursor install (test first)
  - **Kind:** migration
  - **Depends on:** S1
  - **Files:** `scripts/migrate-from-cursor.sh`, `scripts/legacy-kit-hashes.txt` (generated from every committed version of `.cursor/**`, `AGENTS.md`, `CLAUDE.md`, `templates/**` in git history), `skills/migrate/SKILL.md`, `tests/migrate/test_migrate.sh`
  - **Change:** dry-run lists remove/keep; real run backs up to `.wfendtoend-backup/<ts>/` then removes hash-matched kit files, kit symlinks in `.claude/`, empty kit dirs; keeps edited and foreign files; prints next steps (`/plugin install`, `/wf:setup`)
  - **Run:** `bash tests/migrate/test_migrate.sh` (installs commit `337b232` kit into a scratch repo with an edited file and a foreign rule, then migrates)
  - **Expected:** exit 0; edited + foreign files survive; backup holds every removed file
  - **Done when:** FR13 holds

- [x] **S8** — check-kit rewrite + CI
  - **Kind:** chore
  - **Depends on:** S2, S3, S7
  - **Files:** `scripts/check-kit.sh`, `.github/workflows/check.yml`
  - **Change:** checks plugin validate (when `claude` on PATH, else warn locally / required in CI), frontmatter name = dir + description, FR4 chaining (skills named as "run/load `x`" by entry skills are model-invocable), `${CLAUDE_PLUGIN_ROOT}/templates/*` refs resolve, no Cursor leftovers, hook + migrate tests, shellcheck if present
  - **Run:** `bash scripts/check-kit.sh; echo $?`
  - **Expected:** `check-kit: ok`, exit 0; deliberately breaking a frontmatter makes it exit 1
  - **Done when:** FR14 holds

- [x] **S9** — Docs, glossary, audit trail, live smoke
  - **Kind:** chore
  - **Depends on:** S1–S8
  - **Files:** `README.md`, `examples/cv-intro-site.md`, `CLAUDE.md`, `AGENTS.md` (removed; router lives in `hooks/router.md`), `GLOSSARY.md`, `ATTRIBUTION.md`, `artifacts/reviews/delivery-gates-run-log.md`
  - **Change:** README (Vietnamese) for plugin install, `/wf:` cheat sheet, gates + escapes, migrate, known limit (Bash redirection). Glossary adds Current task, Gate hook, Gate waiver. CLAUDE.md becomes kit-dev notes (`claude --plugin-dir .`). delivery-gates status table updated with skipped phases.
  - **Run:** `claude --plugin-dir . -p "/wf:status"` and a scripted denied edit in a scratch project
  - **Expected:** status printed; edit denied with the gate message
  - **Done when:** FR15, FR16 hold and the live smoke is recorded in verify

## Won't do / Later

- Behavior evals with `claude -p` (finding 12) — pull in after first teammate uses the plugin.
- Security-review and chore skills (finding 13).
- Guarding shell writes through Bash.
- Version tag / marketplace publish (`/wf:release`).

## Risks

| Risk | Likelihood | Impact | Mitigation | Owner | Plan step |
|------|------------|--------|------------|-------|-----------|
| Edit gate denies legitimate edits (false positive) and blocks work | M | H | `skip gate:` escape; inert without `artifacts/`; allow-list `artifacts/`, `docs/adr/`, `GLOSSARY.md`, paths outside the project; tests per case | Claude | S3 |
| Hook bug crashes and blocks every edit | L | H | Top-level try/except → fail open + stderr; test with corrupt state | Claude | S3 |
| Agent forges a waiver to pass the gate | M | M | Waiver counts only when hook logged the user's prompt; `artifacts/.wf/` write-protected for Edit/Write. Bash redirection remains a documented gap | Claude | S3 |
| Stop hook loops or nags mid-task | M | M | Block only on done-claim words + missing/stale verify; respect `stop_hook_active` | Claude | S3 |
| Migrate deletes a file the project owns | L | H | Hash match against every historical kit version only; dry-run first; backup before delete; test with edited + foreign file | Claude | S7 |
| Marketplace `source: "."` rejected | M | L | Validate in S1, fall back to `"./"` | Claude | S1 |
| Slash rename breaks muscle memory / old docs | H | L | README cheat sheet; SessionStart router lists `/wf:` names | Claude | S9 |
| python3 missing on a teammate machine | L | M | Hook command checks; fail open with a warning that gates are off | Claude | S3 |
| Rollback | L | M | `git revert` the merge; users stay on plugin version `1.x`/old install until they update | tuanhm | waiver not needed |

- **Sensitive surface:** none (local hooks + file deletion in migrate, mitigated above)

## Open questions

| Question | Blocks execute? | Owner |
|----------|-----------------|-------|
| Bare `/feature` works for plugin skills? | no — observed in S9 smoke | Claude |

## Approval

- **Approved by:** tuanhm
- **Date:** 2026-12-04
