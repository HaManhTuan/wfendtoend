"""Tests for the `research` kind of scripts/spec_lint.py (deep-grill T1–T2, T4–T5).

Run: python3 -m unittest discover -s tests/lint -v

Fixtures live in tests/lint/fixtures/research/. Each test copies one into a temporary
`artifacts/research/<slug>.md`, applies an edit, and lints it.
"""

import importlib.util
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

KIT = pathlib.Path(__file__).resolve().parents[2]
LINT = KIT / "scripts" / "spec_lint.py"
FIX = pathlib.Path(__file__).resolve().parent / "fixtures" / "research"

spec = importlib.util.spec_from_file_location("spec_lint_research", LINT)
spec_lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spec_lint)


class Art:
    """A temporary artifacts/ tree holding one research fixture."""

    def __init__(self, fixture="lite.md", slug="empty-cart"):
        self.tmp = tempfile.TemporaryDirectory()
        self.art = pathlib.Path(self.tmp.name) / "artifacts"
        (self.art / "research").mkdir(parents=True)
        self.slug = slug
        self.path = self.art / "research" / f"{slug}.md"
        shutil.copy(FIX / fixture, self.path)

    def edit(self, old, new):
        text = self.path.read_text(encoding="utf-8")
        assert text.count(old) == 1, f"anchor not unique/present: {old[:60]!r}"
        self.path.write_text(text.replace(old, new), encoding="utf-8")

    def findings(self, kinds=("research",)):
        return spec_lint.lint(self.art, self.slug, kinds)

    def rules(self, kinds=("research",)):
        return {f.rule for f in self.findings(kinds)}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.tmp.cleanup()


