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
python3 - <<'PY' || fail=1
import json, pathlib, re, sys

root = pathlib.Path(".")
errors = []

def fm(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    meta, key = {}, None
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if km:
            key, val = km.group(1), km.group(2).strip()
            meta[key] = "" if val in (">-", "|", ">") else val
        elif key and line.startswith("  "):
            meta[key] = (meta[key] + " " + line.strip()).strip()
    return meta, text[m.end():]

skills, bodies = {}, {}
for p in sorted(root.glob("skills/*/SKILL.md")):
    meta, body = fm(p)
    name = p.parent.name
    if meta is None:
        errors.append(f"{p}: no frontmatter"); continue
    if meta.get("name") != name:
        errors.append(f"{p}: name '{meta.get('name')}' != directory '{name}'")
    if not meta.get("description"):
        errors.append(f"{p}: empty description")
    entry = meta.get("disable-model-invocation") == "true"
    hidden = meta.get("user-invocable") == "false"
    if entry and hidden:
        errors.append(f"{p}: both disable-model-invocation and user-invocable:false — unreachable")
    skills[name] = "entry" if entry else "primitive" if hidden else "phase"
    bodies[name] = body

agents = {p.stem for p in root.glob("agents/*.md")}
for p in sorted(root.glob("agents/*.md")):
    meta, _ = fm(p)
    if not meta or meta.get("name") != p.stem or not meta.get("description"):
        errors.append(f"{p}: agent frontmatter needs name == file stem and a description")

scan = [*root.glob("skills/*/SKILL.md"), *root.glob("skills/*/rubrics/*.md"), *root.glob("agents/*.md"), *root.glob("templates/*.md"),
        root / "hooks/router.md", root / "README.md", *root.glob("examples/*.md")]
for p in scan:
    text = p.read_text(encoding="utf-8")
    # /wf:<name> — something the user types: must be a user-invocable skill
    for m in re.finditer(r"/wf:([a-z][a-z-]*)", text):
        n = m.group(1)
        if n not in skills:
            errors.append(f"{p}: /wf:{n} is not a skill")
        elif skills[n] == "primitive":
            errors.append(f"{p}: /wf:{n} is hidden from the slash menu (user-invocable: false)")
    # wf:<name> — something Claude loads: must exist and must not be entry-only
    for m in re.finditer(r"(?<![/\w@])wf:([a-z][a-z-]*)", text):
        n = m.group(1)
        if n in agents:
            continue
        if n not in skills:
            errors.append(f"{p}: wf:{n} is not a skill or agent")
        elif skills[n] == "entry":
            errors.append(f"{p}: wf:{n} is loaded by Claude but has disable-model-invocation: true — the chain breaks")
    # ${CLAUDE_PLUGIN_ROOT}/path must exist
    for m in re.finditer(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", text):
        rel = m.group(1).rstrip(".")
        if not (root / rel).exists():
            errors.append(f"{p}: ${{CLAUDE_PLUGIN_ROOT}}/{rel} does not exist")
    # an entry skill named bare (`prototype`) is neither typeable nor loadable: write /wf:prototype
    if p.parts[0] == "skills":
        own = p.parent.name
        for m in re.finditer(r"(?<![/:\w-])`([a-z][a-z-]*)`", bodies.get(own, "")):
            n = m.group(1)
            if n != own and skills.get(n) == "entry":
                errors.append(f"{p}: `{n}` is an entry skill — write `/wf:{n}` (tell the user to type it; Claude cannot load it)")
    # bare templates/ or scripts/ paths in skills would resolve against the user's repo
    if p.parts[0] == "skills":
        for m in re.finditer(r"(?<![}/\w])scripts/[\w.-]+\.sh", text):
            errors.append(f"{p}: '{m.group(0)}' must be ${{CLAUDE_PLUGIN_ROOT}}/{m.group(0)}")
        for m in re.finditer(r"(?<![}/\w])templates/[A-Z-]+\.md", text):
            errors.append(f"{p}: '{m.group(0)}' must be ${{CLAUDE_PLUGIN_ROOT}}/{m.group(0)}")

# router fits the SessionStart budget (10,000 chars incl. status)
router = (root / "hooks/router.md").read_text(encoding="utf-8")
if len(router) > 6000:
    errors.append(f"hooks/router.md is {len(router)} chars; keep it ≤ 6000 so status fits in 10,000")

# every entry skill is listed in the router
for n, cls in skills.items():
    if cls == "entry" and f"/wf:{n}" not in router:
        errors.append(f"hooks/router.md does not list entry skill /wf:{n}")

# hooks.json
hooks = json.loads((root / "hooks/hooks.json").read_text())
for event in ("SessionStart", "UserPromptSubmit", "PreToolUse", "Stop"):
    if event not in hooks.get("hooks", {}):
        errors.append(f"hooks/hooks.json: missing {event}")

# Cursor leftovers
if (root / ".cursor").exists():
    errors.append(".cursor/ still exists")
for p in [*root.rglob("*.mdc")]:
    if ".git" not in p.parts:
        errors.append(f"{p}: Cursor rule file")
leftover_scan = [*root.glob("skills/*/SKILL.md"), *root.glob("skills/*/rubrics/*.md"), *root.glob("agents/*.md"), *root.glob("templates/*"),
                 *root.glob("templates/examples/**/*.md"), *root.glob("scripts/*.py"),
                 root / "hooks/router.md", *root.glob("hooks/*.py"), *root.glob("hooks/*.json"),
                 *root.glob("scripts/*.sh"), *root.glob("tests/**/*.py"), *root.glob(".github/workflows/*"),
                 root / "README.md", *root.glob("examples/*.md"), root / "LICENSE", root / "GLOSSARY.md",
                 root / ".claude/CLAUDE.md", *root.glob(".claude-plugin/*.json")]
# Migration is the only place that may still talk about the Cursor install.
migration_files = {"skills/migrate/SKILL.md", "scripts/migrate-from-cursor.sh", "scripts/gen-legacy-hashes.sh", "scripts/check-kit.sh"}
for p in leftover_scan:
    if not p.is_file() or p.as_posix() in migration_files:
        continue
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"cursor", line, re.I) and not re.search(r"migrat|Cursor cũ|Cursor-era", line, re.I):
            errors.append(f"{p}:{i}: mentions Cursor outside migration guidance")

# reviewer rubric ids: every RQ-/DS-/PL- id cited anywhere must be defined in a rubric table
rubric_ids = set()
for p in root.glob("skills/review-spec/rubrics/*.md"):
    rubric_ids.update(re.findall(r"^\|\s*((?:RQ|DS|PL)-[A-Z]+)\s*\|", p.read_text(encoding="utf-8"), re.M))
for prefix, f in (("RQ", "requirements"), ("DS", "design"), ("PL", "plan")):
    if not any(i.startswith(prefix + "-") for i in rubric_ids):
        errors.append(f"skills/review-spec/rubrics/{f}.md: no {prefix}-* rule rows")
cite_scan = [*scan, *root.glob("templates/examples/**/*.md"), root / "GLOSSARY.md", root / "hooks/wf_hook.py"]
for p in cite_scan:
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        for m in re.finditer(r"\b(?:RQ|DS|PL)-[A-Z]+\b", line):
            if m.group(0) not in rubric_ids:
                errors.append(f"{p}:{i}: rule id {m.group(0)} is not defined in skills/review-spec/rubrics/")
for a, prefix in (("requirements-reviewer", "RQ"), ("design-reviewer", "DS"), ("plan-reviewer", "PL")):
    text = (root / "agents" / f"{a}.md").read_text(encoding="utf-8") if (root / "agents" / f"{a}.md").exists() else ""
    if f"{prefix}-" not in text:
        errors.append(f"agents/{a}.md: must apply the {prefix}-* rubric")

# delivery-gate phrases that must not drift
need = {
    "skills/verify/SKILL.md": ["Acceptance evidence", "Sensitive surface", "regression check"],
    "skills/ship/SKILL.md": ["Ship does not release."],
    "skills/release/SKILL.md": ["rollback"],
    "skills/publish-tickets/SKILL.md": ["Do not re-run the whole batch."],
    "skills/lock-scope/SKILL.md": ["do not write a second file"],
    "skills/discover/SKILL.md": ["lite", "spec_lint.py", "wf:artifact-review"],
    "skills/write-design/SKILL.md": ["wf:artifact-review", "STRIDE"],
    "skills/to-tickets/SKILL.md": ["observability", "publish-tickets", "wf:artifact-review"],
    "skills/artifact-review/SKILL.md": ["--hash", "accept finding:", "same** message", "`lite`: stop here"],
    "skills/implement/SKILL.md": ["Amendments"],
    "skills/parallel-worktrees/SKILL.md": ["integration verify"],
    "templates/VERIFY.md": ["Acceptance evidence", "Browser smoke"],
    "templates/RELEASE.md": ["Rollback", "Deploy"],
    "templates/SPEC.md": ["- **Template:** v2", "Sensitive surface", "failure modes", "Amendments", "lite"],
    "templates/DESIGN.md": ["- **Template:** v2", "STRIDE", "sequenceDiagram", "FR / AC"],
    "templates/SPEC-REVIEW.md": ["## Reviewed artifacts", "## Findings", "accept finding:"],
    "templates/RUN-LOG.md": ["append-only", "Entry command"],
    "templates/BUG.md": ["## Root cause", "## Regression check"],
    "hooks/router.md": ["Ship is git. Release is the audience."],
    "GLOSSARY.md": ["| **Release** |", "| **Ship** |", "| **Acceptance evidence** |", "| **Current task** |", "| **Edit gate** |",
                    "| **Profile** |", "| **Spec lint** |", "| **Artifact review** |", "| **Accepted finding** |"],
}
for f, phrases in need.items():
    text = (root / f).read_text(encoding="utf-8") if (root / f).exists() else ""
    for ph in phrases:
        if ph not in text:
            errors.append(f"{f}: missing phrase {ph!r}")

for e in errors:
    print("FAIL  " + e, file=sys.stderr)
if not errors:
    print(f"ok    structure: {len(skills)} skills ({sum(v=='entry' for v in skills.values())} entry), {len(agents)} agents, references, router, no Cursor leftovers")
sys.exit(1 if errors else 0)
PY

# 7. tests
if python3 -m unittest discover -s tests/hooks >/tmp/wf-hook-tests.$$ 2>&1; then
  ok "hook tests ($(grep -Eo 'Ran [0-9]+ tests' /tmp/wf-hook-tests.$$))"
else
  bad "hook tests"; cat /tmp/wf-hook-tests.$$ >&2
fi
rm -f /tmp/wf-hook-tests.$$
if python3 -m unittest discover -s tests/lint >/tmp/wf-lint-tests.$$ 2>&1; then
  ok "lint tests ($(grep -Eo 'Ran [0-9]+ tests' /tmp/wf-lint-tests.$$))"
else
  bad "lint tests"; cat /tmp/wf-lint-tests.$$ >&2
fi
rm -f /tmp/wf-lint-tests.$$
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
