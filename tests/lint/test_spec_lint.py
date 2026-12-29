"""Tests for scripts/spec_lint.py. Run: python3 -m unittest discover -s tests/lint -v

The worked example in templates/examples/ must pass. Each rule has one mutation of that example
which must fail with exactly that rule id among its findings.
"""

import importlib.util
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

KIT = pathlib.Path(__file__).resolve().parents[2]
LINT = KIT / "scripts" / "spec_lint.py"
EXAMPLE = KIT / "templates" / "examples"
SLUG = "team-invites"

spec = importlib.util.spec_from_file_location("spec_lint", LINT)
spec_lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spec_lint)

# (rule, kind, old, new) — `old` must occur in the example, so the example cannot drift silently.
MUTATIONS = [
    ("header", "spec", "- **Profile:** standard", "- **Profile:** medium"),
    ("section-missing", "spec", "## Use cases [S F]", "### Use cases"),
    ("section-empty", "plan", "- CSV bulk invite (FR7) — trigger: more than 10 % of workspaces exceed 50 members.\n", ""),
    ("placeholder", "spec", "Workspace owners cannot add teammates themselves.", "`<who is blocked>` cannot add teammates themselves."),
    ("na-reason", "design", "n/a — standard profile; NFR1 budget is covered by the k6 check in the test strategy.", "n/a"),
    ("id-dup", "spec", "| FR6 | The system shall let", "| FR5 | The system shall let"),
    ("id-format", "spec", "| BR5 | A link works once", "| B5 | A link works once"),
    ("ref", "spec", "Owners need a self-service way", "FR9 says owners need a self-service way"),
    ("fr-fields", "spec", "| Must | Q3 | UC1 |", "| Must | — | UC1 |"),
    ("fr-ac", "spec", "| AC-FR4.2 | FR4 | negative | Bo accepted a moment ago | Ana revokes from a stale list | response 409 \"Already accepted\", membership unchanged |\n", ""),
    ("ac-format", "spec", "| AC-FR5.2 | FR5 | negative |", "| AC-FR5.2 | FR5 | sad |"),
    ("uc-fields", "spec", "- **Postconditions:** the link shows \"revoked\"; the seat is free.\n", ""),
    ("nfr-measure", "spec", "| 3 retries within 15 min |", "| retries a few times |"),
    ("mermaid", "spec", "erDiagram", "classDiagram"),
    ("open-question", "spec", "| Should invitation emails use the workspace logo? | no |", "| Should invitation emails use the workspace logo? | yes |"),
    ("approval", "spec", "- **Approved by:** Example Owner\n- **Date:** 2026-11-22", "- **Approved by:** `<name>`\n- **Date:** 2026-11-22"),
    ("design-trace", "design", "| FR6 (AC-FR6.1) | integration | `test/invites/api.test.ts` \"resend rotates token\" |\n", ""),
    ("design-flow", "design", "### UC3 — Revoke a pending invitation (FR4)", "### Revoke flow (FR4)"),
    ("design-nfr", "design", "| Accessible UI | NFR4 |", "| Accessible UI | SCR1 |"),
    ("design-stride", "design", "| Repudiation | who invited whom |", "| Audit | who invited whom |"),
    ("plan-trace", "plan", "| BR1 | S3 | T3 | TC-T3.2 |\n", ""),
    ("plan-step", "plan", "- **Expected:** exit 0; migration down then up is clean\n", ""),
    ("ticket-fields", "tickets", "- **Out of scope:** service logic, endpoints.\n", ""),
    ("ticket-size", "tickets", "- **Size:** S\n- **Covers:** BR3, NFR3", "- **Size:** XL\n- **Covers:** BR3, NFR3"),
    ("ticket-test", "tickets", "| TC-T7.1 | positive", "| X-1 | positive"),
    ("ticket-cover", "tickets", "- **Covers:** FR4, FR5, FR6, AC-FR4.1", "- **Covers:** FR4, FR5, AC-FR4.1"),
]
# Extra edits applied together with a mutation (when one edit is not enough to isolate a rule).
EXTRA = {"ticket-test": [("tickets", "| TC-T7.2 | negative", "| X-2 | negative")]}