class Shape(unittest.TestCase):
    """T1: lint reads v2 research and checks its shape."""

    def test_template_has_v2_lines(self):  # TC-T1.1
        text = (KIT / "templates" / "RESEARCH.md").read_text(encoding="utf-8")
        for phrase in ("- **Interview:** v2", "- **Mode:**", "- **Profile:**", "## Known from context",
                       "## Q&A log", "**Area:**", "**User:**", "**A:**"):
            self.assertIn(phrase, text)

    def test_clean_lite_fixture_passes(self):  # TC-T1.4
        with Art() as a:
            self.assertEqual([], [str(f) for f in a.findings()])

    def test_unknown_area(self):  # TC-T1.2, AC-FR1.2
        with Art() as a:
            a.edit("**Area:** edge", "**Area:** pricing")
            msgs = [str(f) for f in a.findings() if f.rule == "qa-area"]
            self.assertTrue(any("pricing" in m and "Q3" in m for m in msgs), msgs)

    def test_missing_area(self):  # TC-T1.3, AC-FR1.3
        with Art() as a:
            a.edit("**Area:** scope\n\n", "")
            msgs = [str(f) for f in a.findings() if f.rule == "qa-area"]
            self.assertTrue(any("Q4 has no area" in m for m in msgs), msgs)

    def test_greenfield_context_passes(self):  # TC-T1.5, AC-FR2.1
        with Art() as a:
            a.edit("- Checkout handler accepts any cart today — `src/checkout/routes.ts:42`.\n"
                   "- Orders table has no minimum-lines constraint — `db/schema.sql:118`.\n",
                   "greenfield: no code yet\n")
            self.assertNotIn("research-context", a.rules())

    def test_empty_context(self):  # TC-T1.6, AC-FR2.2
        with Art() as a:
            a.edit("- Checkout handler accepts any cart today — `src/checkout/routes.ts:42`.\n"
                   "- Orders table has no minimum-lines constraint — `db/schema.sql:118`.\n", "")
            self.assertIn("research-context", a.rules())

    def test_placeholder_context_is_empty(self):
        with Art() as a:
            a.edit("- Checkout handler accepts any cart today — `src/checkout/routes.ts:42`.\n"
                   "- Orders table has no minimum-lines constraint — `db/schema.sql:118`.\n",
                   "- `<fact — path:line>`\n")
            self.assertIn("research-context", a.rules())

    def test_missing_user_line(self):  # TC-T1.7, AC-FR3.8
        with Art() as a:
            a.edit("**User:** no cart UI changes\n\n", "")
            msgs = [str(f) for f in a.findings() if f.rule == "qa-user"]
            self.assertTrue(any("Q4 has no User line" in m for m in msgs), msgs)

    def test_vietnamese_defer_words_are_a_normal_answer(self):  # TC-T1.8, BR13
        self.assertEqual("answer", spec_lint.answer_kind("để sau, chưa rõ"))
        self.assertEqual("defer", spec_lint.answer_kind("defer — waiting for legal"))
        self.assertEqual("defer", spec_lint.answer_kind("Defer"))
        self.assertEqual("na", spec_lint.answer_kind("n.a. — CLI only"))
        self.assertEqual("na", spec_lint.answer_kind("N.A."))
        self.assertEqual("answer", spec_lint.answer_kind("nano seconds matter"))
        self.assertEqual("answer", spec_lint.answer_kind("deferred payments are allowed"))

    def test_v1_research_not_linted(self):  # TC-T1.9
        with Art() as a:
            a.edit("- **Interview:** v2\n", "")
            self.assertEqual([], a.findings())
            p = subprocess.run([sys.executable, str(LINT), a.slug, "--only", "research", "--artifacts", str(a.art)],
                               capture_output=True, text=True)
            self.assertEqual(0, p.returncode, p.stdout + p.stderr)
            self.assertIn("no v2 artifacts", p.stdout)

    def test_slug_and_mode_header(self):
        with Art() as a:
            a.edit("- **Mode:** discover", "- **Mode:** chat")
            self.assertIn("research-header", a.rules())
        with Art() as a:
            a.edit("- **Slug:** `empty-cart`", "- **Slug:** `other`")
            self.assertIn("research-header", a.rules())

    def test_cli_only_research(self):
        with Art() as a:
            p = subprocess.run([sys.executable, str(LINT), a.slug, "--only", "research", "--artifacts", str(a.art)],
                               capture_output=True, text=True)
            self.assertEqual(0, p.returncode, p.stdout + p.stderr)
            self.assertIn("spec-lint: ok (research)", p.stdout)

    def test_hash_leaves_research_out(self):
        with Art() as a:
            p = subprocess.run([sys.executable, str(LINT), a.slug, "--hash", "--artifacts", str(a.art)],
                               capture_output=True, text=True)
            self.assertNotIn("research", p.stdout)

    def test_every_research_rule_is_documented(self):
        for rule in ("research-header", "research-context", "qa-area", "qa-user", "coverage", "premortem", "na-area",
                     "profile-match", "mode", "interview-review", "defer-open", "interview-version", "qa-heading"):
            self.assertIn(rule, spec_lint.RESEARCH_RULES)


def write_spec(a, profile="standard", interview=False, open_rows=""):
    d = a.art / "specs"
    d.mkdir(exist_ok=True)
    lines = [f"# SPEC: x", "", f"- **Slug:** `{a.slug}`", "- **Template:** v2"]
    if interview:
        lines.append("- **Interview:** v2")
    lines += [f"- **Profile:** {profile}", "- **Status:** draft", "",
              "## Open questions [L S F]", "", "| Question | Blocks | Owner |", "|----------|--------|-------|"]
    lines += [r for r in open_rows.split("\n") if r] + [""]
    (d / f"{a.slug}.md").write_text("\n".join(lines), encoding="utf-8")


def log_waiver(a, text):
    import json
    d = a.art / ".wf"
    d.mkdir(exist_ok=True)
    with (d / "waivers.log").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"kind": "grill", "text": text, "session_id": "s"}) + "\n")


WAIVER = """
## Waiver

- **User text:** skip grill: prototype only, assume defaults
- **Assumptions accepted:** defaults for rules and data
- **Recorded in run log:** yes
"""


def std():
    return Art("standard.md", "share-note")


def no_gap_review(a, last="Q11"):
    d = a.art / "reviews"
    d.mkdir(exist_ok=True)
    (d / f"{a.slug}-interview-review.md").write_text(
        f"# Interview review\n\n- **Slug:** `{a.slug}`\n- **Last Q at review:** {last}\n\n## Gaps\n\n"
        "| ID | Rule | Area | Gap | Evidence | Suggested question | Closed by | Status |\n|---|---|---|---|---|---|---|---|\n\n"
        f"## Reviewer output\n\nLast Q read: {last}\n\nNo interview gaps.\n", encoding="utf-8")


