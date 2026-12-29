"""Contract tests for scripts/wf_artifacts.py. Run: python3 -m unittest discover -s tests/artifacts -v

The files the kit ships must read the way the gate needs: a raw template is unfilled, the worked example
is filled, and the findings table that reviewers are told to return is one the gate can parse.
"""

import pathlib
import re
import sys
import tempfile
import unittest

KIT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "scripts"))
import wf_artifacts  # noqa: E402

EXAMPLE = wf_artifacts.Artifacts(KIT / "templates" / "examples")
EX = "team-invites"
TEMPLATES = {"spec": "SPEC", "design": "DESIGN", "plan": "PLAN", "tickets": "TICKETS", "research": "RESEARCH",
             "bug": "BUG", "review": "SPEC-REVIEW", "run-log": "RUN-LOG", "verify": "VERIFY"}


class RawTemplates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.files = wf_artifacts.Artifacts(self.tmp.name)
        for kind, name in TEMPLATES.items():
            p = self.files.path(kind, "x")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text((KIT / "templates" / f"{name}.md").read_text(encoding="utf-8"), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_every_kind_has_a_template(self):
        self.assertEqual(set(wf_artifacts.PATHS), set(TEMPLATES))

    def test_nothing_reads_as_filled(self):
        self.assertFalse(self.files.grill_recorded("x"))
        self.assertEqual("", self.files.waiver_text("x"))
        self.assertFalse(self.files.root_cause_filled("x"))
        for kind in ("spec", "design", "plan"):
            self.assertFalse(self.files.approved(kind, "x"), kind)

    def test_sections_the_gate_reads_exist(self):
        for kind, names in {"research": ("Q&A log", "Confirmed from chat", "Waiver"), "bug": ("Root cause",),
                            "review": ("Reviewed artifacts", "Findings"), "run-log": ("Status",)}.items():
            for name in names:
                self.assertTrue(self.files.doc(kind, "x").has(name), f"{kind}: ## {name}")

    def test_review_template_parses(self):
        review = self.files.review("x")
        self.assertEqual([], review.unread)
        self.assertEqual([("R1", "blocker", "open", True)], [(f.id, f.severity, f.status, f.blocks) for f in review.findings])
        self.assertEqual({"artifacts/specs/<slug>.md", "artifacts/designs/<slug>.md"}, set(review.hashes))


class WorkedExample(unittest.TestCase):
    def test_reads_as_filled(self):
        self.assertTrue(EXAMPLE.grill_recorded(EX))
        self.assertEqual("standard", EXAMPLE.profile(EX))
        for kind in ("spec", "design", "plan"):
            self.assertTrue(EXAMPLE.approved(kind, EX), kind)

    def test_review_matches_the_artifacts(self):
        review = EXAMPLE.review(EX)
        self.assertEqual([], review.unread)
        self.assertTrue(review.findings)
        self.assertFalse([f.id for f in review.findings if f.blocks])
        for kind in ("spec", "design"):
            key = f"artifacts/{wf_artifacts.DIRS[kind]}/{EX}.md"
            self.assertEqual(wf_artifacts.content_hash(EXAMPLE.text(kind, EX)), review.hashes[key])


class ReviewerAgents(unittest.TestCase):
    def test_findings_columns_match_the_review_template(self):
        header = re.compile(r"^\s*(\| ID \| Severity \|.*\|)\s*$", re.M)
        want = header.search((KIT / "templates" / "SPEC-REVIEW.md").read_text(encoding="utf-8")).group(1)
        for name in ("requirements-reviewer", "design-reviewer", "plan-reviewer"):
            found = header.search((KIT / "agents" / f"{name}.md").read_text(encoding="utf-8"))
            self.assertIsNotNone(found, name)
            self.assertEqual(want, found.group(1), name)


class MissingFiles(unittest.TestCase):
    def test_missing_reads_as_unfilled(self):
        with tempfile.TemporaryDirectory() as d:
            files = wf_artifacts.Artifacts(d)
            self.assertFalse(files.grill_recorded("x") or files.root_cause_filled("x") or files.approved("spec", "x"))
            self.assertIsNone(files.review("x"))


if __name__ == "__main__":
    unittest.main()
