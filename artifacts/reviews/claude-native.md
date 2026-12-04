# Review: Claude-native workflow plugin (drop Cursor)

- **Slug:** `claude-native`
- **Date:** `2026-12-05`
- **Base:** `337b232`
- **Head:** working tree (uncommitted)
- **Diff command:** `git diff HEAD` + untracked files
- **Reviewer:** two independent sub-agents in parallel — Standards (code only, no SPEC) and Spec (SPEC + tickets only); merged by the implementing agent

## Files read

| Path | Why |
|------|-----|
| `hooks/wf_hook.py`, `hooks/hooks.json` | Gate logic: deny/allow, waiver provenance, done gate |
| `scripts/migrate-from-cursor.sh`, `scripts/gen-legacy-hashes.sh` | Deletes files in user projects |
| `scripts/check-kit.sh`, `.github/workflows/check.yml` | Drift detection |
| `tests/hooks/*`, `tests/migrate/*` | Whether tests prove the FRs |
| `skills/*/SKILL.md`, `hooks/router.md` | Chaining rule FR4, wording FR2/FR12 |
| `artifacts/specs|tickets|plans/claude-native.md` | Spec axis |

## Axis A — Standards

All findings were reproduced by the reviewer in scratch repos before reporting. Status is after fixes.

| Finding | Severity | Location | If we skip it | Status |
|---------|----------|----------|---------------|--------|
| Waiver match was a two-way substring across all sessions: `**User text:** g` passed with any old waiver logged | should | `hooks/wf_hook.py` `waiver_typed` | Agent forges a waiver; gate defeated | fixed — exact normalized match; test `test_waiver_needs_exact_text` |
| State protection compared case-sensitively; `artifacts/.WF/waivers.log` allowed on APFS | should | `hooks/wf_hook.py` `pre_tool` | Agent forges `skip gate` row | fixed — `casefold()`; test `test_state_protection_ignores_case` |
| `skip gate:` matched inside a pasted deny message (`` `skip gate: <reason>` ``) and opened the gate | should | `hooks/wf_hook.py` `WAIVER_RE` | Pasting an error silently disables the gate | fixed — ignore after backtick, reject placeholder reasons; tests `test_pasted_deny_message_is_not_a_waiver`, `test_placeholder_reason_rejected` |
| Successful migration with nothing kept exited 1 | should | `scripts/migrate-from-cursor.sh` tail | CI / `&&` chains treat success as failure | fixed — explicit `if` + `exit 0`; clean-install case in `test_migrate.sh` |
| Negated sentences ("not finished yet") counted as done claims | nit | `CLAIM_RE` | Extra turn when the model is honest | fixed — negation in the same sentence skips; `test_negated_claim_does_not_block` |
| Done gate ignored code committed before the claim | nit | `stop()` | Commit-then-"Done" passes unverified | fixed — newest code commit after task start counts; `test_committed_change_without_verify_blocks` |
| `test_fast` 0.3 s wall clock flaky on CI | nit | tests | Spurious CI failure | fixed — 2 s gate in tests; real latency measured in verify (~40 ms) |
| `new-worktree.sh` told users to open Cursor; leftover scan skipped `scripts/` | nit | `scripts/new-worktree.sh` | Wrong instruction | fixed — wording + scan widened to scripts, hooks, tests, README, examples, LICENSE, .github, GLOSSARY |

## Axis B — Spec

| Finding | Severity | Requirement | Covered? | Status |
|---------|----------|-------------|----------|--------|
| Waiver forgeable (same as Axis A row 1) | should | FR8 | partial | fixed |
| Cursor text left in `new-worktree.sh`, `LICENSE`; check-kit scan too narrow | should | FR2, FR14 | partial | fixed (`LICENSE` holder → "wfendtoend contributors") |
| `wayfinder` (entry) told Claude to use `prototype` (entry); bare entry names in `discover`, `write-plan`, `ship`, `implement`, `implement-spec`, `dual-review` | should | FR4 | partial | fixed — `/wf:<name>` for the user, `wf:<name>` for loadable skills; check-kit now flags bare entry names |
| T6/T9 marked done without the verify file their Done-when names | should | T6, T9 | missing evidence | addressed by `artifacts/reviews/claude-native-verify.md` |
| `.wf/current` is writable, but FR8 text says all of `artifacts/.wf/` is denied | should | FR8 | drift | Amendment A1 in SPEC, approved by tuanhm 2026-12-05 |
| "Tests pass." / "Fixed …" not caught; absent `stop_hook_active` untested | should | FR9 | partial | fixed — `pass(es|ed|ing)`; `test_pass_and_fixed_claims` omits the key |
| `parallel-worktrees` pointed at bare `scripts/new-worktree.sh` | nit | FR14 | — | fixed — `${CLAUDE_PLUGIN_ROOT}/scripts/…`; check-kit flags bare `scripts/*.sh` |
| `RUN-LOG.md` template still said `/feature` | nit | FR12 | — | fixed |
| NFR1 timed only for pre-tool | nit | NFR1 | partial | fixed — session-start and stop timed in tests; all four measured in verify |
| BUG.md, gen-legacy-hashes.sh, `.claude/CLAUDE.md` not in any ticket's Files | nit | traceability | — | noted in tickets |

Found during live smoke, not by a reviewer:

| Finding | Severity | Requirement | Status |
|---------|----------|-------------|--------|
| `/wf:setup` created `artifacts/` first, so its own gate blocked writing `.gitignore`, `docs/agents/issue-tracker.md`; the model also rewrote the tracker template loosely | blocker for T6 | Happy path 1–2 | fixed — deterministic `scripts/setup-project.sh` (artifacts last, never overwrites, refuses Cursor installs) + `tests/setup/test_setup.sh` (12 checks) |

- **Out of scope creep:** no. `scripts/setup-project.sh` implements the existing setup happy path (T6); no evals, no new security/chore skills, no Bash-redirect guard, no release.
- **Done-when with no check:** none after fixes.

## Sensitive surface

none in the product sense (SPEC). Local hooks and migrate deletion are covered by NFR2/NFR3 tests; see verify.