def drop_q(a, qid, area, user, answer, title):
    a.edit(f"### {qid}. {title}\n\n**Area:** {area}\n\n**User:** {user}\n\n**A:** {answer}\n", "")


class Headings(unittest.TestCase):
    """Dual-review finding: a malformed or duplicate Q heading gets its own finding (DESIGN error handling)."""

    def test_malformed_heading_is_reported_not_merged(self):
        with Art() as a:
            a.edit("### Q3.", "### Question 3.")
            found = [str(f) for f in a.findings()]
            self.assertTrue(any("[qa-heading]" in f and "Question 3" in f for f in found), found)
            cov = [f for f in found if "[coverage]" in f]
            self.assertFalse(any("flows" in f or "rules" in f for f in cov), cov)  # Q2 keeps its own areas

    def test_duplicate_id_is_reported(self):
        with Art() as a:
            a.edit("### Q3.", "### Q2.")
            self.assertIn("qa-heading", a.rules())

    def test_grill_me_still_checks_headings(self):
        with Art() as a:
            a.edit("- **Mode:** discover", "- **Mode:** grill-me")
            a.edit("### Q3.", "### Q3a.")
            self.assertIn("qa-heading", a.rules())


class Coverage(unittest.TestCase):
    """T2: coverage, profile, mode and waiver rules (discover)."""

    def test_clean_standard_fixture_passes(self):
        with std() as a:
            no_gap_review(a)
            self.assertEqual([], [str(f) for f in a.findings()])

    def test_lite_covered(self):  # TC-T2.1, AC-FR3.1
        with Art() as a:
            self.assertNotIn("coverage", a.rules())

    def test_missing_areas_one_finding(self):  # TC-T2.2, AC-FR3.2
        with std() as a:
            drop_q(a, "Q5", "data", "token hash, note id, created, expires", "Token hash, note id, created at, expires at, revoked at.", "What is stored for a link?")
            drop_q(a, "Q7", "edge", "reader sees not found", "The reader gets \"Note not found\"; links of a deleted note stop working at once.", "What if the note is deleted while a link is open?")
            cov = [str(f) for f in a.findings() if f.rule == "coverage"]
            self.assertEqual(1, len(cov), cov)
            self.assertIn("data", cov[0])
            self.assertIn("edge", cov[0])

    def test_lite_missing_area(self):
        with Art() as a:
            a.edit("**Area:** edge", "**Area:** rules")
            cov = [str(f) for f in a.findings() if f.rule == "coverage"]
            self.assertTrue(cov and "edge" in cov[0], cov)

    def test_premortem_required_for_standard(self):  # TC-T2.3, AC-FR3.3
        with std() as a:
            drop_q(a, "Q11", "premortem", "links expire too fast", "Links expiring after 7 days annoy readers; mitigation: owner can extend once.", "Three months from now nobody uses share links. Why?")
            self.assertIn("premortem", a.rules())
            self.assertNotIn("coverage", a.rules())

    def test_lite_needs_no_premortem(self):  # AC-FR12.3
        with Art() as a:
            self.assertNotIn("premortem", a.rules())

    def test_na_with_two_areas(self):  # TC-T2.4, AC-FR3.5
        with std() as a:
            a.edit("**Area:** nfr\n\n**User:** reader page under 300 ms\n\n**A:** Reader page p95 under 300 ms; keyboard usable.",
                   "**Area:** nfr, screens\n\n**User:** nfr, screens\n\n**A:** n.a. — CLI only")
            self.assertIn("na-area", a.rules())

    def test_na_covers_its_area(self):  # TC-T2.11, AC-FR3.4
        with std() as a:
            a.edit("**User:** Share dialog, reader page\n\n**A:** Share dialog (empty, list, error) and a read-only reader page.",
                   "**User:** screens\n\n**A:** n.a. — CLI only")
            self.assertNotIn("coverage", a.rules())
            self.assertNotIn("na-area", a.rules())

    def test_profile_mismatch(self):  # TC-T2.5, AC-FR3.6
        with Art() as a:
            write_spec(a, "standard")
            self.assertIn("profile-match", a.rules())
        with Art() as a:
            write_spec(a, "lite")
            self.assertNotIn("profile-match", a.rules())

    def test_profile_missing_or_unknown(self):  # TC-T2.9, AC-FR3.7
        with Art() as a:
            a.edit("- **Profile:** lite\n", "")
            self.assertIn("research-header", a.rules())
        with Art() as a:
            a.edit("- **Profile:** lite", "- **Profile:** medium")
            self.assertIn("research-header", a.rules())

    def test_spec_needs_mode_discover(self):  # TC-T2.6, AC-FR3.12
        with Art() as a:
            a.edit("- **Mode:** discover", "- **Mode:** grill-me")
            self.assertNotIn("mode", a.rules())
            write_spec(a, "lite")
            self.assertIn("mode", a.rules())

    def test_typed_waiver_skips_coverage(self):  # TC-T2.7, AC-FR3.10
        with std() as a:
            for q in range(3, 12):
                text = a.path.read_text(encoding="utf-8")
                start = text.index(f"### Q{q}.")
                end = text.find("### Q", start + 3)
                a.path.write_text(text[:start] + (text[end:] if end != -1 else ""), encoding="utf-8")
            self.assertIn("coverage", a.rules())
            a.path.write_text(a.path.read_text(encoding="utf-8") + WAIVER, encoding="utf-8")
            self.assertIn("coverage", a.rules())  # written, never typed (TC-T2.10)
            log_waiver(a, "skip grill: prototype only, assume defaults")
            rules = a.rules()
            self.assertNotIn("coverage", rules)
            self.assertNotIn("premortem", rules)

    def test_grill_me_runs_shape_checks_only(self):  # TC-T2.8, AC-FR15.2
        with Art() as a:
            a.edit("- **Mode:** discover", "- **Mode:** grill-me")
            a.edit("- **Profile:** lite\n", "")
            a.edit("**Area:** edge", "**Area:** rules")
            rules = a.rules()
            self.assertNotIn("coverage", rules)
            self.assertNotIn("research-header", rules)
            a.edit("**Area:** scope\n\n", "")
            self.assertIn("qa-area", a.rules())

    def test_waiver_typed_matches_hook_rule(self):
        with Art() as a:
            self.assertFalse(spec_lint.waiver_typed(a.art, a.slug))
            a.path.write_text(a.path.read_text(encoding="utf-8") + WAIVER, encoding="utf-8")
            self.assertFalse(spec_lint.waiver_typed(a.art, a.slug))
            log_waiver(a, "skip  grill:   Prototype only, assume defaults")
            self.assertTrue(spec_lint.waiver_typed(a.art, a.slug))


