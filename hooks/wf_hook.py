#!/usr/bin/env python3
"""wf plugin hooks: router + status injection, edit gate, waiver log, done gate.

Usage: wf_hook.py <session-start|prompt|pre-tool|stop>   (hook JSON on stdin)

Every hook is inert unless the repo root has an `artifacts/` directory.
On an internal error the hook exits 1 with a message on stderr: Claude Code
treats that as non-blocking, so a bug here never locks the session.
"""

import json
import os
import pathlib
import re
import subprocess
import sys

PLUGIN_ROOT = pathlib.Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or pathlib.Path(__file__).resolve().parents[1])
CONTEXT_CAP = 10000
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
FREE_PREFIXES = ("artifacts/", "docs/adr/")
FREE_FILES = {"GLOSSARY.md"}
STATE_DIR = "artifacts/.wf/"
STATE_WRITABLE = {"artifacts/.wf/current"}
# A quoted waiver (right after a backtick, as in the hook's own deny message) or a
# placeholder reason (`<reason>`) never counts, so pasting an error back is not a waiver.
WAIVER_RE = re.compile(r"(?<!`)\bskip (grill|gate):[ \t]*([^\n`]+)", re.IGNORECASE)
CLAIM_RE = re.compile(
    r"\b(done|fixed|completed?|finished|pass(?:es|ed|ing)?|ready to (?:ship|merge))\b"
    r"|xong|hoàn thành|hoàn tất|đã sửa",
    re.IGNORECASE,
)
ACCEPT_RE = re.compile(r"(?<!`)\baccept finding:[ \t]*([RI]\d+)\b[ \t]*([^\n`]*)", re.IGNORECASE)
LINT_SHOWN = 8
NEGATION_RE = re.compile(r"(\bnot\b|n't\b|\bno\b|\bnever\b|\byet\b|\bchưa\b|\bkhông\b)[^.!?\n]*$", re.IGNORECASE)


# ---------------------------------------------------------------- helpers


def git(root, *args):
    p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def repo_root(cwd):
    top = git(cwd, "rev-parse", "--show-toplevel")
    return pathlib.Path(os.path.realpath(top.strip() if top else cwd))


