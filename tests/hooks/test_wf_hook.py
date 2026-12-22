"""Tests for hooks/wf_hook.py. Run: python3 -m unittest discover -s tests/hooks -v"""

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

KIT = pathlib.Path(__file__).resolve().parents[2]
HOOK = KIT / "hooks" / "wf_hook.py"

SPEC_APPROVED = "# SPEC: x\n\n- **Status:** approved\n"
SPEC_DRAFT = "# SPEC: x\n\n- **Status:** draft\n"
RESEARCH_QA = "# Research\n\n## Q&A log\n\n### Q1. Which db?\n\n**A:** Postgres.\n"
RESEARCH_PLACEHOLDER = "# Research\n\n## Q&A log\n\n### Q1. `<question>`\n\n**A:** `<answer>`\n"
RESEARCH_WAIVER = (
    "# Research\n\n## Waiver\n\n- **User text:** skip grill: assume REST and Postgres\n"
    "- **Assumptions accepted:** REST\n"
)
BUG_FILLED = "# Bug\n\n## Root cause\n\nNull user id from session cache (H1 confirmed by log line 42).\n\n## Fix\n"
BUG_EMPTY = "# Bug\n\n## Root cause\n\n`<The confirmed cause>`\n\n## Fix\n"
RUN_LOG = (
    "# Run log: x\n\n## Status\n\n| Phase | Skill | Entry command | Status | Notes |\n"
    "|---|---|---|---|---|\n| discover | `discover` | `/wf:feature` | done | |\n"
    "| implement | `implement` | | todo | |\n\n## Entries\n"
)


class Repo:
    def __init__(self, artifacts=True):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.name", "t"], check=True)
        (self.root / "README.md").write_text("x\n")
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True)
        subprocess.run(["git", "-C", str(self.root), "commit", "-qm", "init"], check=True)
        if artifacts:
            for d in ("research", "specs", "reviews"):
                (self.root / "artifacts" / d).mkdir(parents=True, exist_ok=True)

    def write(self, rel, text, mtime=None):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        if mtime is not None:
            os.utime(p, (mtime, mtime))
        return p

    def current(self, slug):
        self.write("artifacts/.wf/current", slug + "\n")

    def waiver(self, kind, text, session="s1"):
        p = self.root / "artifacts" / ".wf" / "waivers.log"
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a") as f:
            f.write(json.dumps({"time": "t", "session_id": session, "kind": kind, "text": text}) + "\n")

    def close(self):
        self.tmp.cleanup()


def run(event, payload, root):
    payload = {"session_id": "s1", "cwd": str(root), **payload}
    env = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(KIT)}
    start = time.monotonic()
    p = subprocess.run(
        [sys.executable, str(HOOK), event],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
    )
    p.elapsed = time.monotonic() - start
    p.json = json.loads(p.stdout) if p.stdout.strip() else None
    return p


def edit(root, path, tool="Edit", **extra):
    key = "notebook_path" if tool == "NotebookEdit" else "file_path"
    return run(
        "pre-tool",
        {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {key: str(path), **extra}},
        root,
    )


def denied(p):
    return bool(p.json) and p.json["hookSpecificOutput"]["permissionDecision"] == "deny"


def reason(p):
    return p.json["hookSpecificOutput"]["permissionDecisionReason"]