Q12 = """
### Q12. What does a reader see on an expired link?

**Area:** edge

**User:** the same page as revoked

**A:** An expired link shows "Link no longer valid", same as a revoked one.
"""

GAP_I1 = "| I1 | IV-DRILL | edge | expired link page not asked | Q7 covers deleted notes only | What does a reader see on an expired link? |"
GAP_I2 = "| I2 | IV-THIN | nfr | no load target | Q8 gives latency only | How many readers at peak? |"


def review_text(slug, last="Q11", read_last=None, rows=None, output_rows=None, accepted=""):
    rows = rows if rows is not None else [GAP_I1 + " Q12 | closed |"]
    output_rows = output_rows if output_rows is not None else [GAP_I1]
    head = "| ID | Rule | Area | Gap | Evidence | Suggested question |"
    return (
        f"# Interview review: {slug}\n\n- **Slug:** `{slug}`\n- **Last Q at review:** {last}\n- **Date:** `2026-12-22`\n\n"
        "## Gaps\n\n| ID | Rule | Area | Gap | Evidence | Suggested question | Closed by | Status |\n"
        "|----|------|------|-----|----------|--------------------|-----------|--------|\n" + "\n".join(rows) + "\n\n"
        "## Accepted gaps\n\n| ID | User text |\n|----|-----------|\n" + accepted + "\n"
        f"## Reviewer output\n\nLast Q read: {read_last or last}\n\n### Gaps\n\n{head}\n|----|----|----|----|----|----|\n"
        + "\n".join(output_rows) + "\n"
    )