def read(path):
    """File text, or "" when absent. Bad bytes are replaced: a stray Latin-1 byte must not switch the gate off."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
        return ""


def section(text, heading):
    """Body of `## heading` up to the next `## ` heading."""
    m = re.search(r"^##[ \t]+" + re.escape(heading) + r"[ \t]*$", text, re.MULTILINE)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, re.MULTILINE)
    return rest[: nxt.start()] if nxt else rest


def is_placeholder(value):
    v = value.strip().strip("`").strip()
    return not v or v.startswith("<") or v.startswith("_(") or v.lower() in {"tbd", "todo", "n/a"}


def norm(text):
    return re.sub(r"\s+", " ", text.strip().strip("`")).lower()


class State:
    def __init__(self, root):
        self.root = root
        self.art = root / "artifacts"

    @property
    def active(self):
        return self.art.is_dir()

    def slug(self):
        p = self.art / ".wf" / "current"
        if not p.exists():
            return ""
        lines = p.read_text(encoding="utf-8").strip().splitlines()  # raises if p is not a file
        return lines[0].strip() if lines else ""

    def waivers(self, kind, session=None):
        out = []
        for line in read(self.art / ".wf" / "waivers.log").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get("kind") == kind and (session is None or row.get("session_id") == session):
                out.append(row.get("text", ""))
        return out

    def log_waiver(self, row):
        d = self.art / ".wf"
        d.mkdir(parents=True, exist_ok=True)
        with (d / "waivers.log").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    # -- gate facts

    def qa_answered(self, slug):
        body = section(read(self.art / "research" / f"{slug}.md"), "Q&A log")
        for m in re.finditer(r"\*\*A:\*\*[ \t]*(.*)", body):
            answer = m.group(1)
            if not answer.strip():
                tail = body[m.end():].lstrip("\n").split("\n", 1)[0]
                answer = "" if tail.startswith("#") else tail
            if not is_placeholder(answer):
                return True
        return False

    def waiver_typed(self, slug):
        """One rule for hook and lint: scripts/spec_lint.py decides (BR12)."""
        return load_lint().waiver_typed(self.art, slug)

    def spec_approved(self, slug):
        return bool(re.search(r"\*\*Status:\*\*\s*`?approved", read(self.art / "specs" / f"{slug}.md"), re.IGNORECASE))

    def accepted(self, slug, finding, fingerprint):
        return load_lint().accepted_typed(self.art, slug, finding, fingerprint)

    def root_cause(self, slug):
        body = section(read(self.art / "research" / f"{slug}-bug.md"), "Root cause")
        return any(not is_placeholder(l) for l in body.splitlines() if l.strip())


_LINT = []


def load_lint():
    """scripts/spec_lint.py of this plugin, imported in-process once per hook run (a crash propagates: the hook fails open)."""
    if _LINT:
        return _LINT[0]
    import importlib.util

    spec = importlib.util.spec_from_file_location("wf_spec_lint", PLUGIN_ROOT / "scripts" / "spec_lint.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _LINT.append(mod)
    return mod


def table_rows(lint, body):
    """Rows of the first table in `body` as dicts keyed by lower-case header (lint's parser: one definition)."""
    found = lint.tables(list(enumerate(body.split("\n"), 1)))
    if not found:
        return []
    head, rows = found[0]
    return [{h: lint.clean(c) for h, c in zip(head, cells)} for _, cells in rows]


def finding_fingerprint(row):
    """Binds an acceptance to one finding: R = rule|finding, I = area|gap (lint's formula). A reused id is a different finding."""
    if "gap" in row:
        return load_lint().fingerprint(row.get("area", ""), row.get("gap", ""))
    return load_lint().fingerprint(row.get("rule", ""), row.get("finding", ""))


def interview_gaps(lint, st, slug):
    review = read(st.art / "reviews" / f"{slug}-interview-review.md")
    return table_rows(lint, section(review, "Gaps")) if review else []


def review_findings(lint, st, slug):
    review = read(st.art / "reviews" / f"{slug}-spec-review.md")
    return review, (table_rows(lint, section(review, "Findings")) if review else [])


def lint_problem(lint, st, slug, kinds, label):
    """One gate line listing the first LINT_SHOWN findings of `kinds`, or nothing when clean."""
    findings = lint.lint(st.art, slug, kinds)
    if not findings:
        return []
    shown = [f"  {f}" for f in findings[:LINT_SHOWN]]
    more = len(findings) - LINT_SHOWN
    only = "" if set(kinds) != {"research"} else " --only research"
    return [
        f"- {label} clean ({len(findings)} finding(s)):\n" + "\n".join(shown)
        + (f"\n  … {more} more" if more > 0 else "")
        + f'\n  see all: python3 "{PLUGIN_ROOT}/scripts/spec_lint.py" {slug}{only}'
    ]


def research_v2(st, slug):
    text = read(st.art / "research" / f"{slug}.md")
    return "**Interview:**" in text and load_lint().interview_v2(text)


def research_problems(st, slug):
    """FR4, FR14: a v2 research (`- **Interview:** v2`) must be research-lint clean (interview review included)."""
    return lint_problem(load_lint(), st, slug, ("research",), "research-lint")


def v2_problems(st, slug, spec_text, research=False):
    """What still blocks code for a v2 SPEC (FR7, FR13). Empty list = gate open."""
    lint = load_lint()
    probs = []
    profile = (lint.header_value(spec_text, "Profile") or "").lower()
    full = profile != "lite"  # unknown profile fails closed (lint reports the header)
    design = st.art / "designs" / f"{slug}.md"
    design_text = read(design)
    if not st.spec_approved(slug):
        probs.append(f"- artifacts/specs/{slug}.md with `**Status:** approved` (after the user approves it)")
    if full:
        if not design_text:
            probs.append(f"- artifacts/designs/{slug}.md — profile {profile} needs a DESIGN (load `wf:write-design`), lint-clean and approved")
        elif not lint.is_v2(design_text):
            probs.append(f"- artifacts/designs/{slug}.md must use the DESIGN v2 template (`- **Template:** v2`) so it can be linted")
        elif not re.search(r"\*\*Status:\*\*\s*`?approved", design_text, re.IGNORECASE):
            probs.append(f"- DESIGN artifacts/designs/{slug}.md with `**Status:** approved` (after the user approves it)")
    kinds = ("spec", "design") if full else ("spec",)
    probs += lint_problem(lint, st, slug, (("research",) if research else ()) + kinds, "research/spec-lint" if research else "spec-lint")
    if full:
        review = read(st.art / "reviews" / f"{slug}-spec-review.md")
        if not review:
            probs.append(f"- an artifact review: artifacts/reviews/{slug}-spec-review.md is missing — load `wf:artifact-review` (the user can type /wf:review-spec)")
        else:
            hashes = {r.get("artifact", ""): r.get("content sha256", "") for r in table_rows(lint, section(review, "Reviewed artifacts"))}
            for kind, path in (("SPEC", st.art / "specs" / f"{slug}.md"), ("DESIGN", design)):
                if not path.exists():
                    continue
                key = path.relative_to(st.root).as_posix()
                if hashes.get(key) != lint.content_hash(read(path)):
                    probs.append(f"- the artifact review is stale or missing for {kind} {key} (it changed after review) — load `wf:artifact-review` for it (the user can type /wf:review-spec)")
            for r in table_rows(lint, section(review, "Findings")):
                rid, sev, status = r.get("id", ""), r.get("severity", "").strip("*_ ").lower(), r.get("status", "").strip("*_ ").lower()
                if sev in ("major", "minor") or status == "fixed":  # any other severity counts as a blocker
                    continue
                if status == "accepted" and st.accepted(slug, rid, finding_fingerprint(r)):
                    continue
                why = "is marked accepted, but the user never typed" if status == "accepted" else "is open; fix it, or the user types"
                probs.append(f"- blocker {rid} ({r.get('rule', '')}: {r.get('finding', '')[:80]}) {why} `accept finding: {rid} <reason>`")
    return probs


def emit(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))


