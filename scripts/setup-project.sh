#!/usr/bin/env bash
# setup-project.sh — seed an app repo for the wf plugin. Never overwrites a file.
# Creates artifacts/ LAST: the gate hooks switch on when artifacts/ exists.
set -euo pipefail

KIT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$KIT_ROOT/templates"
TARGET=""
TRACKER="local-markdown"
TEAM=0

usage() { echo "Usage: $(basename "$0") <repo-root> [--tracker local-markdown|github|gitlab|other] [--team]" >&2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --tracker) TRACKER="${2:-}"; shift 2 ;;
    --team) TEAM=1; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; usage; exit 1 ;;
    *) [[ -n "$TARGET" ]] && { usage; exit 1; }; TARGET="$1"; shift ;;
  esac
done
[[ -z "$TARGET" ]] && { usage; exit 1; }
case "$TRACKER" in local-markdown|github|gitlab|other) ;; *) echo "Bad --tracker: $TRACKER" >&2; exit 1 ;; esac
TARGET="$(cd "$TARGET" && pwd)"

if [[ -d "$TARGET/.cursor/skills/discover" || -f "$TARGET/.cursor/wfendtoend-manifest.json" ]]; then # migration guard: old install present
  echo "setup: this repo still has the Cursor install of the kit. Run /wf:migrate first." >&2
  exit 2
fi

echo "setup: $TARGET"

# 1. issue tracker (copy template verbatim, set only the Type line)
if [[ -e "$TARGET/docs/agents/issue-tracker.md" ]]; then
  echo "  keep    docs/agents/issue-tracker.md"
else
  mkdir -p "$TARGET/docs/agents"
  sed "s/^- \*\*Type:\*\* .*/- **Type:** $TRACKER/" "$T/ISSUE-TRACKER.md" > "$TARGET/docs/agents/issue-tracker.md"
  echo "  add     docs/agents/issue-tracker.md (Type: $TRACKER)"
fi

# 2. team settings (merge keys, never drop existing ones)
if [[ "$TEAM" -eq 1 ]]; then
  mkdir -p "$TARGET/.claude"
  python3 - "$TARGET/.claude/settings.json" "$T/project-settings.json" <<'PY'
import json, os, sys
dest, src = sys.argv[1], sys.argv[2]
data = json.load(open(dest)) if os.path.exists(dest) else {}
for key, val in json.load(open(src)).items():
    data.setdefault(key, {}).update(val)
with open(dest, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
PY
  echo "  merge   .claude/settings.json (extraKnownMarketplaces, enabledPlugins)"
fi

# 3. .gitignore block
touch "$TARGET/.gitignore"
if grep -qx '# wf workflow' "$TARGET/.gitignore"; then
  echo "  keep    .gitignore (wf block present)"
else
  [[ -s "$TARGET/.gitignore" && -n "$(tail -c1 "$TARGET/.gitignore")" ]] && echo >> "$TARGET/.gitignore"
  cat >> "$TARGET/.gitignore" <<'EOF'

# wf workflow
artifacts/**
!artifacts/**/
!artifacts/**/.gitkeep
!artifacts/**/*.md
.wfendtoend-backup/
EOF
  echo "  append  .gitignore (wf block)"
fi

# 4. glossary + ADR dir
if [[ -e "$TARGET/GLOSSARY.md" ]]; then
  echo "  keep    GLOSSARY.md"
else
  cp "$T/GLOSSARY.md" "$TARGET/GLOSSARY.md"
  echo "  add     GLOSSARY.md"
fi
mkdir -p "$TARGET/docs/adr" && touch "$TARGET/docs/adr/.gitkeep"

# 5. LAST: artifacts/ — gates are on from here
for d in research specs designs plans tickets reviews handoffs teach; do
  mkdir -p "$TARGET/artifacts/$d" && touch "$TARGET/artifacts/$d/.gitkeep"
done
echo "  add     artifacts/{research,specs,designs,plans,tickets,reviews,handoffs,teach}/ — gates on"
