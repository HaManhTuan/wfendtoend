#!/usr/bin/env bash
# shellcheck disable=SC2034  # variables are read inside eval'd check strings
# setup-project.sh seeds a repo, never overwrites, and creates artifacts/ last.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/../.." && pwd)"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
fail=0
check() { if eval "$2"; then echo "  ok    $1"; else echo "  FAIL  $1"; fail=1; fi; }

P="$WORK/app"; mkdir -p "$P" && git -C "$P" init -q
printf 'node_modules/\n' > "$P/.gitignore"
printf '# Our words\n' > "$P/GLOSSARY.md"
bash "$KIT/scripts/setup-project.sh" "$P" --tracker github --team > "$WORK/out.txt"
check "artifacts dirs" '[[ -f "$P/artifacts/research/.gitkeep" && -f "$P/artifacts/designs/.gitkeep" && -f "$P/artifacts/teach/.gitkeep" ]]'
check "adr dir" '[[ -f "$P/docs/adr/.gitkeep" ]]'
check "existing glossary kept" '[[ "$(cat "$P/GLOSSARY.md")" == "# Our words" ]]'
check "tracker type set" 'grep -qx -- "- \*\*Type:\*\* github" "$P/docs/agents/issue-tracker.md"'
check "tracker otherwise = template" 'diff <(grep -v "Type:" "$KIT/templates/ISSUE-TRACKER.md") <(grep -v "Type:" "$P/docs/agents/issue-tracker.md") >/dev/null'
check "gitignore block appended once" '[[ "$(grep -c "^# wf workflow$" "$P/.gitignore")" == 1 ]] && grep -q "^node_modules/$" "$P/.gitignore"'
check "team settings written" 'python3 -c "import json,sys;d=json.load(open(sys.argv[1]));assert d[\"enabledPlugins\"][\"wf@wfendtoend\"]" "$P/.claude/settings.json"'
check "artifacts created last" '[[ "$(grep -E "^  (add|merge|append)" "$WORK/out.txt" | tail -1)" == *artifacts* ]]'

# re-run: nothing changes, settings merged not replaced
python3 - "$P/.claude/settings.json" <<'PY'
import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["permissions"]={"allow":["Bash(ls)"]}; json.dump(d,open(p,"w"))
PY
bash "$KIT/scripts/setup-project.sh" "$P" --tracker local-markdown --team > "$WORK/out2.txt"
check "re-run keeps tracker" 'grep -qx -- "- \*\*Type:\*\* github" "$P/docs/agents/issue-tracker.md"'
check "re-run keeps own settings keys" 'grep -q "Bash(ls)" "$P/.claude/settings.json"'
check "re-run gitignore unchanged" '[[ "$(grep -c "^# wf workflow$" "$P/.gitignore")" == 1 ]]'

# Cursor install present -> refuse
Q="$WORK/old"; mkdir -p "$Q/.cursor/skills/discover" && git -C "$Q" init -q
set +e; bash "$KIT/scripts/setup-project.sh" "$Q" > "$WORK/out3.txt" 2>&1; rc=$?; set -e
check "refuses old Cursor install" '[[ "$rc" -ne 0 ]] && grep -q "/wf:migrate" "$WORK/out3.txt" && [[ ! -d "$Q/artifacts" ]]'

[[ "$fail" -eq 0 ]] && echo "test_setup: ok" || { echo "test_setup: FAILED"; exit 1; }
