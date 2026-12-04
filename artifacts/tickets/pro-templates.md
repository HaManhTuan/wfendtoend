# Tickets: Professional templates v2 with lint gate

- **Slug:** `pro-templates`
- **Plan:** `artifacts/plans/pro-templates.md`
- **SPEC:** `artifacts/specs/pro-templates.md`

## Graph overview

```text
T1 → T2 → T3
T1 → T4
T2 → T5 → T6
T3, T4, T6 → T7 → T8
```

## Ready frontier

- T1

---

### T1 — Lint engine
- **Kind:** contract
- **AC:** FR6, NFR1, NFR2, NFR4, NFR5
- **Done when:** `tests/lint` green; one failing fixture per rule id
- **Files:** `scripts/spec_lint.py`, `tests/lint/test_spec_lint.py`
- **Status:** done

### T2 — Templates v2
- **Kind:** chore
- **AC:** FR1–FR5, NFR3
- **Done when:** `spec_lint.py --check-templates templates` exit 0; lite has ≤ 9 required sections
- **Files:** `templates/{SPEC,DESIGN,PLAN,TICKETS,ADR,SPEC-REVIEW}.md`
- **Status:** done

### T3 — Worked example
- **Kind:** chore
- **AC:** FR9
- **Done when:** `spec_lint.py team-invites --artifacts templates/examples` exit 0
- **Files:** `templates/examples/**`
- **Status:** done

### T4 — Gate integration
- **Kind:** behavior
- **AC:** FR7, FR13, NFR1, NFR2, NFR5
- **Done when:** hook tests for lint-dirty, DESIGN missing, review missing/stale, open blocker, self-accepted, user-accepted, v1 grandfathered, crash fail-open — red first, then green
- **Files:** `hooks/wf_hook.py`, `tests/hooks/test_wf_hook.py`
- **Status:** done

### T5 — Reviewer agents + rubrics
- **Kind:** chore
- **AC:** FR11, A1
- **Done when:** three agents valid in `claude plugin validate .`; every rule id cited exists in a rubric (check-kit)
- **Files:** `agents/{requirements,design,plan}-reviewer.md`, `skills/review-spec/rubrics/*.md`
- **Status:** done

### T6 — Skills, router, docs
- **Kind:** chore
- **AC:** FR8, FR12, NFR6
- **Done when:** check-kit chain rules pass; router ≤ 6000 chars lists `/wf:review-spec`; setup creates `artifacts/designs/`
- **Files:** `skills/*`, `hooks/router.md`, `README.md`, `GLOSSARY.md`, `scripts/setup-project.sh`, `tests/setup/test_setup.sh`, `agents/spec-reviewer.md`, `templates/VERIFY.md`
- **Status:** done

### T7 — check-kit
- **Kind:** chore
- **AC:** FR10, NFR4
- **Done when:** `bash scripts/check-kit.sh` ok; a template-heading drift and an unknown rubric id each fail it
- **Files:** `scripts/check-kit.sh`
- **Status:** done

### T8 — Live smoke + verify
- **Kind:** chore
- **AC:** SPEC Verification approach (manual)
- **Done when:** `artifacts/reviews/pro-templates-verify.md` records both live runs
- **Files:** `artifacts/reviews/pro-templates-verify.md`
- **Status:** done