class EditGate(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.src = self.r.root / "src" / "app.py"

    def tearDown(self):
        self.r.close()

    def test_inert_without_artifacts(self):
        r = Repo(artifacts=False)
        try:
            p = edit(r.root, r.root / "src" / "app.py")
            self.assertEqual(p.returncode, 0)
            self.assertIsNone(p.json)
        finally:
            r.close()

    def test_no_current_task_denies_with_escape(self):
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("/wf:feature", reason(p))
        self.assertIn("skip gate:", reason(p))

    def test_allow_list(self):
        for rel in ("artifacts/specs/x.md", "GLOSSARY.md", "docs/adr/0001-x.md", "artifacts/.wf/current"):
            p = edit(self.r.root, self.r.root / rel, tool="Write")
            self.assertFalse(denied(p), rel)

    def test_outside_repo_allowed(self):
        with tempfile.TemporaryDirectory() as other:
            p = edit(self.r.root, pathlib.Path(other) / "notes.txt", tool="Write")
            self.assertFalse(denied(p))

    def test_relative_path_resolved_against_cwd(self):
        p = edit(self.r.root, "src/app.py")
        self.assertTrue(denied(p))

    def test_qa_but_spec_not_approved(self):
        self.r.current("x")
        self.r.write("artifacts/research/x.md", RESEARCH_QA)
        self.r.write("artifacts/specs/x.md", SPEC_DRAFT)
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("approved", reason(p))

    def test_qa_and_approved_spec_allows(self):
        self.r.current("x")
        self.r.write("artifacts/research/x.md", RESEARCH_QA)
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        for tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
            self.assertFalse(denied(edit(self.r.root, self.src, tool=tool)), tool)

    def test_placeholder_answer_does_not_count(self):
        self.r.current("x")
        self.r.write("artifacts/research/x.md", RESEARCH_PLACEHOLDER)
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("Q&A", reason(p))

    def test_waiver_counts_only_when_user_typed_it(self):
        self.r.current("x")
        self.r.write("artifacts/research/x.md", RESEARCH_WAIVER)
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        self.assertTrue(denied(edit(self.r.root, self.src)))
        self.r.waiver("grill", "skip grill: assume REST and Postgres")
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_waiver_needs_exact_text(self):
        self.r.current("x")
        self.r.write("artifacts/research/x.md", "# R\n\n## Waiver\n\n- **User text:** g\n")
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        self.r.waiver("grill", "skip grill: use sqlite for the toy", session="old")
        self.assertTrue(denied(edit(self.r.root, self.src)))

    def test_state_protection_ignores_case(self):
        p = edit(self.r.root, self.r.root / "artifacts" / ".WF" / "waivers.log", tool="Write")
        self.assertTrue(denied(p))

    def test_non_utf8_artifact_still_gated(self):
        self.r.current("x")
        (self.r.root / "artifacts" / "research" / "x.md").write_bytes(b"# R\n\nCaf\xe9\n\n## Q&A log\n\n### Q1\n\n**A:** `<answer>`\n")
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p), p.stderr)

    def test_bug_root_cause(self):
        self.r.current("b")
        self.r.write("artifacts/research/b-bug.md", BUG_EMPTY)
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("Root cause", reason(p))
        self.r.write("artifacts/research/b-bug.md", BUG_FILLED)
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_skip_gate_is_per_session(self):
        self.r.waiver("gate", "skip gate: typo in footer", session="other")
        self.assertTrue(denied(edit(self.r.root, self.src)))
        self.r.waiver("gate", "skip gate: typo in footer", session="s1")
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_state_files_protected(self):
        for rel in ("artifacts/.wf/waivers.log", "artifacts/.wf/gate-x"):
            p = edit(self.r.root, self.r.root / rel, tool="Write")
            self.assertTrue(denied(p), rel)
            self.assertIn("user types", reason(p))

    def test_other_tools_ignored(self):
        p = run("pre-tool", {"tool_name": "Read", "tool_input": {"file_path": str(self.src)}}, self.r.root)
        self.assertIsNone(p.json)

    def test_internal_error_fails_open(self):
        (self.r.root / "artifacts" / ".wf" / "current").mkdir(parents=True)
        p = edit(self.r.root, self.src)
        self.assertFalse(denied(p))
        self.assertNotEqual(p.returncode, 2)
        self.assertIn("wf hook", p.stderr)

    def test_fast(self):
        self.r.current("x")
        self.r.write("artifacts/research/x.md", RESEARCH_QA)
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        p = edit(self.r.root, self.src)
        self.assertLess(p.elapsed, 5.0)



EXAMPLE = KIT / "templates" / "examples"
EX = "team-invites"
_spec = __import__("importlib.util").util.spec_from_file_location("spec_lint", KIT / "scripts" / "spec_lint.py")
spec_lint = __import__("importlib.util").util.module_from_spec(_spec)
_spec.loader.exec_module(spec_lint)


