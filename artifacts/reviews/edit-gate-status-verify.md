# Verify: a draft SPEC opens the edit gate

- **Slug:** `edit-gate-status`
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
| A live session with the changed plugin | this session ran the installed 2.0.1 |

## Browser smoke

skipped — no UI

## Acceptance evidence

| AC / Done when | Evidence | Result |
|----------------|----------|--------|
| Approval text in the body, or in a comment, does not open the gate (v1 SPEC, v2 SPEC, DESIGN) | `test_status_in_body_is_not_approval` (two classes): failed before the fix, passes after | pass |
| An untouched RESEARCH template is not an answered Q&A | `test_untouched_research_template_is_not_answered`: failed before, passes after | pass |
| An answer on the question's own line still counts | `test_answer_on_the_question_line_counts` | pass |

## Sensitive surface

none

## CI

local-only pre-check

## Integration verify

n/a — single tree