# ---------------------------------------------------------------- events


def pre_tool(payload, st):
    if payload.get("tool_name") not in EDIT_TOOLS:
        return
    ti = payload.get("tool_input") or {}
    raw = ti.get("file_path") or ti.get("notebook_path")
    if not raw:
        return
    cwd = payload.get("cwd") or os.getcwd()
    target = pathlib.Path(os.path.realpath(os.path.join(cwd, raw)))
    try:
        rel = target.relative_to(st.root).as_posix()
    except ValueError:
        return  # outside the repo

    def deny(msg):
        emit({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": msg}})

    low = rel.casefold()  # APFS and NTFS ignore case: artifacts/.WF is artifacts/.wf
    if low.startswith(STATE_DIR) and low not in STATE_WRITABLE:
        return deny(
            f"wf: `{rel}` is gate state. Waivers count only when the user types `skip grill: …` or "
            "`skip gate: …` in a prompt; the hook records them. Ask the user instead of writing this file."
        )
    if rel.startswith(FREE_PREFIXES) or rel in FREE_FILES:
        return
    if st.waivers("gate", session=payload.get("session_id")):
        return

    slug = st.slug()
    if not slug:
        return deny(
            f"wf edit gate: `{rel}` is outside artifacts/ and this repo has no current task "
            "(artifacts/.wf/current is empty). Start `/wf:feature` or `/wf:bug` so a slug is set, "
            "or `/wf:status <slug>` to resume one. For a trivial edit the user can type `skip gate: <reason>`."
        )
    if st.root_cause(slug):
        return
    discovered = st.qa_answered(slug) or st.waiver_typed(slug)
    spec_text = read(st.art / "specs" / f"{slug}.md")
    missing = []
    if not discovered:
        missing.append(
            f"- an answered **Q&A log** in artifacts/research/{slug}.md, or a **Waiver** whose User text the user really typed (`skip grill: …`)"
        )
    v2_research = research_v2(st, slug)
    if "**Template:**" in spec_text and load_lint().is_v2(spec_text):
        missing += v2_problems(st, slug, spec_text, research=v2_research)  # one lint call: no duplicate findings
    else:
        if v2_research:
            missing += research_problems(st, slug)
        if not st.spec_approved(slug):
            missing.append(f"- artifacts/specs/{slug}.md with `**Status:** approved` (after the user approves it)")
    if not missing:
        return
    deny(
        f"wf edit gate: `{rel}` is production code and task `{slug}` has not passed its gate.\nMissing:\n"
        + "\n".join(missing)
        + f"\nFor a bug instead: fill `## Root cause` in artifacts/research/{slug}-bug.md with the confirmed cause."
        "\nEscape for a trivial edit: the user types `skip gate: <reason>`. Do not write the file through Bash."
    )


def prompt(payload, st):
    text = payload.get("prompt") or payload.get("user_prompt") or ""
    rows = []
    for m in WAIVER_RE.finditer(text):
        kind = m.group(1).lower()
        if is_placeholder(m.group(2)):
            continue
        full = f"skip {kind}: {m.group(2).strip()}"
        row = {"time": _now(), "session_id": payload.get("session_id"), "kind": kind, "text": full}
        st.log_waiver(row)
        rows.append(row)
    slug = ""
    for m in ACCEPT_RE.finditer(text):
        why = m.group(2).strip()
        if not why or is_placeholder(why) or "<" in why:
            continue
        slug = slug or st.slug()
        rid = m.group(1).upper()
        if not slug:
            found = []
        elif rid.startswith("I"):
            found = interview_gaps(load_lint(), st, slug)
        else:
            _, found = review_findings(load_lint(), st, slug)
        match = next((r for r in found if r.get("id", "").upper() == rid), None)
        full = f"accept finding: {rid} {why}"
        row = {"time": _now(), "session_id": payload.get("session_id"), "kind": "accept", "finding": rid, "slug": slug,
               "fingerprint": finding_fingerprint(match) if match else None, "text": full}
        st.log_waiver(row)
        rows.append(row)
    if not rows:
        return
    notes = []
    for r in rows:
        gap = r["kind"] == "accept" and r["finding"].startswith("I")
        if r["kind"] == "accept" and not r["fingerprint"]:
            where = "interview-review.md `## Gaps`" if gap else "spec-review.md"
            notes.append(
                f"The user typed `{r['text']}`, but {r['finding']} was not found in artifacts/reviews/{r['slug']}-{where}, "
                "so the acceptance does not count. Record it first, then ask the user to type it again."
            )
        elif gap:
            notes.append(
                f"The user typed `{r['text']}` for task `{r['slug']}`. In artifacts/reviews/{r['slug']}-interview-review.md set "
                f"{r['finding']} to `accepted` and add a row under `## Accepted gaps` with this exact user text. "
                "Do not reword that gap's Area or Gap text afterwards: the acceptance is bound to them."
            )
        elif r["kind"] == "accept":
            notes.append(
                f"The user typed `{r['text']}` for task `{r['slug']}`. In artifacts/reviews/{r['slug']}-spec-review.md set "
                f"{r['finding']} to `accepted` and add a row under `## Accepted findings` with this exact user text. "
                "Do not reword that finding's Rule or Finding text afterwards: the acceptance is bound to them."
            )
        elif r["kind"] == "gate":
            notes.append(f"The user typed `{r['text']}`. The edit gate is open for this session; record the reason in the run log.")
        else:
            notes.append(
                f"The user typed `{r['text']}`. Write it under `## Waiver` in the research file with this exact **User text**, "
                "list the accepted assumptions, and log the waiver in the run log."
            )
    emit({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "\n".join(notes)}})


def session_start(payload, st):
    router = read(PLUGIN_ROOT / "hooks" / "router.md").replace("${CLAUDE_PLUGIN_ROOT}", str(PLUGIN_ROOT))
    status = ["", "## Now", ""]
    slug = st.slug()
    if slug:
        status.append(f"Current task: `{slug}`")
        log = section(read(st.art / "reviews" / f"{slug}-run-log.md"), "Status")
        table = [l for l in log.splitlines() if l.startswith("|")]
        if table:
            status += ["", f"Phase table from artifacts/reviews/{slug}-run-log.md:", "", *table]
        else:
            status.append(f"No run log yet at artifacts/reviews/{slug}-run-log.md.")
        handoffs = sorted((st.art / "handoffs").glob(f"{slug}*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        if handoffs:
            status.append(f"\nLatest handoff: {handoffs[0].relative_to(st.root).as_posix()}")
    else:
        logs = sorted((st.art / "reviews").glob("*-run-log.md"), key=lambda p: p.stat().st_mtime, reverse=True)[:5]
        names = ", ".join(f"`{p.name[: -len('-run-log.md')]}`" for p in logs) or "none"
        status.append(f"No current task (artifacts/.wf/current is empty). Recent run logs: {names}.")
    ctx = router + "\n".join(status) + "\n"
    if len(ctx) > CONTEXT_CAP:
        ctx = ctx[: CONTEXT_CAP - 40] + "\n…(truncated; run /wf:status)\n"
    emit({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}})


def last_assistant_text(payload):
    if payload.get("last_assistant_message"):
        return str(payload["last_assistant_message"])
    path = payload.get("transcript_path")
    if not path or not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    for line in reversed(lines):
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if obj.get("type") != "assistant":
            continue
        content = (obj.get("message") or {}).get("content")
        if isinstance(content, str):
            return content
        texts = [c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text"]
        if texts:
            return "\n".join(texts)
    return ""


def claims_done(text):
    """True when some claim word is not negated earlier in its own sentence."""
    for m in CLAIM_RE.finditer(text):
        sentence_start = max(text.rfind(c, 0, m.start()) for c in ".!?\n") + 1
        if not NEGATION_RE.search(text[sentence_start:m.start()]):
            return True
    return False


def last_code_commit_after(root, since):
    """Unix time of the newest commit touching files outside artifacts/, if newer than `since`."""
    out = git(root, "log", "-1", "--format=%ct", "--", ".", ":(exclude)artifacts")
    if out and out.strip().isdigit() and int(out.strip()) > since:
        return int(out.strip())
    return None


def changed_outside_artifacts(root):
    out = git(root, "status", "--porcelain", "-z", "-uall")
    if not out:
        return []
    items = out.split("\0")
    paths, i = [], 0
    while i < len(items):
        entry = items[i]
        i += 1
        if len(entry) < 4:
            continue
        status, path = entry[:2], entry[3:]
        if "R" in status or "C" in status:
            i += 1  # skip the rename source
        if not path.startswith("artifacts/"):
            paths.append(root / path)
    return paths


def stop(payload, st):
    if payload.get("stop_hook_active"):
        return
    slug = st.slug()
    if not slug or not claims_done(last_assistant_text(payload)):
        return
    changed = [p for p in changed_outside_artifacts(st.root) if p.exists()]
    times = [p.stat().st_mtime for p in changed]
    committed = last_code_commit_after(st.root, (st.art / ".wf" / "current").stat().st_mtime)
    if committed:
        times.append(committed)
    if not times:
        return
    newest = max(times)
    verify = st.art / "reviews" / f"{slug}-verify.md"
    if verify.exists() and verify.stat().st_mtime >= newest:
        return
    state = "is older than the latest code change" if verify.exists() else "does not exist"
    emit({
        "decision": "block",
        "reason": (
            f"wf done gate: the last message claims the work is done, but artifacts/reviews/{slug}-verify.md {state} "
            f"(code outside artifacts/ changed after the task started). Load `wf:verify`, run the checks, and fill the "
            "acceptance evidence table — or say plainly that the work is not verified yet."
        ),
    })


def _now():
    import datetime

    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


HANDLERS = {"session-start": session_start, "prompt": prompt, "pre-tool": pre_tool, "stop": stop}


def main(argv):
    event = argv[1] if len(argv) > 1 else ""
    try:
        handler = HANDLERS[event]
        payload = json.loads(sys.stdin.read() or "{}")
        st = State(repo_root(payload.get("cwd") or os.getcwd()))
        if st.active:
            handler(payload, st)
        return 0
    except Exception as exc:  # fail open: a hook bug must not lock the session
        sys.stderr.write(f"wf hook ({event}): internal error, gate skipped: {type(exc).__name__}: {exc}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
