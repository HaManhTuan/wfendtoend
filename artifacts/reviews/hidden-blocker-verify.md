# Verify: the edit gate misses an open blocker

- **Slug:** `hidden-blocker`
- **SHA:** `fcd61e5fb4f49968edfeb131be2319308e69956f` + uncommitted working tree
- **Tree:** main checkout
- **Status:** pass
- **Environment:** macOS, Python 3.14.5

## Commands

The steps of `scripts/check-kit.sh`, run as separate parallel commands instead of through the script.

| Command | Exit | Excerpt |
|---------|------|---------|
| plugin validate | 0 | `Validation passed` |
| `python3 scripts/check_structure.py .` | 0 | `ok    structure: 46 skills` |
| `python3 -m unittest discover -s tests/hooks`, split by test class into three runs | 0 | 78 tests |
| `python3 -m unittest discover -s tests/kit` | 0 | 2 tests |
| `python3 -m unittest discover -s tests/lint` | 0 | 29 tests |
| `python3 scripts/spec_lint.py --check-templates templates` | 0 | no output |
| `python3 scripts/spec_lint.py team-invites --artifacts templates/examples` | 0 | `spec-lint: ok` |
| `bash tests/migrate/test_migrate.sh`, `bash tests/setup/test_setup.sh`, `bash -n` on every script | 0 | `ok` |

## Not run

| Check | Why |
|-------|-----|
| shellcheck | not installed here; no shell script changed |
| A live session with the changed plugin | this session ran the installed 2.0.1 |

## Browser smoke

skipped — no UI

## Acceptance evidence

| AC / Done when | Evidence | Result |
|----------------|----------|--------|
| A blocker under another heading, in a second table, after a blank line, or without a Severity column keeps the gate closed | `test_hidden_blocker_*`: failed before the fix, pass after | pass |
| A review with no findings table keeps the gate closed | `test_review_without_findings_table_denies`: failed before, passes after | pass |
| Such a blocker can still be accepted by the user | `test_blocker_in_a_second_table_can_be_accepted`: failed before, passes after | pass |
| Accepted-findings and questions tables are not read as findings | `test_other_review_tables_are_not_findings` | pass |

## Sensitive surface

none

## CI

local-only pre-check

## Integration verify

n/a — single tree