def log_accept(a, fid, area, gap, text="accept finding: I2 out of scope this sprint"):
    import json
    d = a.art / ".wf"
    d.mkdir(exist_ok=True)
    with (d / "waivers.log").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"kind": "accept", "finding": fid, "slug": a.slug, "text": text,
                            "fingerprint": spec_lint.fingerprint(area, gap)}) + "\n")


class Review(unittest.TestCase):
    """T4: the interview review file (FR14, FR18, BR7, BR10, BR15)."""

    def setUp(self):
        self.a = std()
        self.a.path.write_text(self.a.path.read_text(encoding="utf-8") + Q12, encoding="utf-8")
        (self.a.art / "reviews").mkdir()
        write_spec(self.a, "standard", interview=True)

    def tearDown(self):
        self.a.tmp.cleanup()

    def review(self, **kw):
        (self.a.art / "reviews" / f"{self.a.slug}-interview-review.md").write_text(review_text(self.a.slug, **kw), encoding="utf-8")

    def iv(self, kinds=("research",)):
        return [str(f) for f in self.a.findings(kinds) if f.rule == "interview-review"]

    def test_closed_review_is_clean(self):  # TC-T4.10, AC-FR18.3
        self.review()
        self.assertEqual([], self.iv())
        self.assertEqual([], self.iv(("spec",)))

    def test_missing_review(self):  # TC-T4.1, AC-FR14.1, AC-FR18.1
        for kinds in (("research",), ("spec",)):
            iv = self.iv(kinds)
            self.assertEqual(1, len(iv), iv)
            self.assertIn("missing", iv[0])

    def test_one_finding_when_both_kinds_run(self):
        self.assertEqual(1, len(self.iv(("research", "spec"))))

    def test_open_gap(self):  # TC-T4.2, AC-FR14.2, AC-FR18.2
        self.review(rows=[GAP_I1 + " Q12 | closed |", GAP_I2 + "  | open |"], output_rows=[GAP_I1, GAP_I2])
        iv = self.iv(("spec",))
        self.assertEqual(1, len(iv), iv)
        self.assertTrue(iv[0].rstrip().endswith("`accept finding: I2 <reason>`"), iv[0])

    def test_closed_by_old_q(self):  # TC-T4.3, AC-FR14.6
        self.review(last="Q12", rows=[GAP_I1 + " Q7 | closed |"])
        iv = self.iv()
        self.assertTrue(any("not after Q12" in f for f in iv), iv)

    def test_closed_by_missing_q(self):  # TC-T4.4, AC-FR14.7
        self.review(rows=[GAP_I1 + " Q40 | closed |"])
        self.assertTrue(any("missing Q40" in f for f in self.iv()), self.iv())

    def test_agent_accept_is_open(self):  # TC-T4.5, AC-FR14.4
        self.review(rows=[GAP_I1 + " Q12 | closed |", GAP_I2 + "  | accepted |"], output_rows=[GAP_I1, GAP_I2])
        iv = self.iv()
        self.assertTrue(any("I2" in f and "never typed" in f for f in iv), iv)

    def test_user_accept_counts(self):  # TC-T4.10, AC-FR14.3
        self.review(rows=[GAP_I1 + " Q12 | closed |", GAP_I2 + "  | accepted |"], output_rows=[GAP_I1, GAP_I2],
                    accepted="| I2 | accept finding: I2 out of scope this sprint |\n")
        log_accept(self.a, "I2", "nfr", "no load target")
        self.assertEqual([], self.iv())

    def test_reworded_gap_reopens(self):  # AC-FR14.8 (lint side of TC-T4.8)
        log_accept(self.a, "I2", "nfr", "no load target")
        self.review(rows=[GAP_I1 + " Q12 | closed |", GAP_I2.replace("no load target", "load target agreed") + "  | accepted |"],
                    output_rows=[GAP_I1, GAP_I2])
        self.assertTrue(any("I2" in f for f in self.iv()))

    def test_accept_for_other_slug_does_not_count(self):
        import json
        self.review(rows=[GAP_I1 + " Q12 | closed |", GAP_I2 + "  | accepted |"], output_rows=[GAP_I1, GAP_I2])
        (self.a.art / ".wf").mkdir()
        (self.a.art / ".wf" / "waivers.log").write_text(json.dumps(
            {"kind": "accept", "finding": "I2", "slug": "other", "fingerprint": spec_lint.fingerprint("nfr", "no load target")}) + "\n")
        self.assertTrue(any("I2" in f for f in self.iv()))

    def test_reviewer_id_without_row(self):  # TC-T4.6, AC-FR14.9
        self.review(output_rows=[GAP_I1, GAP_I2])
        self.assertTrue(any("I2 from the reviewer has no row" in f for f in self.iv()), self.iv())

    def test_last_q_mismatch(self):  # TC-T4.7
        self.review(last="Q10", read_last="Q11", rows=[GAP_I1 + " Q12 | closed |"])
        self.assertTrue(any("Last Q" in f for f in self.iv()), self.iv())

    def test_last_q_must_exist(self):
        self.review(last="Q30", rows=[GAP_I1 + " Q31 | closed |"])
        self.assertTrue(any("Q30" in f for f in self.iv()), self.iv())

    def test_no_gaps_reply(self):
        p = self.a.art / "reviews" / f"{self.a.slug}-interview-review.md"
        p.write_text(f"# Interview review\n\n- **Slug:** `{self.a.slug}`\n- **Last Q at review:** Q12\n\n## Gaps\n\n"
                     "| ID | Rule | Area | Gap | Evidence | Suggested question | Closed by | Status |\n|---|---|---|---|---|---|---|---|\n\n"
                     "## Reviewer output\n\nLast Q read: Q12\n\nNo interview gaps.\n", encoding="utf-8")
        self.assertEqual([], self.iv())

    def test_typed_waiver_skips_review(self):  # TC-T4.16, AC-FR3.10
        self.a.path.write_text(self.a.path.read_text(encoding="utf-8") + WAIVER, encoding="utf-8")
        log_waiver(self.a, "skip grill: prototype only, assume defaults")
        self.assertEqual([], self.iv(("research", "spec")))

    def test_lite_and_grill_me_need_no_review(self):
        self.a.edit("- **Profile:** standard", "- **Profile:** lite")
        write_spec(self.a, "lite", interview=True)
        self.assertEqual([], self.iv(("research", "spec")))
        self.a.edit("- **Mode:** discover", "- **Mode:** grill-me")
        self.assertEqual([], self.iv(("research", "spec")))

    def test_fingerprint_formula(self):  # TC-T4.12 — same formula as R findings (rule|finding)
        import hashlib
        want = hashlib.sha256("nfr|no load target".encode()).hexdigest()[:16]
        self.assertEqual(want, spec_lint.fingerprint("nfr", "No   load target"))


