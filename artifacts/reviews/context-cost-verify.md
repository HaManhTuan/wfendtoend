# Verify: authoring phases load text they do not use

- **Slug:** `context-cost`
- **SHA:** `fcd61e5fb4f49968edfeb131be2319308e69956f` + uncommitted working tree
- **Tree:** main checkout
- **Status:** pass
- **Environment:** macOS, Python 3.14.5

## Commands

| Command | Exit | Excerpt |
|---------|------|---------|
| `bash scripts/check-kit.sh` | 0 | hook tests 71, check_structure tests 2, lint tests 29, `check-kit: ok` |

## Not run

| Check | Why |
|-------|-----|
| shellcheck | not installed here; no shell script changed |
| A live session with the changed plugin | this session ran the installed 2.0.1, so real token use was not measured |

## Browser smoke

skipped — no UI

## Acceptance evidence

| AC / Done when | Evidence | Result |
|----------------|----------|--------|
| A scaffold has exactly the sections its profile uses | `Scaffold.test_sections_match_the_profile` | pass |
| A SPEC scaffold has no structural lint finding | `Scaffold.test_spec_scaffold_lints_with_placeholders_only` | pass |
| Lite SPEC scaffold is under half the template | `Scaffold.test_lite_spec_is_under_half_the_template` | pass |
| Lint output is capped, `--all` shows everything | `OutputCap.test_findings_are_capped_unless_all` | pass |

## Measured

Bytes the authoring skills tell the agent to load:

| Profile | Before: templates + whole examples | After: scaffolds |
|---------|-----------------------------------|------------------|
| lite (spec, plan, tickets) | 15,177 + 32,425 = 47,602 | 8,294 |
| standard (all four) | 21,011 + 45,687 = 66,698 | 18,126 |

"After" excludes any example section the agent looks up. `hooks/router.md`: 5,008 → 4,740 bytes per session.

## Sensitive surface

none

## CI

local-only pre-check

## Integration verify

n/a — single tree
