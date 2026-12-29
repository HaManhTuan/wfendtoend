#!/usr/bin/env bash
# check-kit.sh — fail when the wf plugin drifts: manifest, skill frontmatter, invocation
# classes, references, router size, Cursor leftovers, rubric ids, hook + lint + migrate tests,
# template/lint drift, worked example, shell lint.
# CI=true makes a missing `claude` CLI a failure instead of a warning.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
export PYTHONDONTWRITEBYTECODE=1  # never leave .pyc in the plugin tree
fail=0
bad() { echo "FAIL  $*" >&2; fail=1; }
ok() { echo "ok    $*"; }

# 1. plugin + marketplace manifest
if command -v claude >/dev/null 2>&1; then
  if out="$(claude plugin validate . 2>&1)" && grep -q "Validation passed" <<<"$out"; then
    ok "claude plugin validate ."
  else
    bad "claude plugin validate ."; echo "$out" >&2
  fi
elif [[ "${CI:-}" == "true" ]]; then
  bad "claude CLI missing in CI"
else
  echo "warn  claude CLI not on PATH — plugin validate skipped (required in CI)"
fi

# 2–6. structure checks in one Python pass
python3 scripts/check_structure.py "$ROOT" || fail=1

# 7. tests
if python3 -m unittest discover -s tests/hooks >/tmp/wf-hook-tests.$$ 2>&1; then
  ok "hook tests ($(grep -Eo 'Ran [0-9]+ tests' /tmp/wf-hook-tests.$$))"
else
  bad "hook tests"; cat /tmp/wf-hook-tests.$$ >&2
fi
rm -f /tmp/wf-hook-tests.$$
if python3 -m unittest discover -s tests/kit >/tmp/wf-kit-tests.$$ 2>&1; then
  ok "check_structure tests ($(grep -Eo 'Ran [0-9]+ tests' /tmp/wf-kit-tests.$$))"
else
  bad "check_structure tests"; cat /tmp/wf-kit-tests.$$ >&2
fi
rm -f /tmp/wf-kit-tests.$$
if python3 -m unittest discover -s tests/lint >/tmp/wf-lint-tests.$$ 2>&1; then
  ok "lint tests ($(grep -Eo 'Ran [0-9]+ tests' /tmp/wf-lint-tests.$$))"
else
  bad "lint tests"; cat /tmp/wf-lint-tests.$$ >&2
fi
rm -f /tmp/wf-lint-tests.$$
if out="$(python3 -m unittest discover -s tests/artifacts 2>&1)"; then ok "artifact reader tests ($(grep -Eo 'Ran [0-9]+ tests' <<<"$out"))"; else bad "artifact reader tests"; echo "$out" >&2; fi
if out="$(python3 scripts/spec_lint.py --check-templates templates 2>&1)"; then ok "templates match the lint section table"; else bad "template headings drift from scripts/spec_lint.py SECTIONS"; echo "$out" >&2; fi
if out="$(python3 scripts/spec_lint.py team-invites --artifacts templates/examples 2>&1)"; then ok "worked example lint-clean"; else bad "templates/examples fails lint"; echo "$out" >&2; fi
if out="$(bash tests/migrate/test_migrate.sh 2>&1)"; then ok "migrate test"; else bad "migrate test"; echo "$out" >&2; fi
if out="$(bash tests/setup/test_setup.sh 2>&1)"; then ok "setup test"; else bad "setup test"; echo "$out" >&2; fi

# 8. shell
for s in scripts/*.sh tests/*/*.sh; do
  bash -n "$s" || bad "bash -n $s"
done
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck -S warning scripts/*.sh tests/*/*.sh && ok "shellcheck" || bad "shellcheck"
else
  echo "warn  shellcheck not installed — skipped"
fi

if [[ "$fail" -ne 0 ]]; then
  echo "check-kit: FAILED" >&2
  exit 1
fi
echo "check-kit: ok"