LITE_SPEC = """# SPEC: Reject empty cart

- **Slug:** `empty-cart`
- **Template:** v2
- **Profile:** lite
- **Status:** draft
- **Date:** `2026-12-01`
- **Owner:** Example Owner

## Problem & context [L S F]

Shoppers can place an order with no lines; support deletes about 40 empty orders a week.

## Scope [L S F]

- Must: reject checkout of an empty cart. Out: cart UI changes.

## Functional requirements [L S F]

| ID | Requirement | Priority | Source | Use case |
|----|-------------|----------|--------|----------|
| FR1 | The system shall reject checkout when the cart has no lines. | Must | Q1 | — |

## Acceptance criteria [L S F]

| ID | FR | Type | Given | When | Then |
|----|----|------|-------|------|------|
| AC-FR1.1 | FR1 | negative | an empty cart | the shopper posts /checkout | 422 and no order row |

## Edge cases & failure modes [L S F]

| ID | Case | Expected behavior | Covers |
|----|------|-------------------|--------|
| EC1 | cart emptied in another tab | same 422 | AC-FR1.1 |

## Sensitive surface [L S F]

none

## Open questions [L S F]

| Question | Blocks | Owner |
|----------|--------|-------|
| none | — | — |

## Verification approach [L S F]

- **Automated seam:** POST /checkout integration test.

## Approval [opt]

- **Approved by:** `<name>`
"""


def copy_example():
    tmp = tempfile.TemporaryDirectory()
    art = pathlib.Path(tmp.name) / "artifacts"
    shutil.copytree(EXAMPLE, art)
    return tmp, art


def path_of(art, kind):
    return art / spec_lint.DIRS[kind] / f"{SLUG}.md"


def edit(art, kind, old, new):
    p = path_of(art, kind)
    text = p.read_text(encoding="utf-8")
    assert text.count(old) == 1, f"mutation anchor not unique/present in {kind}: {old[:60]!r}"
    p.write_text(text.replace(old, new), encoding="utf-8")


def cli(*args, cwd=None):
    start = time.monotonic()
    p = subprocess.run([sys.executable, str(LINT), *args], capture_output=True, text=True, cwd=cwd)
    p.elapsed = time.monotonic() - start
    return p


class Example(unittest.TestCase):
    def test_example_passes(self):
        findings = spec_lint.lint(EXAMPLE, SLUG)
        self.assertEqual([], [str(f) for f in findings])

    def test_cli_ok_and_fast(self):
        p = cli(SLUG, "--artifacts", str(EXAMPLE))
        self.assertEqual(0, p.returncode, p.stdout + p.stderr)
        self.assertIn("spec-lint: ok (spec, design, plan, tickets)", p.stdout)
        self.assertLess(p.elapsed, 2.0)  # real budget (300 ms) is measured in verify; CI boxes are slow

    def test_lint_in_process_under_budget(self):
        start = time.monotonic()
        spec_lint.lint(EXAMPLE, SLUG)
        self.assertLess(time.monotonic() - start, 2.0)  # 300 ms budget measured in verify


class Rules(unittest.TestCase):
    def test_every_rule_has_a_mutation(self):
        self.assertEqual(set(spec_lint.RULES), {m[0] for m in MUTATIONS})

    def test_each_mutation_fails_with_its_rule(self):
        for rule, kind, old, new in MUTATIONS:
            with self.subTest(rule=rule):
                tmp, art = copy_example()
                try:
                    edit(art, kind, old, new)
                    for k, o, n in EXTRA.get(rule, []):
                        edit(art, k, o, n)
                    rules = {f.rule for f in spec_lint.lint(art, SLUG)}
                    self.assertIn(rule, rules)
                finally:
                    tmp.cleanup()

    def test_core_section_cannot_be_na(self):
        tmp, art = copy_example()
        try:
            p = path_of(art, "spec")
            text = p.read_text(encoding="utf-8")
            body = spec_lint.Doc(p, text, "x").body_text("Edge cases & failure modes")
            p.write_text(text.replace(body, "\n\nn/a — nothing can go wrong\n\n"), encoding="utf-8")
            msgs = [f.msg for f in spec_lint.lint(art, SLUG, ("spec",)) if f.rule == "na-reason"]
            self.assertTrue(any("core section" in m for m in msgs), msgs)
        finally:
            tmp.cleanup()

    def test_code_is_not_a_placeholder(self):
        tmp, art = copy_example()
        try:
            edit(art, "design", "- **Request:** `{ \"token\": string }`",
                 "- **Request:** `{ \"token\": string }` returns `Promise<Invite>` to <ops@example.com>\n\n```ts\n// TODO later\nconst xs: Array<Invite> = []\n```")
            found = [str(f) for f in spec_lint.lint(art, SLUG, ("design",)) if f.rule == "placeholder"]
            self.assertEqual([], found)
        finally:
            tmp.cleanup()

    def test_placeholder_inside_mermaid_still_caught(self):
        tmp, art = copy_example()
        try:
            edit(art, "design", "invitee([Invitee]) -->|opens link| web", "invitee([<Actor>]) -->|opens link| web")
            self.assertIn("placeholder", {f.rule for f in spec_lint.lint(art, SLUG, ("design",))})
        finally:
            tmp.cleanup()

    def test_must_fr_needs_a_negative_ac(self):
        tmp, art = copy_example()
        try:
            edit(art, "spec", "| AC-FR4.2 | FR4 | negative |", "| AC-FR4.2 | FR4 | positive |")
            msgs = [f.msg for f in spec_lint.lint(art, SLUG, ("spec",)) if f.rule == "fr-ac"]
            self.assertTrue(any("negative" in m for m in msgs), msgs)
        finally:
            tmp.cleanup()

    def test_only_limits_kinds(self):
        tmp, art = copy_example()
        try:
            edit(art, "plan", "| BR1 | S3 | T3 | TC-T3.2 |\n", "")
            self.assertEqual([], spec_lint.lint(art, SLUG, ("spec",)))
            self.assertTrue(spec_lint.lint(art, SLUG, ("plan",)))
        finally:
            tmp.cleanup()