class V2Gate(unittest.TestCase):
    """FR7 + FR13: v2 SPEC lint, DESIGN for standard/full, current review without open blockers."""

    def setUp(self):
        self.r = Repo()
        self.src = self.r.root / "src" / "app.py"
        self.r.current(EX)
        for kind in ("research", "specs", "designs"):  # the example is a v2 interview (SPEC says Interview: v2)
            self.r.write(f"artifacts/{kind}/{EX}.md", (EXAMPLE / kind / f"{EX}.md").read_text(encoding="utf-8"))
        self.r.write(f"artifacts/reviews/{EX}-interview-review.md",
                     (EXAMPLE / "reviews" / f"{EX}-interview-review.md").read_text(encoding="utf-8"))
        self.review()

    def tearDown(self):
        self.r.close()

    def text(self, kind):
        return (self.r.root / "artifacts" / kind / f"{EX}.md").read_text(encoding="utf-8")

    def replace(self, kind, old, new):
        t = self.text(kind)
        self.assertIn(old, t)
        self.r.write(f"artifacts/{kind}/{EX}.md", t.replace(old, new))

    def review(self, findings="", kinds=("specs", "designs")):
        rows = "".join(
            f"| artifacts/{k}/{EX}.md | {spec_lint.content_hash(self.text(k))} |\n"
            for k in kinds if (self.r.root / "artifacts" / k / f"{EX}.md").exists()
        )
        self.r.write(
            f"artifacts/reviews/{EX}-spec-review.md",
            "# Spec review: x\n\n- **Slug:** `team-invites`\n- **Template:** v2\n\n"
            "## Reviewed artifacts\n\n| Artifact | Content sha256 |\n|----------|----------------|\n" + rows +
            "\n## Findings\n\n| ID | Severity | Rule | Location | Finding | Evidence | Suggested fix | Status |\n"
            "|----|----------|------|----------|---------|----------|---------------|--------|\n" + findings,
        )

    def user_accepts(self, text):
        return run("prompt", {"hook_event_name": "UserPromptSubmit", "prompt": text}, self.r.root)

    def test_clean_reviewed_example_allows(self):
        p = edit(self.r.root, self.src)
        self.assertFalse(denied(p), p.stdout)

    def test_spec_lint_findings_deny(self):
        self.replace("specs", "Workspace owners cannot add", "`<who>` cannot add")
        self.review()
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("[placeholder]", reason(p))
        self.assertIn("spec_lint.py", reason(p))

    def test_findings_capped_at_eight(self):
        self.replace("specs", "| Must | Q2, Q6 | UC1 |", "| Must | `<q>` | `<uc>` |")
        self.replace("specs", "Workspace owners cannot add teammates themselves. They open", "`<a>` `<b>` `<c>` `<d>` `<e>` `<f>` `<g>` `<h>` `<i>`")
        self.review()
        p = edit(self.r.root, self.src)
        self.assertLessEqual(reason(p).count("] "), 8)
        self.assertIn("more", reason(p))

    def test_standard_needs_design(self):
        (self.r.root / "artifacts" / "designs" / f"{EX}.md").unlink()
        self.review(kinds=("specs",))
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn(f"artifacts/designs/{EX}.md", reason(p))

    def test_design_draft_denies(self):
        self.replace("designs", "- **Status:** approved", "- **Status:** draft")
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("DESIGN", reason(p))

    def test_design_lint_findings_deny(self):
        self.replace("designs", "A new `invitations` table", "A new `<table>` table")
        self.review()
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("designs/team-invites.md", reason(p))
        self.assertIn("[placeholder]", reason(p))

    def test_review_stale_after_design_edit(self):
        self.replace("designs", "30 invites per workspace per hour", "40 invites per workspace per hour")
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("stale", reason(p))
        self.assertIn("DESIGN", reason(p))

    def test_design_must_be_v2(self):
        self.replace("designs", "- **Template:** v2\n", "")
        self.review()
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("Template:** v2", reason(p))

    def test_lite_needs_no_design_or_review(self):
        self.replace("specs", "- **Profile:** standard", "- **Profile:** lite")
        self.replace("research", "- **Profile:** standard", "- **Profile:** lite")
        (self.r.root / "artifacts" / "designs" / f"{EX}.md").unlink()
        (self.r.root / "artifacts" / "reviews" / f"{EX}-spec-review.md").unlink()
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_review_missing_denies(self):
        (self.r.root / "artifacts" / "reviews" / f"{EX}-spec-review.md").unlink()
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("missing", reason(p))
        self.assertIn("/wf:review-spec", reason(p))

    def test_review_stale_after_spec_edit(self):
        self.replace("specs", "expires 7 days after", "expires 8 days after")
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("stale", reason(p))

    def test_approving_does_not_stale_the_review(self):
        self.replace("specs", "- **Status:** approved", "- **Status:** draft")
        self.replace("specs", "- **Approved by:** Example Owner", "- **Approved by:** `<name>`")
        self.review()
        self.replace("specs", "- **Status:** draft", "- **Status:** approved")
        self.replace("specs", "- **Approved by:** `<name>`", "- **Approved by:** Example Owner")
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_open_blocker_denies(self):
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | dropped Q4 | Q4 | add FR | open |\n"
                    "| R2 | major | RQ-AMB | specs:12 | vague | — | fix | open |\n")
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("R1", reason(p))
        self.assertNotIn("R2", reason(p))

    def test_bold_or_unknown_severity_fails_closed(self):
        self.review("| R1 | **blocker** | RQ-TRACE | specs:10 | x | Q4 | fix | open |\n"
                    "| R2 | critical | RQ-AMB | specs:12 | y | Q4 | fix | open |\n")
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("R1", reason(p))
        self.assertIn("R2", reason(p))

    def test_escaped_pipe_in_finding_text(self):
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | a \\| b | Q4 | fix | fixed |\n")
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_fixed_blocker_allows(self):
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | dropped Q4 | Q4 | add FR | fixed |\n")
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_self_accepted_blocker_denies(self):
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | dropped Q4 | Q4 | add FR | accepted |\n")
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("accept finding: R1", reason(p))

    def test_user_accepted_blocker_allows(self):
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | dropped Q4 | Q4 | add FR | accepted |\n")
        self.user_accepts("accept finding: R1 out of scope this sprint")
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_accept_for_another_task_does_not_count(self):
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | dropped Q4 | Q4 | add FR | accepted |\n")
        self.r.current("other-task")
        self.user_accepts("accept finding: R1 out of scope this sprint")
        self.r.current(EX)
        self.assertTrue(denied(edit(self.r.root, self.src)))

    def test_accept_does_not_carry_to_a_reused_id(self):
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | dropped Q4 | Q4 | add FR | accepted |\n")
        self.user_accepts("accept finding: R1 out of scope this sprint")
        self.review("| R1 | blocker | RQ-CONS | specs:20 | BR2 contradicts EC5 | BR2 | reword | accepted |\n")
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("accept finding: R1", reason(p))

    def test_accept_before_the_finding_exists_does_not_count(self):
        self.user_accepts("accept finding: R1 whatever comes")
        self.review("| R1 | blocker | RQ-TRACE | specs:10 | dropped Q4 | Q4 | add FR | accepted |\n")
        self.assertTrue(denied(edit(self.r.root, self.src)))

    def test_example_review_opens_gate(self):
        """The worked example's review file is current for the worked example SPEC + DESIGN."""
        self.r.write(f"artifacts/reviews/{EX}-spec-review.md", (EXAMPLE / "reviews" / f"{EX}-spec-review.md").read_text(encoding="utf-8"))
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_v1_spec_keeps_old_rule(self):
        self.r.write(f"artifacts/specs/{EX}.md", SPEC_APPROVED)
        (self.r.root / "artifacts" / "reviews" / f"{EX}-spec-review.md").unlink()
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_lint_crash_fails_open(self):
        with tempfile.TemporaryDirectory() as plug:
            shutil.copytree(KIT / "hooks", pathlib.Path(plug) / "hooks")
            (pathlib.Path(plug) / "scripts").mkdir()
            (pathlib.Path(plug) / "scripts" / "spec_lint.py").write_text("raise RuntimeError('boom')\n")
            payload = {"session_id": "s1", "cwd": str(self.r.root), "tool_name": "Edit", "tool_input": {"file_path": str(self.src)}}
            p = subprocess.run([sys.executable, str(pathlib.Path(plug) / "hooks" / "wf_hook.py"), "pre-tool"],
                               input=json.dumps(payload), capture_output=True, text=True,
                               env={**os.environ, "CLAUDE_PLUGIN_ROOT": plug})
            self.assertEqual("", p.stdout)
            self.assertIn("boom", p.stderr)
            self.assertNotEqual(2, p.returncode)

    def test_v2_gate_fast(self):
        p = edit(self.r.root, self.src)
        self.assertLess(p.elapsed, 5.0)


