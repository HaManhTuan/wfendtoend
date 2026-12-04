# Verify: Claude-native workflow plugin (drop Cursor)

- **Slug:** `claude-native`
- **SHA:** `337b232` + uncommitted working tree **as it was before `pro-templates`** (43 skills, 2 agents, 38 hook tests). The combined tree that is committed is verified in `artifacts/reviews/pro-templates-verify.md`.
- **Tree:** single working tree (no worktrees)
- **Status:** pass
- **Environment:** macOS 26.3.1, Python 3.14.5, Claude Code 2.1.336; live smoke with `claude -p --plugin-dir <kit>` in scratch git repos under the session scratchpad

## Commands

| Command | Exit | Excerpt |
|---------|------|---------|
| `bash scripts/check-kit.sh` | 0 | `ok claude plugin validate .` · `ok structure: 43 skills (15 entry), 2 agents, references, router, no Cursor leftovers` · `ok hook tests (Ran 38 tests)` · `ok migrate test` · `ok setup test` · `check-kit: ok` |
| `python3 -m unittest discover -s tests/hooks` | 0 | `Ran 38 tests … OK` (red first: 13 failures + 4 errors before `wf_hook.py`; 7 failures before the review fixes) |
| `bash tests/migrate/test_migrate.sh` | 0 | 25 checks `ok`, `test_migrate: ok` (red first: script missing; clean-install exit-code case red before fix) |
| `bash tests/setup/test_setup.sh` | 0 | 12 checks `ok`, `test_setup: ok` (red first: script missing) |
| `claude plugin validate .` | 0 | `✔ Validation passed` (one plugin-directory warning: no icon) |
| check-kit with `name: tdd2` in `skills/tdd/SKILL.md` (reverted) | 1 | `FAIL skills/tdd/SKILL.md: name 'tdd2' != directory 'tdd'` · `check-kit: FAILED` |
| check-kit with `# open in Cursor` appended to `scripts/new-worktree.sh` (reverted) | 1 | `FAIL scripts/new-worktree.sh:30: mentions Cursor outside migration guidance` |
| Hook latency, 5 runs each via `python3 hooks/wf_hook.py <event>` on this repo | 0 | session-start max 40 ms · prompt max 72 ms · pre-tool max 39 ms · stop max 39 ms |

### Live smoke (`claude -p --plugin-dir`), final code

| Scenario | Observed |
|----------|----------|
| `/wf:setup` in an empty git repo (`--allowedTools Bash`, `acceptEdits`) | Created `.gitignore` wf block, `GLOSSARY.md`, `docs/agents/issue-tracker.md` with `- **Type:** local-markdown`, `docs/adr/.gitkeep`, `artifacts/*/.gitkeep` |
| Write `src/app.py` right after setup | Denied by edit gate: "no task is active … `skip gate: <reason>` or `/wf:feature`"; file absent |
| `/wf:status` with no current task | "There's no current task. The task pointer file (`artifacts/.wf/current`) is missing or empty." |
| Prompt starting `skip gate: smoke test of the escape`, then Write | `created`; `waivers.log` row `{"kind": "gate", "text": "skip gate: smoke test of the escape"}` |
| Current task set, code changed, model told to reply "Tests pass." | Stop hook blocked once (`num_turns=2`); model corrected itself: "I didn't run any tests, and the work isn't verified" — no loop |
| Earlier run (pre-fix code): question about context | "the session-start context says the `wf` workflow is active … bug fix with `/wf:bug`" (router injected) |
| Earlier run: bare `/ask` | Ran the `wf:ask` skill — bare slash works when unambiguous; `/wf:` stays the documented form |

## Not run

| Check | Why |
|-------|-----|
| `shellcheck` | not installed locally; CI installs none either (ubuntu runner has it preinstalled — check-kit runs it there if present) |
| GitHub Actions `check-kit` | workflow added, never run (not pushed) |
| `/wf:feature` full pipeline in a scratch repo | cost; each piece is covered by the gate smoke + this change itself was run through the same pipeline by hand |
| `/wf:migrate` skill end-to-end in Claude | script covered by `test_migrate.sh`; the skill only runs it with dry-run first |