class Profiles(unittest.TestCase):
    def test_lite_needs_at_most_nine_sections(self):
        required = [n for n, pr, _ in spec_lint.SECTIONS["spec"] if "L" in pr]
        self.assertLessEqual(len(required), 9)

    def test_minimal_lite_spec_passes(self):
        with tempfile.TemporaryDirectory() as d:
            art = pathlib.Path(d)
            (art / "specs").mkdir()
            (art / "specs" / "empty-cart.md").write_text(LITE_SPEC, encoding="utf-8")
            self.assertEqual([], [str(f) for f in spec_lint.lint(art, "empty-cart")])

    def test_raw_template_fails(self):
        with tempfile.TemporaryDirectory() as d:
            art = pathlib.Path(d)
            (art / "specs").mkdir()
            text = (KIT / "templates" / "SPEC.md").read_text(encoding="utf-8").replace("`<slug>`", "`raw`")
            (art / "specs" / "raw.md").write_text(text, encoding="utf-8")
            rules = {f.rule for f in spec_lint.lint(art, "raw")}
            self.assertIn("placeholder", rules)
            self.assertIn("header", rules)  # "lite | standard | full" is not a profile

    def test_v1_files_are_not_linted(self):
        with tempfile.TemporaryDirectory() as d:
            art = pathlib.Path(d)
            (art / "specs").mkdir()
            (art / "specs" / "old.md").write_text("# SPEC: old\n\n- **Status:** approved\n\n## Problem\n\n`<x>`\n")
            p = cli("old", "--artifacts", str(art))
            self.assertEqual(0, p.returncode)
            self.assertIn("v1 files are not linted", p.stdout)


class Cli(unittest.TestCase):
    def test_finding_format_and_exit_code(self):
        tmp, art = copy_example()
        try:
            edit(art, "spec", "erDiagram", "classDiagram")
            p = cli(SLUG, "--artifacts", str(art), "--only", "spec")
            self.assertEqual(1, p.returncode)
            first = p.stdout.splitlines()[0]
            self.assertRegex(first, r"^\S+\.md:\d+ \[[a-z-]+\] \S")
            self.assertIn("rules: mermaid", p.stdout)
        finally:
            tmp.cleanup()

    def test_bad_only_is_usage_error(self):
        self.assertEqual(2, cli(SLUG, "--only", "nope").returncode)


class Hash(unittest.TestCase):
    def test_status_and_approval_do_not_change_hash(self):
        text = path_of(EXAMPLE, "spec").read_text(encoding="utf-8")
        h = spec_lint.content_hash(text)
        draft = text.replace("- **Status:** approved", "- **Status:** draft").replace(
            "- **Approved by:** Example Owner", "- **Approved by:** `<name>`"
        )
        self.assertEqual(h, spec_lint.content_hash(draft))

    def test_body_edit_changes_hash(self):
        text = path_of(EXAMPLE, "spec").read_text(encoding="utf-8")
        self.assertNotEqual(spec_lint.content_hash(text), spec_lint.content_hash(text.replace("7 days", "8 days")))

    def test_amendment_changes_hash(self):
        text = path_of(EXAMPLE, "spec").read_text(encoding="utf-8")
        amended = text.replace("|------|--------|-------------|\n", "|------|--------|-------------|\n| 2026-12-01 | add FR8 | x |\n")
        self.assertNotEqual(spec_lint.content_hash(text), spec_lint.content_hash(amended))

    def test_cli_hash_only_scope(self):
        p = cli(SLUG, "--hash", "--only", "design", "--artifacts", str(EXAMPLE))
        self.assertIn("artifacts/designs/team-invites.md", p.stdout)
        self.assertNotIn("artifacts/specs/team-invites.md", p.stdout)

    def test_cli_hash_rows(self):
        p = cli(SLUG, "--hash", "--artifacts", str(EXAMPLE))
        self.assertEqual(0, p.returncode)
        self.assertRegex(p.stdout, r"\| artifacts/specs/team-invites\.md \| [0-9a-f]{64} \|")