class Deferred(unittest.TestCase):
    """T5: deferred areas (FR19, BR9) and the SPEC interview version (FR20)."""

    def setUp(self):
        self.a = Art()  # lite discover research, edge answered by Q3

    def tearDown(self):
        self.a.tmp.cleanup()

    def defer_edge(self, answer="defer — waiting for the payments team"):
        text = self.a.path.read_text(encoding="utf-8")
        start = text.index("**Area:** edge")
        a_at = text.index("**A:**", start)
        end = text.find("\n", a_at)
        self.a.path.write_text(text[:a_at] + "**A:** " + answer + text[end:], encoding="utf-8")

    def spec_rules(self, **kw):
        write_spec(self.a, "lite", interview=True, **kw)
        return [str(f) for f in self.a.findings(("spec",)) if f.rule in ("defer-open", "interview-version", "open-question")]

    def test_defer_without_open_question(self):  # TC-T5.1, AC-FR19.1
        self.defer_edge()
        found = self.spec_rules()
        self.assertTrue(any("[defer-open]" in f and "edge" in f for f in found), found)

    def test_later_answer_clears_defer(self):  # TC-T5.2
        self.defer_edge()
        self.a.path.write_text(self.a.path.read_text(encoding="utf-8") +
                               "\n### Q9. Edge, again?\n\n**Area:** edge\n\n**User:** empty cart shows a message\n\n**A:** Empty cart shows a message.\n",
                               encoding="utf-8")
        self.assertFalse(any("[defer-open]" in f for f in self.spec_rules()))

    def test_na_needs_nothing(self):  # TC-T5.3, AC-FR19.3
        self.defer_edge("n.a. — no edge cases in a CLI")
        self.assertFalse(any("[defer-open]" in f for f in self.spec_rules()))

    def test_open_question_row_names_area(self):  # TC-T5.8, AC-FR19.2
        self.defer_edge()
        found = self.spec_rules(open_rows="| Which edge cases apply when the cart empties mid-checkout? (area: edge) | yes | tuanhm |")
        self.assertFalse(any("[defer-open]" in f for f in found), found)
        self.assertTrue(any("[open-question]" in f for f in found), found)

    def test_non_blocking_row_does_not_count(self):
        self.defer_edge()
        found = self.spec_rules(open_rows="| Which edge cases? (area: edge) | no | tuanhm |")
        self.assertTrue(any("[defer-open]" in f for f in found), found)

    def test_waiver_skips_defer(self):  # TC-T5.9, AC-FR3.10
        self.defer_edge()
        self.a.path.write_text(self.a.path.read_text(encoding="utf-8") + WAIVER, encoding="utf-8")
        log_waiver(self.a, "skip grill: prototype only, assume defaults")
        self.assertFalse(any("[defer-open]" in f for f in self.spec_rules()))

    def test_plain_words_are_an_answer(self):  # TC-T5.10, AC-FR3.9
        self.defer_edge("để sau, chưa rõ")
        self.assertNotIn("coverage", self.a.rules())
        self.assertFalse(any("[defer-open]" in f for f in self.spec_rules()))

    def test_spec_interview_line_needs_v2_research(self):  # TC-T5.4, AC-FR20.1, AC-FR20.4
        self.a.edit("- **Interview:** v2\n", "")
        found = self.spec_rules()
        self.assertTrue(any("[interview-version]" in f for f in found), found)

    def test_spec_line_and_v2_research(self):  # TC-T5.5, AC-FR20.2
        self.assertFalse(any("[interview-version]" in f for f in self.spec_rules()))

    def test_no_line_old_research(self):  # TC-T5.6, AC-FR20.3
        self.a.edit("- **Interview:** v2\n", "")
        write_spec(self.a, "lite", interview=False)
        self.assertNotIn("interview-version", {f.rule for f in self.a.findings(("spec",))})

    def test_spec_template_carries_line(self):  # TC-T5.7
        self.assertIn("- **Interview:** v2", (KIT / "templates" / "SPEC.md").read_text(encoding="utf-8"))
        p = subprocess.run([sys.executable, str(LINT), "--check-templates", str(KIT / "templates")], capture_output=True, text=True)
        self.assertEqual(0, p.returncode, p.stdout + p.stderr)


