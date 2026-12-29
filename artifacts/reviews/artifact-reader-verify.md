# Verify: gate and lint read the same artifacts by different rules

- **Slug:** `artifact-reader`
- **SHA:** `fcd61e5fb4f49968edfeb131be2319308e69956f` + uncommitted working tree
- **Tree:** main checkout
- **Status:** pass
- **Environment:** macOS, Python 3.14.5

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
| Lint findings and content hashes are unchanged | comparison above | pass |

## Sensitive surface

none

## CI

local-only pre-check

## Integration verify

n/a — single tree