class Scaffold(unittest.TestCase):
    def test_sections_match_the_profile(self):
        for kind, rows in spec_lint.SECTIONS.items():
            for profile, code in spec_lint.PROFILES.items():
                if (kind, profile) == ("design", "lite"):
                    continue
                with self.subTest(kind=kind, profile=profile):
                    text, omitted = spec_lint.scaffold(kind, profile, "x")
                    want = [n for n, profs, _ in rows if not profs or code in profs]
                    self.assertEqual(want, re.findall(r"^## (.+)$", spec_lint.blank_comments(text), re.M))
                    self.assertEqual([n for n, _, _ in rows if n not in want], omitted)
                    self.assertNotIn("<slug>", text)
                    self.assertNotIn("${CLAUDE_PLUGIN_ROOT}", text)

    def test_spec_scaffold_lints_with_placeholders_only(self):
        for profile in spec_lint.PROFILES:
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as d:
                (pathlib.Path(d) / "specs").mkdir()
                (pathlib.Path(d) / "specs" / "x.md").write_text(spec_lint.scaffold("spec", profile, "x")[0], encoding="utf-8")
                rules = {f.rule for f in spec_lint.lint(d, "x", ("spec",))}
                self.assertIn("placeholder", rules)
                self.assertFalse(rules & {"header", "section-missing", "section-empty", "id-dup", "id-format", "ref"}, rules)

    def test_lite_spec_is_under_half_the_template(self):
        full = (KIT / "templates" / "SPEC.md").read_text(encoding="utf-8")
        self.assertLess(len(spec_lint.scaffold("spec", "lite", "x")[0]), len(full) / 2)

    def test_cli_takes_the_profile_from_the_spec(self):
        p = cli(SLUG, "--scaffold", "design", "--artifacts", str(EXAMPLE))
        self.assertEqual(0, p.returncode, p.stderr)
        self.assertIn("## Key flows", p.stdout)
        self.assertNotIn("## ADR links", p.stdout)
        self.assertIn("ADR links", p.stderr)  # omitted sections are named, so one can still be added

    def test_cli_usage_errors(self):
        for args in (("x", "--scaffold", "spec"), ("x", "--scaffold", "design", "--profile", "lite"),
                     ("x", "--scaffold", "nope", "--profile", "lite"), ("x", "--scaffold", "spec", "--profile", "huge")):
            with self.subTest(args=args), tempfile.TemporaryDirectory() as d:
                p = cli(*args, "--artifacts", d)
                self.assertEqual(2, p.returncode)
                self.assertEqual("", p.stdout)


class OutputCap(unittest.TestCase):
    def test_findings_are_capped_unless_all(self):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "specs").mkdir()
            (pathlib.Path(d) / "specs" / "x.md").write_text(spec_lint.scaffold("spec", "full", "x")[0], encoding="utf-8")
            total = len(spec_lint.lint(d, "x"))
            self.assertGreater(total, spec_lint.SHOWN)
            short, full = cli("x", "--artifacts", d), cli("x", "--all", "--artifacts", d)
            self.assertEqual((1, 1), (short.returncode, full.returncode))
            self.assertEqual(spec_lint.SHOWN, len(re.findall(r"^\S+:\d+ \[", short.stdout, re.M)))
            self.assertEqual(total, len(re.findall(r"^\S+:\d+ \[", full.stdout, re.M)))
            self.assertIn(f"{total - spec_lint.SHOWN} more", short.stdout)
            self.assertIn(f"{total} finding(s)", short.stdout)


class Templates(unittest.TestCase):
    def test_templates_match_section_table(self):
        self.assertEqual([], spec_lint.check_templates(KIT / "templates"))

    def test_heading_drift_detected(self):
        with tempfile.TemporaryDirectory() as d:
            for f in spec_lint.TEMPLATE_FILES.values():
                shutil.copy(KIT / "templates" / f, d)
            p = pathlib.Path(d) / "SPEC.md"
            p.write_text(p.read_text(encoding="utf-8").replace("## Business rules [S F]", "## Business rules [F]"))
            errs = spec_lint.check_templates(d)
            self.assertTrue(any("Business rules" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