RFIX = KIT / "tests" / "lint" / "fixtures" / "research"
_tl = __import__("importlib.util").util.spec_from_file_location("test_spec_lint_mod", KIT / "tests" / "lint" / "test_spec_lint.py")
_tlm = __import__("importlib.util").util.module_from_spec(_tl)
_tl.loader.exec_module(_tlm)
LITE_SPEC_APPROVED = (_tlm.LITE_SPEC.replace("- **Status:** draft", "- **Status:** approved")
                      .replace("- **Approved by:** `<name>`", "- **Approved by:** Example Owner, 2026-12-02"))


def drop_area(text, area):
    """Remove every Q entry tagged only with `area`."""
    out, parts = [], text.split("### Q")
    out.append(parts[0])
    for part in parts[1:]:
        if f"**Area:** {area}\n" not in part:
            out.append(part)
    return "### Q".join(out)


class ResearchGate(unittest.TestCase):
    """T3 / FR4: code edits on a task with v2 research wait for a clean research lint."""

    def setUp(self):
        self.r = Repo()
        self.src = self.r.root / "src" / "app.py"

    def tearDown(self):
        self.r.close()

    def standard_task(self, research, gaps=None):
        """team-invites: approved v2 SPEC + DESIGN + current review; v2 research from the standard fixture;
        an interview review whose Gaps rows are `gaps` (None = no interview review file)."""
        self.r.current(EX)
        if gaps is not None:
            self.interview_review(gaps)
        for kind in ("specs", "designs"):
            self.r.write(f"artifacts/{kind}/{EX}.md", (EXAMPLE / kind / f"{EX}.md").read_text(encoding="utf-8"))
        self.r.write(f"artifacts/research/{EX}.md", research.replace("`share-note`", f"`{EX}`"))
        rows = "".join(
            f"| artifacts/{k}/{EX}.md | {spec_lint.content_hash((self.r.root / 'artifacts' / k / f'{EX}.md').read_text(encoding='utf-8'))} |\n"
            for k in ("specs", "designs"))
        self.r.write(f"artifacts/reviews/{EX}-spec-review.md",
                     "# Spec review: x\n\n- **Slug:** `team-invites`\n- **Template:** v2\n\n"
                     "## Reviewed artifacts\n\n| Artifact | Content sha256 |\n|----------|----------------|\n" + rows +
                     "\n## Findings\n\n| ID | Severity | Rule | Location | Finding | Evidence | Suggested fix | Status |\n"
                     "|----|----------|------|----------|---------|----------|---------------|--------|\n")

    def std(self):
        return (RFIX / "standard.md").read_text(encoding="utf-8")

    def interview_review(self, gaps):
        rows = "".join(f"| {g[0]} | IV-THIN | {g[1]} | {g[2]} | e | q? | {g[3]} | {g[4]} |\n" for g in gaps)
        out = "".join(f"| {g[0]} | IV-THIN | {g[1]} | {g[2]} | e | q? |\n" for g in gaps) or "No interview gaps.\n"
        self.r.write(f"artifacts/reviews/{EX}-interview-review.md",
                     f"# Interview review\n\n- **Slug:** `{EX}`\n- **Last Q at review:** Q11\n\n## Gaps\n\n"
                     "| ID | Rule | Area | Gap | Evidence | Suggested question | Closed by | Status |\n|---|---|---|---|---|---|---|---|\n"
                     + rows + "\n## Accepted gaps\n\n| ID | User text |\n|---|---|\n\n"
                     "## Reviewer output\n\nLast Q read: Q11\n\n" + out)

    def prompt(self, text):
        return run("prompt", {"hook_event_name": "UserPromptSubmit", "prompt": text}, self.r.root)

    def accepts(self):
        p = self.r.root / "artifacts" / ".wf" / "waivers.log"
        return [json.loads(l) for l in p.read_text().splitlines() if '"accept"' in l] if p.exists() else []

    def test_no_interview_review_denies(self):  # TC-T4.13, AC-FR14.1
        self.standard_task(self.std())
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("interview review missing", reason(p))
        self.assertEqual(1, reason(p).count("interview review missing"))

    def test_open_gap_denies_with_accept_hint(self):  # TC-T4.14, AC-FR14.2
        self.standard_task(self.std(), gaps=[("I2", "nfr", "no load target", "", "open")])
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("`accept finding: I2", reason(p))

    def test_agent_accept_denies(self):  # TC-T4.15, AC-FR14.4
        self.standard_task(self.std(), gaps=[("I2", "nfr", "no load target", "", "accepted")])
        self.assertTrue(denied(edit(self.r.root, self.src)))

    def test_user_accept_allows(self):  # TC-T4.11, AC-FR14.3
        self.standard_task(self.std(), gaps=[("I2", "nfr", "no load target", "", "open")])
        p = self.prompt("accept finding: I2 out of scope this sprint")
        self.assertIn("interview-review.md", p.json["hookSpecificOutput"]["additionalContext"])
        self.assertIn("## Accepted gaps", p.json["hookSpecificOutput"]["additionalContext"])
        row = self.accepts()[-1]
        self.assertEqual(("I2", EX), (row["finding"], row["slug"]))
        self.assertEqual(spec_lint.fingerprint("nfr", "no load target"), row["fingerprint"])
        self.interview_review([("I2", "nfr", "no load target", "", "accepted")])
        p = edit(self.r.root, self.src)
        self.assertFalse(denied(p), p.stdout)

    def test_reworded_gap_reopens(self):  # TC-T4.8, AC-FR14.8
        self.standard_task(self.std(), gaps=[("I2", "nfr", "no load target", "", "open")])
        self.prompt("accept finding: I2 out of scope this sprint")
        self.interview_review([("I2", "nfr", "load target agreed", "", "accepted")])
        self.assertTrue(denied(edit(self.r.root, self.src)))

    def test_unknown_gap_not_found(self):  # TC-T4.9, AC-FR14.5
        self.standard_task(self.std(), gaps=[("I2", "nfr", "no load target", "", "open")])
        p = self.prompt("accept finding: I9 x")
        ctx = p.json["hookSpecificOutput"]["additionalContext"]
        self.assertIn("I9 was not found", ctx)
        self.assertIn("interview-review.md", ctx)
        self.assertIsNone(self.accepts()[-1]["fingerprint"])

    def test_old_r_accept_still_counts(self):  # T4 AC: an R9 accept logged before this change
        self.standard_task(self.std(), gaps=[])
        review = self.r.root / "artifacts" / "reviews" / f"{EX}-spec-review.md"
        review.write_text(review.read_text() + "| R9 | blocker | RQ-AC | FR1 | no negative AC | x | add | accepted |\n")
        self.assertTrue(denied(edit(self.r.root, self.src)))
        import hashlib
        old = hashlib.sha256("rq-ac|no negative ac".encode()).hexdigest()[:16]  # formula before deep-grill
        p = self.r.root / "artifacts" / ".wf" / "waivers.log"
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a") as f:
            f.write(json.dumps({"kind": "accept", "finding": "R9", "slug": EX, "fingerprint": old, "text": "accept finding: R9 ok"}) + "\n")
        p = edit(self.r.root, self.src)
        self.assertFalse(denied(p), p.stdout)

    def test_clean_standard_research_allows(self):
        self.standard_task(self.std(), gaps=[])
        p = edit(self.r.root, self.src)
        self.assertFalse(denied(p), p.stdout)

    def test_missing_area_denies(self):  # TC-T3.1, AC-FR4.1
        self.standard_task(drop_area(self.std(), "edge"))
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("[coverage]", reason(p))
        self.assertIn("edge", reason(p))
        self.assertIn("spec_lint.py", reason(p))

    def test_v1_research_keeps_old_rule(self):  # TC-T3.2, AC-FR4.2
        self.r.current("x")
        self.r.write("artifacts/research/x.md", RESEARCH_QA)
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        self.assertFalse(denied(edit(self.r.root, self.src)))

    def test_lite_clean_allows(self):  # TC-T3.3
        self.r.current("empty-cart")
        self.r.write("artifacts/research/empty-cart.md", (RFIX / "lite.md").read_text(encoding="utf-8"))
        self.r.write("artifacts/specs/empty-cart.md", LITE_SPEC_APPROVED)
        p = edit(self.r.root, self.src)
        self.assertFalse(denied(p), p.stdout)

    def test_lint_crash_fails_open(self):  # TC-T3.4
        self.standard_task(drop_area(self.std(), "edge"))
        with tempfile.TemporaryDirectory() as plug:
            shutil.copytree(KIT / "hooks", pathlib.Path(plug) / "hooks")
            (pathlib.Path(plug) / "scripts").mkdir()
            (pathlib.Path(plug) / "scripts" / "spec_lint.py").write_text("raise RuntimeError('boom')\n")
            payload = {"session_id": "s1", "cwd": str(self.r.root), "tool_name": "Edit", "tool_input": {"file_path": str(self.src)}}
            p = subprocess.run([sys.executable, str(pathlib.Path(plug) / "hooks" / "wf_hook.py"), "pre-tool"],
                               input=json.dumps(payload), capture_output=True, text=True,
                               env={**os.environ, "CLAUDE_PLUGIN_ROOT": plug})
            self.assertEqual("", p.stdout)
            self.assertIn("boom", p.stderr)
            self.assertEqual(1, p.returncode)

    def test_lint_crash_on_research_path_fails_open(self):  # TC-T3.4, AC-FR4.3 — v1 SPEC, so only the new research path loads lint
        self.r.current("x")
        self.r.write("artifacts/research/x.md", drop_area(self.std(), "edge").replace("`share-note`", "`x`"))
        self.r.write("artifacts/specs/x.md", SPEC_APPROVED)
        self.assertTrue(denied(edit(self.r.root, self.src)))  # sanity: the research path denies with a working lint
        with tempfile.TemporaryDirectory() as plug:
            shutil.copytree(KIT / "hooks", pathlib.Path(plug) / "hooks")
            (pathlib.Path(plug) / "scripts").mkdir()
            (pathlib.Path(plug) / "scripts" / "spec_lint.py").write_text("raise RuntimeError('boom')\n")
            payload = {"session_id": "s1", "cwd": str(self.r.root), "tool_name": "Edit", "tool_input": {"file_path": str(self.src)}}
            p = subprocess.run([sys.executable, str(pathlib.Path(plug) / "hooks" / "wf_hook.py"), "pre-tool"],
                               input=json.dumps(payload), capture_output=True, text=True,
                               env={**os.environ, "CLAUDE_PLUGIN_ROOT": plug})
            self.assertEqual("", p.stdout)
            self.assertIn("boom", p.stderr)
            self.assertEqual(1, p.returncode)

    def test_untyped_waiver_lists_coverage(self):  # TC-T3.5, AC-FR3.11
        text = self.std()
        for area in ("roles", "flows", "rules", "data", "screens", "edge", "nfr", "scope", "constraints", "premortem"):
            text = drop_area(text, area)
        text += "\n## Waiver\n\n- **User text:** skip grill: prototype only\n- **Assumptions accepted:** defaults\n"
        self.standard_task(text)
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        self.assertIn("[coverage]", reason(p))
        self.r.waiver("grill", "skip grill: prototype only")
        p = edit(self.r.root, self.src)
        self.assertFalse(denied(p), p.stdout)

    def test_grill_me_with_spec(self):  # TC-T3.6, AC-FR15.2, DESIGN UC3
        text = self.std().replace("- **Mode:** discover", "- **Mode:** grill-me")
        for area in ("roles", "flows", "rules", "data", "screens", "edge", "nfr", "scope", "premortem"):
            text = drop_area(text, area)
        text = text.replace("**Area:** constraints\n\n", "")
        self.standard_task(text)
        p = edit(self.r.root, self.src)
        self.assertTrue(denied(p))
        why = reason(p)
        self.assertIn("[mode]", why)
        self.assertIn("[qa-area]", why)
        for rule in ("[coverage]", "[premortem]", "[interview-review]"):
            self.assertNotIn(rule, why)


