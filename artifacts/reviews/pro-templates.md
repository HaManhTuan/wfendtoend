# Review: Professional templates v2 with lint gate

- **Slug:** `pro-templates`
- **Date:** `2026-12-05`
- **Base:** `337b232` + uncommitted `claude-native` change
- **Head:** working tree (uncommitted)
- **Reviewer:** two independent sub-agents in parallel (general-purpose agents following `agents/standards-reviewer.md` and `agents/spec-reviewer.md` — the plugin agents are not loaded in this dev session); merged by the implementing agent

## Axis A — Standards

| Finding | Severity | Location | Status |
|---------|----------|----------|--------|
| `**blocker**` (bold) severity not matched → open blocker passed the gate (reproduced) | should | `hooks/wf_hook.py` `v2_problems` | fixed — fail closed: any severity other than major/minor counts as blocker; `*`/`_` stripped; `test_bold_or_unknown_severity_fails_closed` |
| `placeholder` flagged code: `Promise<Invite>`, fenced `// TODO`, `<ops@example.com>` (reproduced); `without_fences` unused | should | `scripts/spec_lint.py` `placeholders` | fixed — non-mermaid fences skipped, inline code counts only when the whole span is `<x>`, autolinks skipped; unused helper removed; `test_code_is_not_a_placeholder`, `test_placeholder_inside_mermaid_still_caught` |
| Hook had its own table parser (ignored `\|`, merged tables) | nit | `hooks/wf_hook.py` `table_rows` | fixed — uses `spec_lint.tables`/`clean`; `test_escaped_pipe_in_finding_text` |
| Hook re-implemented `is_v2` / Profile parsing | nit | `hooks/wf_hook.py` | fixed — `lint.is_v2`, `lint.header_value`; unknown profile fails closed (standard rules) |
| 0.3 s in-process timing assert flaky on CI | nit | `tests/lint` | fixed — 2.0 s in tests; budget measured in verify |

## Axis B — Spec

| Finding | Severity | Requirement | Status |
|---------|----------|-------------|--------|
| No verify file for T8 / manual verification | blocker (before done) | T8, Verification approach | addressed by `artifacts/reviews/pro-templates-verify.md` |
| `--hash` refreshed every artifact on any scoped run → SPEC could be re-hashed without its reviewer | should | FR13 | fixed — `--hash --only <kinds>`; `artifact-review` updates only rows a reviewer read and widens scope when an out-of-scope artifact changed; `test_cli_hash_only_scope` |
| No DESIGN-side gate tests (lint-dirty, stale) | should | FR7 | fixed — `test_design_lint_findings_deny`, `test_review_stale_after_design_edit` |
| A1 "preloaded skills" implemented as paths | should | A1 | fixed — `skills:` frontmatter (`wf:domain-modeling`, `wf:codebase-design`, `wf:risk-assess`, `wf:tdd`); live check: subagent reported `# Domain modeling` in context at startup |
| NFR1 gate budget not recorded | should | NFR1 | addressed in verify (lint ≤ 50 ms, gate ≤ 50–80 ms) |
| Accept matched on slug + R-id only; a reused R-id would be opened by an old accept | nit | FR13 | open — known limitation; mitigated by the "ids stay stable" rule in `artifact-review` |
| Plan S6 names `spec-review`, code ships `artifact-review` | nit | traceability | fixed — note in plan |
| v1-format DESIGN beside a v2 SPEC was never linted | nit | FR7 | fixed — gate requires `Template: v2` on the DESIGN; `test_design_must_be_v2` |

- **Out of scope creep:** none (reviewer confirmed).

## Sensitive surface

none (SPEC).

## Round 2 — pre-commit review of the whole tree (claude-native + pro-templates), 2026-12-05

Three independent reviewers in parallel: Standards (code), Spec (both slugs), fresh-user docs/skill consistency.

| Finding | Severity | Status |
|---------|----------|--------|
| shellcheck SC2034 in two test scripts → CI (ubuntu has shellcheck) would fail | should | fixed — file-wide directive; shellcheck 0.x via scratch venv exit 0 |
| `__pycache__`/`.pyc` untracked and not ignored; also stales the done gate | should | fixed — `.gitignore`, `PYTHONDONTWRITEBYTECODE=1` in check-kit |
| Non-UTF-8 byte in an artifact crashed the hook → gate skipped (reproduced) | should | fixed — `errors="replace"`; `test_non_utf8_artifact_still_gated` |
| migrate removed foreign symlinks named CLAUDE.md / AGENTS.md (reproduced) | should | fixed — only links into `.cursor/` or to a byte-identical kit file; migrate test "foreign symlinks" |
| hooks call `python3`, absent on many Windows setups | should | fixed — `$(command -v python3 \|\| command -v python …)`; setup checks Python; README note. Not tested on Windows |
| timing asserts 2 s flaky on CI | nit | fixed — 5 s |
| claude-native verify numbers are a pre-pro-templates snapshot; "pending" left in rows | should / nit | fixed — header states the snapshot; combined tree in pro-templates verify |
| discover waiver snippet used fields the hook does not read | should | fixed — RESEARCH template fields |
| SPEC-REVIEW template said hash everything | should | fixed — `--hash --only`, update reviewed rows only |
| RUN-LOG had no design / artifact-review rows; `/wf:status` gate summary ignored v2 | should | fixed |
| "spec review" wording sent sessions to the diff reviewer; stale message named an entry skill only | should | fixed — "artifact review … load `wf:artifact-review`"; GLOSSARY separates the two |
| seeded `templates/GLOSSARY.md` lacked v2 terms | should | fixed |
| `examples/cv-intro-site.md`: `one-seam`, chain without write-design, bare `/triage` etc. | should | fixed |
| prototype files denied before SPEC approval | should | fixed — `artifacts/prototypes/<slug>/` |
| worktrees lacked `artifacts/` task state → gate denied everything | should | fixed — `new-worktree.sh` copies `artifacts/` (tried in scratch) |
| lock-scope wrote a duplicate scope file for every lite SPEC | should | fixed |
| `/wf:feature`, `/wf:bug` created `artifacts/` without setup | should | fixed — stop and ask for `/wf:setup` |
| triage sent small items to implement without a SPEC; migrate edited harness through the gate and "ran" an entry skill | should | fixed |
| risk-assess separate risks file / missing column; ask suggested primitives as slashes; Done-when wording in v2 places; status handoff heading; implement checkbox; README "9 mục", release wording; example research lacked profile rationale | nit | fixed |
| `[opt]` marker is not in FR1's list of markers | nit | round 3: fixed — Amendment A2(a) approved by tuanhm |
| check-kit rubric-id check proven only by a manual break | nit | round 3: fixed — structure checks moved to `scripts/check_structure.py`; `tests/kit` seeds 11 defects (unknown rubric id, agent without rubric, entry loaded as phase, bare entry name, unknown slash, bare template path, missing plugin path, name ≠ dir, router size, Cursor leftover, drifted phrase) |
| accept matched by slug + R-id only | nit | round 3: fixed — acceptance bound to a fingerprint of the finding's Rule + Finding text, taken when the user types it; reused id, reworded finding, other task, or accept before the finding exists → does not count (4 tests); Amendment A2(b) approved by tuanhm |
| `/reload-plugins` in README not re-verified against the current CLI | nit | round 3: verified in code.claude.com/docs/en/plugins/install.md; README adds `claude plugin update wf@wfendtoend` and the auto-update default |

## Round 3 — 2026-12-05

Also found: CI only ran on `main` pushes and PRs, so the pushed branch was never checked → workflow now runs on every push and on demand (`workflow_dispatch`).