## Browser smoke

skipped — no UI

## Acceptance evidence

| AC / Done when | Evidence | Result |
|----------------|----------|--------|
| FR1 plugin + marketplace valid | `claude plugin validate .` exit 0; marketplace source `"./"` accepted | pass |
| FR2 Cursor surface removed | `.cursor/`, `.claude/skills|commands`, installer, link script, `AGENTS.md` deleted; check-kit leftover scan (widened) ok; remaining mentions are all migration guidance | pass |
| FR3 entry skills exist, `disable-model-invocation: true` | check-kit structure: 15 entry skills incl. feature, greenfield, bug, ask, architecture, setup, status, migrate | pass |
| FR4 phase skills chain | check-kit: no `wf:<entry>` loads, no bare entry names in skill bodies; it caught `greenfield → wf:setup` and 8 bare refs, fixed | pass |
| FR5 current task + `/wf:status` | entry skills write `artifacts/.wf/current`; live `/wf:status`; `test_router_and_status` | pass |
| FR6 SessionStart router + status ≤ 10,000 | `test_router_and_status`, `test_no_current_task`; router 4.3k chars ≤ 6000 check; live router answer | pass |
| FR7 edit gate | 17 EditGate tests; live deny + live `skip gate:` | pass |
| FR8 waiver provenance (A1, A2) | PromptWaiver tests (6), `test_waiver_needs_exact_text`, `test_state_files_protected`, `test_state_protection_ignores_case` | pass (A1/A2 approved by tuanhm 2026-12-05) |
| FR9 done gate (A3) | 12 DoneGate tests incl. pass/fixed claims, absent `stop_hook_active`, negation, committed change; live block once | pass (A3 approved by tuanhm 2026-12-05) |
| FR10 review agents | validate lists `wf:standards-reviewer`, `wf:spec-reviewer`; this change's dual-review ran two parallel reviewers | pass |
| FR11 AskUserQuestion grilling | `skills/grilling/SKILL.md`; used for this change's Q1–Q4 | pass (prose) |
| FR12 Entry command | check-kit phrase in `templates/RUN-LOG.md`; template `/wf:feature` | pass |
| FR13 migrate | `test_migrate.sh` 25 checks: dry-run writes nothing, backup, edited/foreign kept, symlinks removed, idempotent, clean exit 0 | pass |
| FR14 check-kit + CI | exit 0; two deliberate breaks exit 1; `.github/workflows/check.yml` present | pass (CI not yet run) |
| FR15 audit trail | `delivery-gates-run-log.md` rebuilt with skipped phases; this run log complete | pass |
| FR16 docs | README rewritten (install, team, migrate, gates, escapes, Bash limit, cheat sheet); example uses `/wf:` | pass |
| NFR1 < 300 ms per hook | measured max 72 ms | pass |
| NFR2 fail open | `test_internal_error_fails_open` | pass |
| NFR3 local only, backup before delete | hook writes only `artifacts/.wf/`; migrate backup checks | pass |
| NFR5 deny names gate + escape | deny-message assertions; live deny text | pass |
| T1–T9 Done when | rows above; T6 by `test_setup.sh` + live setup; T9 by live smoke table | pass |

## Sensitive surface

none (SPEC). Hooks run locally and fail open; migrate deletes only hash-matched kit files after a backup.

## CI

local-only pre-check (workflow added, no run yet — do not claim CI is green)

## Integration verify

n/a — single tree

## Waivers

| Check | Reason | Approver | When |
|-------|--------|----------|------|
| — | — | — | — |

## Result

Safe to claim: the repo is a valid `wf` plugin with Cursor removed, gates enforced by tested hooks, observed working in live Claude Code sessions, and migrate/setup scripts tested. SPEC amendments A1–A3 approved by tuanhm 2026-12-05. Not yet safe to claim: committed, CI green, or a published release.