class AcceptFinding(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.current(EX)
        self.log = self.r.root / "artifacts" / ".wf" / "waivers.log"

    def tearDown(self):
        self.r.close()

    def prompt(self, text):
        return run("prompt", {"hook_event_name": "UserPromptSubmit", "prompt": text}, self.r.root)

    def test_accept_logged_with_slug_and_id(self):
        p = self.prompt("accept finding: R3 seat limit check is out of scope for now")
        row = json.loads(self.log.read_text())
        self.assertEqual(("accept", "R3", EX), (row["kind"], row["finding"], row["slug"]))
        self.assertIsNone(row["fingerprint"])  # no review file yet: nothing to bind to
        self.assertIn("not found", p.json["hookSpecificOutput"]["additionalContext"])

    def test_accept_of_a_recorded_finding_is_bound(self):
        self.r.write(f"artifacts/reviews/{EX}-spec-review.md",
                     "# R\n\n## Findings\n\n| ID | Severity | Rule | Location | Finding | Evidence | Suggested fix | Status |\n"
                     "|---|---|---|---|---|---|---|---|\n| R3 | blocker | RQ-EDGE | specs:9 | no seat check | Q6 | add AC | open |\n")
        p = self.prompt("accept finding: R3 seat limit check is out of scope for now")
        row = json.loads(self.log.read_text())
        self.assertRegex(row["fingerprint"], r"^[0-9a-f]{16}$")
        self.assertIn("Accepted findings", p.json["hookSpecificOutput"]["additionalContext"])

    def test_pasted_or_placeholder_accept_ignored(self):
        self.prompt("the gate said: `accept finding: R<n> <reason>`")
        self.prompt("accept finding: R2 <reason>")
        self.prompt("accept finding: R2")
        self.assertFalse(self.log.exists())


class PromptWaiver(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.log = self.r.root / "artifacts" / ".wf" / "waivers.log"

    def tearDown(self):
        self.r.close()

    def prompt(self, text):
        return run("prompt", {"hook_event_name": "UserPromptSubmit", "prompt": text}, self.r.root)

    def test_skip_gate_logged(self):
        p = self.prompt("please fix it. skip gate: one-line typo")
        rows = [json.loads(l) for l in self.log.read_text().splitlines()]
        self.assertEqual(rows[0]["kind"], "gate")
        self.assertEqual(rows[0]["session_id"], "s1")
        self.assertEqual(rows[0]["text"], "skip gate: one-line typo")
        self.assertIn("skip gate", p.json["hookSpecificOutput"]["additionalContext"])

    def test_skip_grill_logged(self):
        self.prompt("skip grill: assume REST and Postgres")
        self.assertEqual(json.loads(self.log.read_text())["kind"], "grill")

    def test_pasted_deny_message_is_not_a_waiver(self):
        p = self.prompt("why did I get: For a trivial edit the user can type `skip gate: <reason>`?")
        self.assertIsNone(p.json)
        self.assertFalse(self.log.exists())

    def test_placeholder_reason_rejected(self):
        self.prompt("skip gate: <reason>")
        self.assertFalse(self.log.exists())

    def test_waiver_on_its_own_line(self):
        self.prompt("fix the footer\nskip gate: one-character typo")
        self.assertEqual(json.loads(self.log.read_text())["text"], "skip gate: one-character typo")

    def test_plain_prompt_ignored(self):
        p = self.prompt("add a login page")
        self.assertIsNone(p.json)
        self.assertFalse(self.log.exists())


class SessionStart(unittest.TestCase):
    def test_inert_without_artifacts(self):
        r = Repo(artifacts=False)
        try:
            p = run("session-start", {"hook_event_name": "SessionStart", "source": "startup"}, r.root)
            self.assertIsNone(p.json)
        finally:
            r.close()

    def test_router_and_status(self):
        r = Repo()
        try:
            r.current("x")
            r.write("artifacts/reviews/x-run-log.md", RUN_LOG)
            p = run("session-start", {"hook_event_name": "SessionStart", "source": "resume"}, r.root)
            ctx = p.json["hookSpecificOutput"]["additionalContext"]
            self.assertIn("wf workflow", ctx)
            self.assertIn("Current task: `x`", ctx)
            self.assertIn("| implement |", ctx)
            self.assertNotIn("${CLAUDE_PLUGIN_ROOT}", ctx)
            self.assertIn(str(KIT / "templates"), ctx)
            self.assertLessEqual(len(ctx), 10000)
            self.assertLess(p.elapsed, 5.0)
        finally:
            r.close()

    def test_no_current_task(self):
        r = Repo()
        try:
            p = run("session-start", {"hook_event_name": "SessionStart", "source": "startup"}, r.root)
            self.assertIn("No current task", p.json["hookSpecificOutput"]["additionalContext"])
        finally:
            r.close()


class DoneGate(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.current("x")
        self.transcript = self.r.root.parent / (self.r.root.name + "-t.jsonl")

    def tearDown(self):
        self.transcript.unlink(missing_ok=True)
        self.r.close()

    def stop(self, text, active=False, use_key=False, omit_active=False):
        payload = {"hook_event_name": "Stop"}
        if not omit_active:
            payload["stop_hook_active"] = active
        if use_key:
            payload["last_assistant_message"] = text
        else:
            msg = {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}
            self.transcript.write_text(json.dumps({"type": "user", "message": {"content": "hi"}}) + "\n" + json.dumps(msg) + "\n")
            payload["transcript_path"] = str(self.transcript)
        return run("stop", payload, self.r.root)

    def blocked(self, p):
        return bool(p.json) and p.json.get("decision") == "block"

    def test_done_claim_without_verify_blocks(self):
        self.r.write("src/app.py", "print(1)\n")
        p = self.stop("All done — the feature is complete.")
        self.assertTrue(self.blocked(p))
        self.assertIn("verify", p.json["reason"])

    def test_vietnamese_claim(self):
        self.r.write("src/app.py", "print(1)\n")
        self.assertTrue(self.blocked(self.stop("Đã xong phần login.", use_key=True)))

    def test_stop_hook_active_never_blocks(self):
        self.r.write("src/app.py", "print(1)\n")
        self.assertFalse(self.blocked(self.stop("Done.", active=True)))

    def test_no_claim(self):
        self.r.write("src/app.py", "print(1)\n")
        self.assertFalse(self.blocked(self.stop("I need one more answer before continuing.")))

    def test_fresh_verify_passes(self):
        now = time.time()
        self.r.write("src/app.py", "print(1)\n", mtime=now - 60)
        self.r.write("artifacts/reviews/x-verify.md", "# Verify\n", mtime=now)
        self.assertFalse(self.blocked(self.stop("Done.")))

    def test_stale_verify_blocks(self):
        now = time.time()
        self.r.write("artifacts/reviews/x-verify.md", "# Verify\n", mtime=now - 60)
        self.r.write("src/app.py", "print(1)\n", mtime=now)
        self.assertTrue(self.blocked(self.stop("Done.")))

    def test_pass_and_fixed_claims(self):
        self.r.write("src/app.py", "print(1)\n")
        for text in ("Tests pass.", "Fixed the login redirect.", "Checks pass, ready."):
            self.assertTrue(self.blocked(self.stop(text, omit_active=True)), text)

    def test_stop_fast(self):
        self.r.write("src/app.py", "print(1)\n")
        self.assertLess(self.stop("Done.").elapsed, 5.0)

    def test_negated_claim_does_not_block(self):
        self.r.write("src/app.py", "print(1)\n")
        self.assertFalse(self.blocked(self.stop("I have not finished yet; tests still fail.")))
        self.assertFalse(self.blocked(self.stop("Chưa xong, còn 2 test đỏ.", use_key=True)))

    def test_committed_change_without_verify_blocks(self):
        cur = self.r.root / "artifacts" / ".wf" / "current"
        os.utime(cur, (time.time() - 120, time.time() - 120))
        self.r.write("src/app.py", "print(1)\n")
        subprocess.run(["git", "-C", str(self.r.root), "add", "src"], check=True)
        subprocess.run(["git", "-C", str(self.r.root), "commit", "-qm", "feat"], check=True)
        self.assertTrue(self.blocked(self.stop("Done.")))

    def test_old_commits_before_task_do_not_block(self):
        self.assertFalse(self.blocked(self.stop("Done.")))

    def test_only_artifact_changes(self):
        self.r.write("artifacts/specs/x.md", SPEC_DRAFT)
        self.assertFalse(self.blocked(self.stop("Done, SPEC written.")))


if __name__ == "__main__":
    unittest.main()
