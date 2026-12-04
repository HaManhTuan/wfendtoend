#!/usr/bin/env bash
# shellcheck disable=SC2034  # variables are read inside eval'd check strings
# Install the last Cursor kit (337b232) into a scratch repo, customise it, then migrate.
set -euo pipefail

KIT="$(cd "$(dirname "$0")/../.." && pwd)"
LEGACY_REF="${LEGACY_REF:-337b232}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
fail=0
check() { if eval "$2"; then echo "  ok    $1"; else echo "  FAIL  $1"; fail=1; fi; }

git -C "$KIT" archive "$LEGACY_REF" | (mkdir -p "$WORK/oldkit" && tar -x -C "$WORK/oldkit")
git -C "$WORK/oldkit" init -q 2>/dev/null || true
P="$WORK/app"
mkdir -p "$P" && git -C "$P" init -q
mkdir -p "$P/src" && echo "print('app')" > "$P/src/app.py"
"$WORK/oldkit/scripts/install-to-project.sh" "$P" >/dev/null

# project customisations the migration must keep
echo "local team note" >> "$P/.cursor/skills/verify/SKILL.md"
echo "team rule" > "$P/.cursor/rules/team.mdc"
echo "| **Order** | A purchase |" >> "$P/GLOSSARY.md"

echo "dry-run:"
before="$(cd "$P" && find . -path ./.git -prune -o -print | sort | shasum)"
"$KIT/scripts/migrate-from-cursor.sh" "$P" --dry-run > "$WORK/dry.txt"
after="$(cd "$P" && find . -path ./.git -prune -o -print | sort | shasum)"
check "dry-run writes nothing" '[[ "$before" == "$after" ]]'
check "dry-run lists AGENTS.md for removal" 'grep -q "remove  AGENTS.md" "$WORK/dry.txt"'
check "dry-run lists edited verify skill as kept" 'grep -q "keep    .cursor/skills/verify/SKILL.md" "$WORK/dry.txt"'

echo "migrate:"
"$KIT/scripts/migrate-from-cursor.sh" "$P" > "$WORK/run.txt"
check "kit rule removed" '[[ ! -e "$P/.cursor/rules/00-workflow.mdc" ]]'
check "kit skill dir removed" '[[ ! -e "$P/.cursor/skills/discover" ]]'
check "kit command removed" '[[ ! -e "$P/.cursor/commands/feature.md" ]]'
check "claude symlinks removed" '[[ ! -e "$P/.claude/skills" && ! -L "$P/.claude/skills/discover" ]]'
check "kit AGENTS.md removed" '[[ ! -e "$P/AGENTS.md" ]]'
check "kit CLAUDE.md removed" '[[ ! -e "$P/CLAUDE.md" ]]'
check "kit template removed" '[[ ! -e "$P/templates/SPEC.md" ]]'
check "manifest removed" '[[ ! -e "$P/.cursor/wfendtoend-manifest.json" ]]'
check "edited kit file kept" 'grep -q "local team note" "$P/.cursor/skills/verify/SKILL.md"'
check "foreign rule kept" '[[ -f "$P/.cursor/rules/team.mdc" ]]'
check "glossary kept" 'grep -q "A purchase" "$P/GLOSSARY.md"'
check "issue tracker kept" '[[ -f "$P/docs/agents/issue-tracker.md" ]]'
check "app code kept" '[[ -f "$P/src/app.py" ]]'
check "artifacts kept" '[[ -d "$P/artifacts/reviews" ]]'
B="$(ls -d "$P"/.wfendtoend-backup/*/ | head -1)"
check "backup has AGENTS.md" '[[ -f "$B/AGENTS.md" ]]'
check "backup has a kit skill" '[[ -f "$B/.cursor/skills/discover/SKILL.md" ]]'
check "gitignore header renamed" 'grep -q "^# wf workflow$" "$P/.gitignore" && ! grep -q "cursor-workflow" "$P/.gitignore"'
check "report names next steps" 'grep -q "/wf:setup" "$WORK/run.txt"'

echo "idempotent:"
"$KIT/scripts/migrate-from-cursor.sh" "$P" > "$WORK/again.txt"
check "second run removes nothing" '! grep -q "^  remove" "$WORK/again.txt"'

echo "clean install (nothing customised):"
C="$WORK/clean"
mkdir -p "$C" && git -C "$C" init -q
"$WORK/oldkit/scripts/install-to-project.sh" "$C" >/dev/null
set +e
"$KIT/scripts/migrate-from-cursor.sh" "$C" > "$WORK/clean.txt"; rc=$?
"$KIT/scripts/migrate-from-cursor.sh" "$C" > "$WORK/clean2.txt"; rc2=$?
set -e
check "clean migration exits 0" '[[ "$rc" -eq 0 ]]'
check "clean re-run exits 0" '[[ "$rc2" -eq 0 ]]'
check "clean migration leaves no .cursor" '[[ ! -e "$C/.cursor" ]]'

echo "foreign symlinks (repo never had the kit):"
F="$WORK/foreign"
mkdir -p "$F/repo" "$F/shared" && git -C "$F/repo" init -q
echo "# our shared rules" > "$F/shared/CLAUDE.md"
echo "# our agents" > "$F/shared/AGENTS.md"
ln -s ../shared/CLAUDE.md "$F/repo/CLAUDE.md"
ln -s ../shared/AGENTS.md "$F/repo/AGENTS.md"
"$KIT/scripts/migrate-from-cursor.sh" "$F/repo" > "$WORK/foreign.txt"
check "foreign CLAUDE.md link kept" '[[ -L "$F/repo/CLAUDE.md" ]]'
check "foreign AGENTS.md link kept" '[[ -L "$F/repo/AGENTS.md" ]]'

[[ "$fail" -eq 0 ]] && echo "test_migrate: ok" || { echo "test_migrate: FAILED"; exit 1; }
