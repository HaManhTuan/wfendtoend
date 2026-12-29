# Verify: gate and lint read the same artifacts by different rules

- **Slug:** `artifact-reader`
- **SHA:** `fcd61e5fb4f49968edfeb131be2319308e69956f` + uncommitted working tree
- **Tree:** main checkout
- **Status:** pass
- **Environment:** macOS, Python 3.14.5

## Release tree (2.1.0)

Checked 2026-12-29T16:04:22+07:00 on `5c85c373da1a045dce2387548f5154eb1064c3e6` plus the version bump in `.claude-plugin/plugin.json`. The only change outside `artifacts/` since the merge of PR #3 is that version line. Every step of `scripts/check-kit.sh` was run as a separate parallel command, exit 0: plugin validate, structure, 81 hook, 8 artifact reader, 29 lint and 2 structure-check tests, template and example lint, migrate, setup, `bash -n`. shellcheck was skipped (not installed).

The sections below record the original verification of the change itself.

## Commands

`scripts/check-kit.sh` once as a whole, and its steps as separate parallel commands.

| Command | Exit | Excerpt |
|---------|------|---------|
| `bash scripts/check-kit.sh` | 0 | `check-kit: ok` |
| plugin validate | 0 | `Validation passed` |
| `python3 scripts/check_structure.py .` | 0 | `ok    structure: 46 skills` |
| `python3 -m unittest discover -s tests/hooks`, split by test class into three runs | 0 | 81 tests |
| the same for `tests/artifacts`, `tests/lint`, `tests/kit` | 0 | 8, 29 and 2 tests |
| `python3 scripts/spec_lint.py --check-templates templates` | 0 | no output |
| `python3 scripts/spec_lint.py team-invites --artifacts templates/examples` | 0 | `spec-lint: ok` |
| `bash tests/migrate/test_migrate.sh`, `bash tests/setup/test_setup.sh`, `bash -n` on every script | 0 | `ok` |
| one-off comparison of the linter at `fcd61e5` with the working tree (script not kept in the repo) | 0 | hash equal on 56 files; findings identical on 150 of 150 randomly damaged examples |

## Not run

| Check | Why |
|-------|-----|
| shellcheck | not installed here; `check-kit.sh` gained one line, checked with `bash -n` |
| A live session with the changed plugin | this session ran the installed 2.0.1 |

## Browser smoke

skipped — no UI

## Acceptance evidence

| AC / Done when | Evidence | Result |
|----------------|----------|--------|
| Bulleted or numbered placeholders and multi-line comments are not a root cause | `test_root_cause_needs_real_text`: failed before the fix, passes after | pass |
| Raw templates read as unfilled, the worked example as filled | `RawTemplates`, `WorkedExample` | pass |
| Reviewer agents return the columns the gate parses | `ReviewerAgents` | pass |
| The plugin reports version 2.1.0 and still validates | `plugin.json` read back; plugin validate exit 0 | pass |
| Lint findings and content hashes are unchanged | comparison above | pass |

## Sensitive surface

none

## CI

PR #3 merge on `main` (`5c85c37`): green, https://github.com/HaManhTuan/wfendtoend/actions/runs/52486909469. The release branch is not pushed yet: local pre-check only.

## Integration verify

n/a — single tree