class Example(unittest.TestCase):
    """T8: the worked example is a full v2 interview (FR16, AC-FR20.5)."""

    def test_example_is_v2_and_clean(self):  # TC-T8.1
        ex = KIT / "templates" / "examples"
        self.assertIn("- **Interview:** v2", (ex / "specs" / "team-invites.md").read_text(encoding="utf-8"))
        self.assertTrue((ex / "reviews" / "team-invites-interview-review.md").is_file())
        self.assertEqual([], [str(f) for f in spec_lint.lint(ex, "team-invites")])

    def test_example_without_premortem_fails(self):  # TC-T8.2
        with tempfile.TemporaryDirectory() as d:
            art = pathlib.Path(d) / "artifacts"
            shutil.copytree(KIT / "templates" / "examples", art)
            p = art / "research" / "team-invites.md"
            text = p.read_text(encoding="utf-8")
            p.write_text(text.replace("**Area:** premortem, nfr", "**Area:** nfr")
                         .replace("**Area:** premortem, screens", "**Area:** screens")
                         .replace("**Area:** premortem\n", "**Area:** problem\n"), encoding="utf-8")
            self.assertIn("premortem", {f.rule for f in spec_lint.lint(art, "team-invites", ("research",))})


if __name__ == "__main__":
    unittest.main()
