"""Tests for scripts/check_structure.py. Run: python3 -m unittest discover -s tests/kit -v

A clean copy of the kit passes; each seeded defect fails with its message.
"""

import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

KIT = pathlib.Path(__file__).resolve().parents[2]
CHECK = KIT / "scripts" / "check_structure.py"
SKIP = shutil.ignore_patterns(".git", "artifacts", "__pycache__", ".wfendtoend-backup")


def append(root, rel, text):
    p = root / rel
    p.write_text(p.read_text(encoding="utf-8") + text, encoding="utf-8")


def replace(root, rel, old, new):
    p = root / rel
    t = p.read_text(encoding="utf-8")
    assert old in t, (rel, old)
    p.write_text(t.replace(old, new), encoding="utf-8")


# (name, mutate(root), expected substring in stderr)
CASES = [
    ("unknown rubric id", lambda r: append(r, "skills/review-spec/SKILL.md", "\nSee RQ-FOO.\n"), "rule id RQ-FOO is not defined"),
    ("agent without its rubric", lambda r: replace(r, "agents/plan-reviewer.md", "PL-", "XX-"), "must apply the PL-* rubric"),
    ("unknown IV id", lambda r: append(r, "skills/discover/SKILL.md", "\nSee IV-FOO.\n"), "rule id IV-FOO is not defined"),  # TC-T6.1
    ("interview-reviewer without IV rules", lambda r: replace(r, "agents/interview-reviewer.md", "IV-", "XX-"), "must apply the IV-* rubric"),  # TC-T6.2
    ("RQ-HEADER row removed", lambda r: replace(r, "skills/review-spec/rubrics/requirements.md", "| RQ-HEADER |", "| RQ_HEADER |"), "rule id RQ-HEADER is not defined"),  # TC-T6.6
    ("grilling loses the drill rule", lambda r: replace(r, "skills/grilling/SKILL.md", "**3 levels**", "a few levels"), "missing phrase '3 levels'"),  # TC-T7.1
    ("discover loses the interview version", lambda r: replace(r, "skills/discover/SKILL.md", "`Interview: v2`", "the version"), "missing phrase 'Interview: v2'"),  # TC-T7.7
    ("discover loses the progress line", lambda r: replace(r, "skills/discover/SKILL.md", "— còn: <areas>, premortem, I<n>", "— left"), "missing phrase '— còn: <areas>, premortem, I<n>'"),  # TC-T7.18
    ("grill-me loses its mode", lambda r: replace(r, "skills/grill-me/SKILL.md", "`- **Mode:** grill-me`", "its mode"), "missing phrase '`- **Mode:** grill-me`'"),  # TC-T7.5
    ("to-spec skips research lint", lambda r: replace(r, "skills/to-spec/SKILL.md", "<slug> --only research`", "<slug>`"), "missing phrase '--only research`'"),  # TC-T7.5
    ("phase loads an entry skill", lambda r: append(r, "skills/discover/SKILL.md", "\nThen load `wf:feature`.\n"), "wf:feature is loaded by Claude but has disable-model-invocation"),
    ("bare entry name in a skill", lambda r: append(r, "skills/discover/SKILL.md", "\nOffer `prototype` first.\n"), "`prototype` is an entry skill"),
    ("unknown slash", lambda r: append(r, "README.md", "\nType `/wf:nosuch`.\n"), "/wf:nosuch is not a skill"),
    ("bare template path", lambda r: append(r, "skills/discover/SKILL.md", "\nCopy templates/SPEC.md.\n"), "must be ${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md"),
    ("missing plugin path", lambda r: append(r, "skills/discover/SKILL.md", "\nRead ${CLAUDE_PLUGIN_ROOT}/templates/NOPE.md.\n"), "templates/NOPE.md does not exist"),
    ("name != directory", lambda r: replace(r, "skills/tdd/SKILL.md", "name: tdd\n", "name: tdd2\n"), "name 'tdd2' != directory 'tdd'"),
    ("router too long", lambda r: append(r, "hooks/router.md", "x" * 3000), "keep it ≤ 6000"),
    ("Cursor leftover", lambda r: append(r, "README.md", "\nOpen it in Cursor.\n"), "mentions Cursor outside migration guidance"),
    ("drifted phrase", lambda r: replace(r, "skills/ship/SKILL.md", "Ship does not release.", "Ship ships."), "missing phrase 'Ship does not release.'"),
]


class CheckStructure(unittest.TestCase):
    def copy(self):
        tmp = tempfile.TemporaryDirectory()
        root = pathlib.Path(tmp.name) / "kit"
        shutil.copytree(KIT, root, ignore=SKIP, symlinks=True)
        return tmp, root

    def run_check(self, root):
        return subprocess.run([sys.executable, str(CHECK), str(root)], capture_output=True, text=True,
                              env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"})

    def test_clean_copy_passes(self):
        tmp, root = self.copy()
        try:
            p = self.run_check(root)
            self.assertEqual(0, p.returncode, p.stderr)
        finally:
            tmp.cleanup()

    def test_each_defect_fails(self):
        for name, mutate, expected in CASES:
            with self.subTest(name):
                tmp, root = self.copy()
                try:
                    mutate(root)
                    p = self.run_check(root)
                    self.assertEqual(1, p.returncode, f"{name}: passed but should fail")
                    self.assertIn(expected, p.stderr)
                finally:
                    tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
