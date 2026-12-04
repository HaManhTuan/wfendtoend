#!/usr/bin/env bash
# migrate-from-cursor.sh — remove the Cursor-era wfendtoend kit from a project so the
# Claude Code plugin `wf` can take over.
#
# A file is removed only when its sha256 matches a historical kit version of the same
# kit path (scripts/legacy-kit-hashes.txt). Edited kit files and files the kit never
# shipped are kept and listed. Everything removed is copied to .wfendtoend-backup/<ts>/.
# GLOSSARY.md, docs/agents/issue-tracker.md and artifacts/ are project data and stay.
set -euo pipefail

KIT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HASHES="$KIT_ROOT/scripts/legacy-kit-hashes.txt"
TARGET=""
DRY_RUN=0

usage() { echo "Usage: $(basename "$0") <project-root> [--dry-run]" >&2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; usage; exit 1 ;;
    *) [[ -n "$TARGET" ]] && { usage; exit 1; }; TARGET="$1"; shift ;;
  esac
done
[[ -z "$TARGET" ]] && { usage; exit 1; }
TARGET="$(cd "$TARGET" && pwd)"

sha() {
  if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | cut -d' ' -f1
  else sha256sum "$1" | cut -d' ' -f1; fi
}

is_kit_version() { # <project-file> <kit-path>
  local h
  h="$(sha "$1")"
  grep -qx "$h  $2" "$HASHES"
}

BACKUP="$TARGET/.wfendtoend-backup/$(date +%Y%m%dT%H%M%S)"
REMOVED=0
KEPT=0

remove() { # <rel>
  local rel="$1"
  echo "  remove  $rel"
  REMOVED=$((REMOVED + 1))
  [[ "$DRY_RUN" -eq 1 ]] && return 0
  mkdir -p "$(dirname "$BACKUP/$rel")"
  cp -P "$TARGET/$rel" "$BACKUP/$rel"
  rm -f "$TARGET/$rel"
}

keep() { # <rel> <why>
  echo "  keep    $1  ($2)"
  KEPT=$((KEPT + 1))
}

consider() { # <rel> <kit-path>
  local rel="$1" kit="$2" link
  [[ -e "$TARGET/$rel" || -L "$TARGET/$rel" ]] || return 0
  if [[ -L "$TARGET/$rel" ]]; then
    link="$(readlink "$TARGET/$rel")"
    # Kit only if it points into .cursor/, or at a file that is byte-for-byte a kit version.
    # A link to someone's own shared CLAUDE.md / AGENTS.md is theirs.
    if [[ "$link" == *"/.cursor/"* || "$link" == .cursor/* || "$link" == ../.cursor/* || "$link" == ../../.cursor/* ]]; then
      remove "$rel"
    elif [[ -f "$TARGET/$rel" ]] && is_kit_version "$TARGET/$rel" "$kit"; then
      remove "$rel"
    else
      keep "$rel" "symlink not into the kit"
    fi
    return 0
  fi
  if is_kit_version "$TARGET/$rel" "$kit"; then
    remove "$rel"
  else
    keep "$rel" "edited since install, or not shipped by the kit"
  fi
}

echo "migrate-from-cursor: $TARGET$([[ "$DRY_RUN" -eq 1 ]] && echo '  (dry-run)')"

# .cursor rules / skills / commands: kit path == project path. A symlinked skill dir
# (installed with --symlink) is handled as one link.
for sub in rules skills commands; do
  base="$TARGET/.cursor/$sub"
  [[ -d "$base" ]] || continue
  while IFS= read -r -d '' f; do
    rel="${f#"$TARGET"/}"
    consider "$rel" "$rel"
  done < <(find "$base" -mindepth 1 \( -type f -o -type l \) -print0 | sort -z)
done

if [[ -f "$TARGET/.cursor/wfendtoend-manifest.json" ]] && grep -q '"kit": "wfendtoend"' "$TARGET/.cursor/wfendtoend-manifest.json"; then
  remove ".cursor/wfendtoend-manifest.json"
fi

consider "AGENTS.md" "AGENTS.md"
consider "docs/agents/AGENTS.wfendtoend.md" "AGENTS.md"
consider "CLAUDE.md" "CLAUDE.md"
consider ".claude/CLAUDE.md" "CLAUDE.md"
consider "docs/agents/README.md" "docs/agents/README.md"
if [[ -f "$TARGET/docs/agents/cursor-workflow-install.md" ]] && head -1 "$TARGET/docs/agents/cursor-workflow-install.md" | grep -q '^# cursor-workflow / '; then
  remove "docs/agents/cursor-workflow-install.md"
fi
if [[ -d "$TARGET/templates" ]]; then
  while IFS= read -r -d '' f; do
    rel="${f#"$TARGET"/}"
    consider "$rel" "$rel"
  done < <(find "$TARGET/templates" -maxdepth 1 -type f -name '*.md' -print0 | sort -z)
fi

# Claude Code bridge: symlinks into .cursor
for sub in skills commands; do
  base="$TARGET/.claude/$sub"
  [[ -d "$base" ]] || continue
  while IFS= read -r -d '' f; do
    rel="${f#"$TARGET"/}"
    if [[ "$(readlink "$f")" == ../../.cursor/* ]]; then remove "$rel"; else keep "$rel" "not a kit link"; fi
  done < <(find "$base" -mindepth 1 -maxdepth 1 -type l -print0 | sort -z)
done

if [[ "$DRY_RUN" -eq 0 ]]; then
  # prune directories the removal left empty (never artifacts/)
  for d in .cursor/skills .cursor/rules .cursor/commands .cursor .claude/skills .claude/commands templates docs/agents; do
    [[ -d "$TARGET/$d" ]] && find "$TARGET/$d" -depth -type d -empty -delete 2>/dev/null || true
  done
  if [[ -f "$TARGET/.gitignore" ]] && grep -qx '# cursor-workflow / wfendtoend' "$TARGET/.gitignore"; then
    tmp="$(mktemp)"
    sed 's|^# cursor-workflow / wfendtoend$|# wf workflow|' "$TARGET/.gitignore" > "$tmp" && cat "$tmp" > "$TARGET/.gitignore" && rm -f "$tmp"
    echo "  rename  .gitignore header → # wf workflow"
  fi
elif [[ -f "$TARGET/.gitignore" ]] && grep -qx '# cursor-workflow / wfendtoend' "$TARGET/.gitignore"; then
  echo "  rename  .gitignore header → # wf workflow"
fi

echo
echo "removed: $REMOVED   kept: $KEPT"
if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "Dry-run: nothing written. Run again without --dry-run to apply."
else
  if [[ "$REMOVED" -gt 0 ]]; then echo "Backup: ${BACKUP#"$TARGET"/}"; fi
  echo
  echo "Next steps in Claude Code, inside this project:"
  echo "  /plugin marketplace add HaManhTuan/wfendtoend"
  echo "  /plugin install wf@wfendtoend"
  echo "  /wf:setup      (keeps GLOSSARY.md, issue tracker, artifacts/)"
  if [[ "$KEPT" -gt 0 ]]; then
    echo "Kept files above were edited or are yours: fold what you still need into skills or CLAUDE.md, then delete them."
  fi
fi
exit 0
