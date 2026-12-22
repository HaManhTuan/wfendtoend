#!/usr/bin/env python3
"""spec_lint — structure and traceability lint for wf v2 artifacts.

  spec_lint.py <slug> [--only research,spec,design,plan,tickets] [--artifacts DIR]
  spec_lint.py <slug> --hash [--artifacts DIR]       # content hashes for the spec review file
  spec_lint.py --check-templates DIR                 # template headings == SECTIONS table

Exit 0 clean, 1 findings, 2 usage error. Only files with `- **Template:** v2` are linted;
research files only with `- **Interview:** v2` (they are never hashed).
Findings: `path:line [rule] message`. Python 3 stdlib only.

This checks that an artifact is complete and traceable (sections filled, ids resolve,
every FR has acceptance criteria, design/plan/tickets cover every FR). It does not judge
whether a requirement is wise — that is the reviewer agents' and the approver's job.
"""

import hashlib
import json
import pathlib
import re
import subprocess
import sys

KINDS = ("research", "spec", "design", "plan", "tickets")
DIRS = {"research": "research", "spec": "specs", "design": "designs", "plan": "plans", "tickets": "tickets"}
TEMPLATE_FILES = {"spec": "SPEC.md", "design": "DESIGN.md", "plan": "PLAN.md", "tickets": "TICKETS.md"}
PROFILES = {"lite": "L", "standard": "S", "full": "F"}

# One table drives lint and the template markers (`## Heading [L S F]`, `[opt]` = may stay empty).
# (heading, profiles that require it, core) — a core section may not be `n/a`.
SECTIONS = {
    "spec": [
        ("Problem & context", "LSF", True),
        ("Goals & non-goals", "SF", True),
        ("Stakeholders & roles", "SF", True),
        ("Success metrics", "SF", False),
        ("Scope", "LSF", True),
        ("Use cases", "SF", True),
        ("Functional requirements", "LSF", True),
        ("Acceptance criteria", "LSF", True),
        ("Business rules", "SF", False),
        ("Roles & permissions", "SF", False),
        ("Data requirements", "SF", False),
        ("State model", "F", False),
        ("Interfaces", "SF", False),
        ("UI & screens", "SF", False),
        ("Notifications", "F", False),
        ("Non-functional requirements", "SF", False),
        ("External dependencies", "F", False),
        ("Edge cases & failure modes", "LSF", True),
        ("Constraints & assumptions", "SF", False),
        ("Sensitive surface", "LSF", True),
        ("Open questions", "LSF", True),
        ("Verification approach", "LSF", True),
        ("Release considerations", "F", False),
        ("Amendments", "", False),
        ("Approval", "", False),
    ],
    "design": [
        ("Summary", "SF", True),
        ("Design drivers", "SF", True),
        ("Current state", "SF", False),
        ("System context", "SF", True),
        ("Components", "SF", True),
        ("Key flows", "SF", True),
        ("Data design", "SF", False),
        ("API & event contracts", "SF", False),
        ("Concurrency & consistency", "SF", False),
        ("Error handling", "SF", True),
        ("Security design", "SF", True),
        ("Observability", "SF", False),
        ("Performance & capacity", "F", False),
        ("Configuration & flags", "F", False),
        ("Alternatives considered", "SF", True),
        ("Test strategy", "SF", True),
        ("Rollout & rollback", "SF", True),
        ("Open questions", "SF", True),
        ("ADR links", "F", False),
        ("Approval", "", False),
    ],
    "plan": [
        ("Objective", "LSF", True),
        ("Inputs", "LSF", True),
        ("Current state", "SF", False),
        ("Milestones", "F", False),
        ("Traceability", "LSF", True),
        ("Work breakdown", "LSF", True),
        ("Order & critical path", "SF", False),
        ("Environments & prerequisites", "SF", False),
        ("Definition of Done", "LSF", True),
        ("Risks", "LSF", True),
        ("Won't do", "SF", False),
        ("Open questions", "LSF", True),
        ("Approval", "", False),
    ],
    "tickets": [
        ("Dependency graph", "LSF", True),
        ("Ready frontier", "LSF", True),
        ("Tickets", "LSF", True),
    ],
}

# Rule ids (documented in templates/SPEC.md "Lint rules" and README).
RULES = {
    "header": "header lines: Template v2, Slug, Profile (SPEC), Status",
    "section-missing": "a section required by the profile is absent",
    "section-empty": "a required section has no content",
    "placeholder": "a `<prompt>`, TBD or TODO is left in the text",
    "na-reason": "`n/a` without a reason, or `n/a` on a core section",
    "id-dup": "the same id is defined twice",
    "id-format": "an id in a definition table has the wrong shape",
    "ref": "a referenced id is not defined",
    "fr-fields": "an FR lacks priority (Must/Should/Could/Won't), source, or use case (standard/full)",
    "fr-ac": "an FR has no acceptance criterion; a Must FR (standard/full) needs ≥ 2 incl. one negative",
    "ac-format": "an acceptance criterion lacks Given/When/Then, a valid type, or a matching FR",
    "uc-fields": "a use case lacks actor, preconditions, main/alternate/exception flows or postconditions",
    "nfr-measure": "an NFR has no measurable threshold",
    "mermaid": "a required Mermaid diagram is missing",
    "open-question": "an open question still blocks the next phase",
    "approval": "Status is approved but Approval names no approver",
    "design-trace": "an FR has no test in the DESIGN test strategy",
    "design-flow": "a use case behind a Must FR has no key flow in the DESIGN",
    "design-nfr": "an NFR is not addressed anywhere in the DESIGN",
    "design-stride": "full profile or sensitive surface needs a STRIDE table in Security design",
    "plan-trace": "an FR/NFR/BR is not traced to a plan step, ticket and test",
    "plan-step": "a plan step lacks covers, files, change, tests, run, expected or a valid size",
    "ticket-fields": "a ticket lacks a required field",
    "ticket-size": "a ticket is XL or has no valid size: split it",
    "ticket-test": "a ticket has no test case",
    "ticket-cover": "an FR is covered by no ticket",
}

# Research (interview v2) rules — separate from RULES, which the worked example mutates one by one.
RESEARCH_RULES = {
    "research-header": "research header: Slug, `Interview: v2`, a known Mode (and, for discover, a known Profile)",
    "research-context": "`## Known from context` is empty (facts with path:line, or `greenfield: no code yet`)",
    "qa-area": "a Q&A entry has no `**Area:**` line, or names an unknown area",
    "qa-user": "a Q&A entry has no `**User:**` line with the user's reply",
    "qa-heading": "a `###` heading in the Q&A log is not `### Q<n>.`, or a Q number is used twice",
    "coverage": "a required area of the profile has no answered Q (discover mode)",
    "premortem": "standard/full discover research has no answered `premortem` Q",
    "na-area": "an n.a. / defer answer carries more than one area",
    "profile-match": "the research profile differs from the SPEC profile",
    "mode": "a task with a SPEC needs `**Mode:** discover` in its research",
    "interview-review": "standard/full discover research needs `<slug>-interview-review.md` with every gap closed or user-accepted",
    "defer-open": "a deferred area has no SPEC Open questions row naming it `(area: <key>)` with Blocks = yes",
    "interview-version": "the SPEC says `- **Interview:** v2` but the research is not v2",
}

AREAS = ("problem", "roles", "flows", "rules", "data", "screens", "edge", "nfr", "scope", "constraints", "premortem")
MODES = ("discover", "grill-me", "cited", "evidence")
REQUIRED_AREAS = {
    "lite": ("problem", "flows", "rules", "edge", "scope", "constraints"),
    "standard": AREAS[:-1],
    "full": AREAS[:-1],
}
ANSWER_TOKEN_RE = re.compile(r"^`?(n\.a\.|defer)(?![\w])", re.IGNORECASE)

ID_RE = re.compile(r"\b(?:AC-FR\d+\.\d+|UC\d+|FR\d+|BR\d+|NFR\d+|SCR\d+|EC\d+)\b")
HTML_TAGS = {"br", "b", "i", "u", "em", "strong", "sub", "sup", "kbd", "code", "details", "summary", "small"}
PLACEHOLDER_RE = re.compile(r"<(/?)([A-Za-z][^<>\n]{0,120})>|\b(TBD|TODO|FIXME)\b")
NA_RE = re.compile(r"^\s*n/?a\b(.*)$", re.IGNORECASE | re.DOTALL)
NA_REASON_RE = re.compile(r"^\s*[—–:\-]\s*\S.{3,}", re.DOTALL)
STRIDE = ["spoofing", "tampering", "repudiation", "information disclosure", "denial of service", "elevation of privilege"]


class Finding:
    def __init__(self, path, line, rule, msg):
        self.path, self.line, self.rule, self.msg = path, line, rule, msg

    def __str__(self):
        return f"{self.path}:{self.line} [{self.rule}] {self.msg}"

    def __repr__(self):
        return str(self)


# ---------------------------------------------------------------- parsing


def blank_comments(text):
    """Replace HTML comments with blank lines so line numbers survive."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def header_value(text, key):
    m = re.search(r"^- \*\*" + re.escape(key) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip().strip("`").strip() if m else None


def is_v2(text):
    return (header_value(text, "Template") or "").lower() == "v2"


def interview_v2(text):
    return (header_value(text, "Interview") or "").lower() == "v2"


def answer_kind(answer):
    """`na` / `defer` when the answer starts with that token (BR13), else `answer`."""
    m = ANSWER_TOKEN_RE.match(answer.strip())
    if not m:
        return "answer"
    return "na" if m.group(1).lower() == "n.a." else "defer"


def heading_name(raw):
    return re.sub(r"\s*\[[^\]]*\]\s*$", "", raw).strip()


def norm_heading(name):
    return re.sub(r"\s+", " ", heading_name(name)).casefold()


class Doc:
    def __init__(self, path, text, display):
        self.path = path
        self.display = display
        self.raw = text
        self.text = blank_comments(text)
        self.lines = self.text.split("\n")
        self.sections = {}  # norm name -> (start_line_no (1-based heading), body lines [(no, line)])
        current = None
        for no, line in enumerate(self.lines, 1):
            m = re.match(r"^##[ \t]+(.+?)\s*$", line)
            if m and not line.startswith("###"):
                current = norm_heading(m.group(1))
                self.sections.setdefault(current, (no, []))
                continue
            if current is not None:
                self.sections[current][1].append((no, line))

    def has(self, name):
        return norm_heading(name) in self.sections

    def line_of(self, name):
        return self.sections.get(norm_heading(name), (1, []))[0]

    def body(self, name):
        return self.sections.get(norm_heading(name), (1, []))[1]

    def body_text(self, name):
        return "\n".join(l for _, l in self.body(name))

    def finding(self, line, rule, msg):
        return Finding(self.display, line, rule, msg)


def meaningful(numbered):
    """Lines that carry content: no blanks, no table header/separator rows, no sub-headings."""
    lines = [(no, l) for no, l in numbered if l.strip()]
    out = []
    for i, (no, l) in enumerate(lines):
        s = l.strip()
        if re.match(r"^\|?[\s:|-]+\|[\s:|-]*$", s):
            continue
        nxt = lines[i + 1][1].strip() if i + 1 < len(lines) else ""
        if s.startswith("|") and re.match(r"^\|?[\s:|-]+\|[\s:|-]*$", nxt):
            continue  # table header
        if s.startswith("#"):
            continue
        out.append((no, l))
    return out


def tables(numbered):
    """Markdown tables in a section: [(headers_lower, [(line_no, cells)])]."""
    result, i = [], 0
    lines = [(no, l) for no, l in numbered]
    while i < len(lines):
        no, l = lines[i]
        if l.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1][1]):
            headers = [c.strip().casefold() for c in split_row(l)]
            rows, j = [], i + 2
            while j < len(lines) and lines[j][1].strip().startswith("|"):
                rows.append((lines[j][0], [c.strip() for c in split_row(lines[j][1])]))
                j += 1
            result.append((headers, rows))
            i = j
        else:
            i += 1
    return result


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return re.split(r"(?<!\\)\|", s)


def col(headers, *names):
    for n in names:
        for i, h in enumerate(headers):
            if h == n or h.startswith(n):
                return i
    return None


def cell(cells, idx):
    if idx is None or idx >= len(cells):
        return ""
    return cells[idx].strip()


def clean(value):
    return value.strip().strip("`*").strip()


def empty_value(value):
    v = clean(value)
    return not v or v in {"—", "-", "–"} or bool(PLACEHOLDER_RE.fullmatch(v))


def placeholders(numbered):
    """`<prompt>` / TBD left in prose. Code is not prose: fenced blocks (except mermaid) are skipped, and an
    inline code span counts only when the whole span is a placeholder (the templates' `<x>` form)."""
    fence = None
    for no, line in numbered:
        s = line.strip()
        if s.startswith("```"):
            if fence is None:
                fence = "mermaid" if re.match(r"^```\s*mermaid\b", s) else "code"
            else:
                fence = None
            continue
        if fence == "code":
            continue
        parts = re.split(r"(`[^`]*`)", line)
        for part in parts:
            if part.startswith("`") and part.endswith("`") and len(part) > 1:
                inner = part[1:-1].strip()
                m = PLACEHOLDER_RE.fullmatch(inner)
                if m and m.group(2) is not None and not is_html(m.group(2)):
                    yield no, inner
                continue
            for m in PLACEHOLDER_RE.finditer(part):
                if m.group(2) is not None and (is_html(m.group(2)) or "@" in m.group(2)):
                    continue  # <br>, <user@example.com> autolinks
                yield no, m.group(0)


def is_html(inner):
    return re.split(r"[\s/>]", inner, maxsplit=1)[0].casefold() in HTML_TAGS


def mermaid_blocks(numbered):
    """[(line_no, first keyword)] for each ```mermaid block."""
    out, inside, start = [], False, None
    for no, line in numbered:
        s = line.strip()
        if not inside and re.match(r"^```\s*mermaid\b", s):
            inside, start = True, no
            continue
        if inside and s.startswith("```"):
            inside = False
            continue
        if inside and start is not None and s and not s.startswith("%%"):
            out.append((start, s.split()[0]))
            start = None
    return out


def subsections(numbered, prefix):
    """`### <prefix><n> — title` blocks: {id: (line_no, [(no, line)])}."""
    out, current = {}, None
    for no, line in numbered:
        m = re.match(r"^###[ \t]+(" + prefix + r"\d+)\b", line)
        if m:
            current = m.group(1)
            if current in out:
                out[current + "#dup"] = (no, [])
                current = current + "#dup"
            else:
                out[current] = (no, [])
            continue
        if line.startswith("## "):
            current = None
        if current:
            out[current][1].append((no, line))
    return out


def field(block, name):
    """Value of `- **Name:** value` (plus indented continuation) inside a block, and its line."""
    for idx, (no, line) in enumerate(block):
        m = re.match(r"^\s*[-*]\s+\*\*" + re.escape(name) + r":?\*\*:?[ \t]*(.*)$", line, re.IGNORECASE)
        if m:
            value = m.group(1).strip()
            if not value:  # value on the following indented lines / table
                cont = []
                for no2, l2 in block[idx + 1:]:
                    if re.match(r"^\s*[-*]\s+\*\*[^*]+\*\*", l2) and not l2.startswith("    "):
                        break
                    if l2.strip():
                        cont.append(l2.strip())
                value = " ".join(cont)
            return value, no
    return None, None


# ---------------------------------------------------------------- generic checks


def check_sections(doc, kind, profile):
    out = []
    code = PROFILES.get(profile, "F")
    status = (header_value(doc.text, "Status") or "").lower()
    for name, profs, core in SECTIONS[kind]:
        required = code in profs
        present = doc.has(name)
        if not present:
            if required:
                out.append(doc.finding(1, "section-missing", f"section `## {name}` is required for profile {profile}"))
            continue
        if name == "Approval":
            if status == "approved":
                who, no = field(doc.body(name), "Approved by")
                if who is None or empty_value(who):
                    out.append(doc.finding(no or doc.line_of(name), "approval", "Status is approved but **Approved by** is empty"))
            continue
        if not profs:  # optional (Amendments)
            out += [doc.finding(no, "placeholder", f"`{ph}` left in `## {name}`") for no, ph in placeholders(doc.body(name))]
            continue
        content = meaningful(doc.body(name))
        if not content:
            if required:
                out.append(doc.finding(doc.line_of(name), "section-empty", f"`## {name}` has no content"))
            continue
        joined = "\n".join(l.strip().strip("_*") for _, l in content)
        na = NA_RE.match(joined)
        if na:
            if core:
                out.append(doc.finding(content[0][0], "na-reason", f"`## {name}` is a core section and cannot be n/a"))
            elif not NA_REASON_RE.match(na.group(1)):
                out.append(doc.finding(content[0][0], "na-reason", f"`## {name}`: write `n/a — <why>`"))
            continue
        out += [doc.finding(no, "placeholder", f"`{ph}` left in `## {name}`") for no, ph in placeholders(doc.body(name))]
    return out


def section_is_na(doc, name):
    content = meaningful(doc.body(name))
    joined = "\n".join(l.strip().strip("_*") for _, l in content)
    return bool(NA_RE.match(joined))


def check_header(doc, kind, slug):
    out = []
    if (header_value(doc.text, "Slug") or "") != slug:
        out.append(doc.finding(1, "header", f"`- **Slug:** {slug}` missing or different"))
    if kind == "spec":
        prof = (header_value(doc.text, "Profile") or "").lower()
        if prof not in PROFILES:
            out.append(doc.finding(1, "header", "`- **Profile:**` must be lite, standard or full"))
    if kind in ("spec", "design", "plan"):
        st = (header_value(doc.text, "Status") or "").lower()
        if st not in ("draft", "approved"):
            out.append(doc.finding(1, "header", "`- **Status:**` must be draft or approved"))
    return out


def check_open_questions(doc):
    out = []
    for headers, rows in tables(doc.body("Open questions")):
        bi = col(headers, "blocks")
        if bi is None:
            continue
        for no, cells in rows:
            if clean(cell(cells, bi)).lower().startswith("yes"):
                out.append(doc.finding(no, "open-question", "a question still blocks the next phase: answer it or record a waiver"))
    return out


# ---------------------------------------------------------------- research


QA_LINE_RE = re.compile(r"^\s*\*\*(Area|User|A):\*\*[ \t]*(.*)$")


class QA:
    def __init__(self, qid, no):
        self.id, self.no = qid, no
        self.areas, self.area_no = None, no
        self.user, self.user_no = None, no
        self.answer, self.answer_no = None, no

    @property
    def answered(self):
        return self.answer is not None and not empty_value(self.answer)

    @property
    def kind(self):
        return answer_kind(self.answer or "")


class Research:
    def __init__(self, doc):
        self.doc = doc
        self.mode = (header_value(doc.text, "Mode") or "").lower()
        self.profile = first_word(header_value(doc.text, "Profile"))
        self.qas = []


def parse_research(doc):
    rs = Research(doc)
    for qid, (no, block) in subsections(doc.body("Q&A log"), "Q").items():
        if qid.endswith("#dup"):
            continue
        qa = QA(qid, no)
        cut = next((i for i, (_, l) in enumerate(block) if l.startswith("###")), len(block))
        block = block[:cut]  # a malformed `###` heading ends the block; check_research reports it
        for idx, (lno, line) in enumerate(block):
            m = QA_LINE_RE.match(line)
            if not m:
                continue
            key, value = m.group(1), m.group(2).strip()
            if not value:  # value on the next non-empty line
                for _, l2 in block[idx + 1:]:
                    if l2.strip():
                        value = "" if QA_LINE_RE.match(l2) or l2.startswith("#") else l2.strip()
                        break
            if key == "Area":
                qa.areas, qa.area_no = [a.strip().strip("`").lower() for a in value.split(",") if a.strip()], lno
            elif key == "User":
                qa.user, qa.user_no = value, lno
            else:
                qa.answer, qa.answer_no = value, lno
        rs.qas.append(qa)
    rs.qas.sort(key=lambda q: int(q.id[1:]))
    return rs


def check_research(doc, slug):
    out = []
    if (header_value(doc.text, "Slug") or "") != slug:
        out.append(doc.finding(1, "research-header", f"`- **Slug:** {slug}` missing or different"))
    rs = parse_research(doc)
    if rs.mode not in MODES:
        out.append(doc.finding(1, "research-header", "`- **Mode:**` must be " + ", ".join(MODES)))
    context = [(no, l) for no, l in meaningful(doc.body("Known from context")) if not list(placeholders([(no, l)]))]
    if not context:
        out.append(doc.finding(doc.line_of("Known from context"), "research-context",
                               "`## Known from context` is empty: facts with path:line, or `greenfield: no code yet`"))
    seen = set()
    for no, line in doc.body("Q&A log"):
        if not line.startswith("###"):
            continue
        m = re.match(r"^###[ \t]+Q(\d+)\.", line)
        if not m:
            out.append(doc.finding(no, "qa-heading", f"`{line.strip()[:60]}` is not a Q heading: use `### Q<n>. <question>`"))
        elif m.group(1) in seen:
            out.append(doc.finding(no, "qa-heading", f"Q{m.group(1)} is used twice: number Q entries uniquely"))
        else:
            seen.add(m.group(1))
    for qa in rs.qas:
        if not qa.areas:
            out.append(doc.finding(qa.no, "qa-area", f"{qa.id} has no area (`**Area:** <key>`)"))
        else:
            for a in qa.areas:
                if a not in AREAS:
                    out.append(doc.finding(qa.area_no, "qa-area", f"{qa.id}: unknown area `{a}` (use {', '.join(AREAS)})"))
        if qa.user is None or empty_value(qa.user):
            out.append(doc.finding(qa.no, "qa-user", f"{qa.id} has no User line (`**User:**` with the user's reply)"))
    art = doc.path.parent.parent
    spec_path = art / DIRS["spec"] / f"{slug}.md"
    if spec_path.is_file() and rs.mode != "discover":
        out.append(doc.finding(1, "mode", f"a task with a SPEC needs Mode discover (research says `{rs.mode or 'nothing'}`)"))
    if rs.mode != "discover":
        return out, rs
    if rs.profile not in REQUIRED_AREAS:
        out.append(doc.finding(1, "research-header", "profile missing or unknown: `- **Profile:** lite | standard | full`"))
    else:
        spec_text = spec_path.read_text(encoding="utf-8", errors="replace") if spec_path.is_file() else ""
        spec_profile = first_word(header_value(spec_text, "Profile"))
        if spec_profile and spec_profile != rs.profile:
            out.append(doc.finding(1, "profile-match", f"research profile {rs.profile} ≠ SPEC profile {spec_profile}"))
    for qa in rs.qas:
        if qa.answered and qa.kind != "answer" and len(qa.areas or []) > 1:
            out.append(doc.finding(qa.area_no or qa.no, "na-area",
                                   f"{qa.id}: an n.a. / defer answer must carry exactly one area (has {', '.join(qa.areas)})"))
    if rs.profile not in REQUIRED_AREAS or waiver_typed(art, slug):
        return out, rs
    covered = {a for qa in rs.qas if qa.answered for a in (qa.areas or [])}
    missing = [a for a in REQUIRED_AREAS[rs.profile] if a not in covered]
    if missing:
        out.append(doc.finding(doc.line_of("Q&A log"), "coverage", "area not covered: " + ", ".join(missing)))
    if rs.profile != "lite" and "premortem" not in covered:
        out.append(doc.finding(doc.line_of("Q&A log"), "premortem",
                               "pre-mortem missing: ask the user why this would fail in 3 months (`**Area:** premortem`)"))
    return out, rs


def first_word(value):
    words = (value or "").lower().split()
    return words[0].strip("`—-") if words else ""


def _norm(text):
    return re.sub(r"\s+", " ", text.strip().strip("`")).lower()


def fingerprint(a, b):
    """Binds a user's acceptance to one finding: R = rule|finding, I = area|gap. Rewording breaks it on purpose."""
    text = re.sub(r"\s+", " ", f"{a}|{b}").strip().casefold()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def log_rows(art_dir):
    """Rows of artifacts/.wf/waivers.log (written only from text the user typed)."""
    try:
        log = (pathlib.Path(art_dir) / ".wf" / "waivers.log").read_text(encoding="utf-8", errors="replace")
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
        return []
    rows = []
    for line in log.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def accepted_typed(art_dir, slug, finding, fp):
    """True when the user typed `accept finding: <finding> …` for this slug while the finding read as it does now."""
    return bool(fp) and any(
        r.get("kind") == "accept" and r.get("slug") == slug and r.get("finding") == finding and r.get("fingerprint") == fp
        for r in log_rows(art_dir)
    )


def waiver_typed(art_dir, slug):
    """True when the `## Waiver` User text of the research matches a `skip grill:` the user typed (waivers.log)."""
    art = pathlib.Path(art_dir)
    try:
        text = (art / "research" / f"{slug}.md").read_text(encoding="utf-8", errors="replace")
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
        return False
    m = re.search(r"^##[ \t]+Waiver[ \t]*$", text, re.MULTILINE)
    if not m:
        return False
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, re.MULTILINE)
    body = rest[: nxt.start()] if nxt else rest
    m = re.search(r"\*\*User text:\*\*[ \t]*(.+)", body)
    if not m:
        return False
    claimed = m.group(1).strip().strip("`").strip()
    if not claimed or claimed.startswith("<") or claimed.startswith("_(") or claimed.lower() in {"tbd", "todo", "n/a"}:
        return False
    return any(r.get("kind") == "grill" and _norm(str(r.get("text", ""))) == _norm(claimed) for r in log_rows(art))


def needs_interview_review(art_dir, slug, rs):
    """BR11, BR12: standard/full discover research without a typed waiver."""
    return rs.mode == "discover" and rs.profile in ("standard", "full") and not waiver_typed(art_dir, slug)


def deferred_areas(rs):
    """BR9: areas whose latest answered Q (by number) is a `defer` answer."""
    latest = {}
    for qa in rs.qas:  # sorted by number
        if qa.answered:
            for a in qa.areas or []:
                latest[a] = qa
    return [(a, qa) for a, qa in latest.items() if qa.kind == "defer"]


def check_spec_interview(spec_doc, rs, art_dir, slug):
    """FR19 (defer-open) and FR20 (interview-version): spec-kind checks that read the research."""
    out = []
    if interview_v2(spec_doc.text) and rs is None:
        no = next((i for i, l in enumerate(spec_doc.lines, 1) if l.startswith("- **Interview:**")), 1)
        out.append(spec_doc.finding(no, "interview-version",
                                    f"the SPEC says `Interview: v2` but artifacts/research/{slug}.md is not v2: convert it "
                                    "(`- **Interview:** v2`, Area/User lines, Known from context) and ask the missing areas"))
    if rs is None or rs.mode != "discover" or waiver_typed(art_dir, slug):
        return out
    blocking = []
    for headers, rows in tables(spec_doc.body("Open questions")):
        bi = col(headers, "blocks")
        if bi is None:
            continue
        for _, cells in rows:
            if clean(cell(cells, bi)).lower().startswith("yes"):
                blocking.append(" ".join(cells).lower())
    for area, qa in deferred_areas(rs):
        if not any(re.search(r"\(area:\s*" + re.escape(area) + r"\s*\)", row) for row in blocking):
            out.append(spec_doc.finding(spec_doc.line_of("Open questions"), "defer-open",
                                        f"deferred area {area} ({qa.id}) has no blocking open question: add "
                                        f"`| <question> (area: {area}) | yes | <owner> |`"))
    return out


def doc_at(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        display = path.resolve().relative_to(pathlib.Path.cwd().resolve()).as_posix()
    except ValueError:
        display = path.as_posix()
    return Doc(path, text, display)


def check_interview_review(art_dir, slug, rs):
    """FR14, FR18, BR7, BR10, BR15: the interview review file of a standard/full discover research."""
    rdoc = rs.doc
    path = pathlib.Path(art_dir) / "reviews" / f"{slug}-interview-review.md"
    if not path.is_file():
        return [rdoc.finding(rdoc.line_of("Q&A log"), "interview-review",
                             f"interview review missing: artifacts/reviews/{slug}-interview-review.md — run the "
                             "`interview-reviewer` agent once every area is covered")]
    doc, out = doc_at(path), []
    qnos = {int(q.id[1:]) for q in rs.qas}
    m = re.fullmatch(r"Q(\d+)", (header_value(doc.text, "Last Q at review") or "").strip())
    last = int(m.group(1)) if m else None
    if last is None:
        out.append(doc.finding(1, "interview-review", "`- **Last Q at review:** Q<n>` missing"))
    elif last not in qnos:
        out.append(doc.finding(1, "interview-review", f"Last Q at review Q{last} is not in the research Q&A log"))
    output = "\n".join(l for _, l in doc.body("Reviewer output"))
    read = re.search(r"Last Q read:\s*Q(\d+)", output)
    if not read:
        out.append(doc.finding(doc.line_of("Reviewer output"), "interview-review",
                               "`## Reviewer output` has no `Last Q read: Q<n>` line: paste the reviewer's reply verbatim"))
    elif last is not None and int(read.group(1)) != last:
        out.append(doc.finding(1, "interview-review",
                               f"Last Q at review Q{last} differs from the reviewer's `Last Q read: Q{read.group(1)}`"))
    gaps = {}
    found = tables(doc.body("Gaps"))
    if found:
        head, rows = found[0]
        for no, cells in rows:
            row = {h: clean(c) for h, c in zip(head, cells)}
            gid = row.get("id", "").upper()
            if gid:
                gaps.setdefault(gid, (no, row))
    for gid in sorted(set(re.findall(r"\bI\d+\b", output)) - set(gaps), key=lambda g: int(g[1:])):
        out.append(doc.finding(doc.line_of("Reviewer output"), "interview-review", f"{gid} from the reviewer has no row in `## Gaps`"))
    for gid, (no, row) in sorted(gaps.items(), key=lambda kv: kv[1][0]):
        status = row.get("status", "").strip("*_ ").lower()
        label = f"{gid} ({row.get('area', '')}: {row.get('gap', '')[:60]})"
        if status == "closed":
            cm = re.fullmatch(r"Q(\d+)", row.get("closed by", "").strip())
            if not cm:
                out.append(doc.finding(no, "interview-review", f"{label} is closed without a `Q<n>` in Closed by"))
            elif int(cm.group(1)) not in qnos:
                out.append(doc.finding(no, "interview-review", f"{gid} closed by a missing Q{cm.group(1)}"))
            elif last is not None and int(cm.group(1)) <= last:
                out.append(doc.finding(no, "interview-review",
                                       f"{gid} closed by Q{cm.group(1)}, which is not after Q{last} (Last Q at review)"))
        elif status == "accepted":
            if not accepted_typed(art_dir, slug, gid, fingerprint(row.get("area", ""), row.get("gap", ""))):
                out.append(doc.finding(no, "interview-review",
                                       f"{label} is marked accepted, but the user never typed `accept finding: {gid} <reason>` "
                                       "for this Area and Gap"))
        else:
            out.append(doc.finding(no, "interview-review",
                                   f"{label} is open: ask its question as a new Q, or the user types `accept finding: {gid} <reason>`"))
    return out


# ---------------------------------------------------------------- spec


class Spec:
    def __init__(self, doc):
        self.doc = doc
        self.profile = (header_value(doc.text, "Profile") or "").lower()
        self.frs = {}  # id -> dict(line, priority, source, uc)
        self.acs = {}  # id -> dict(line, fr, type)
        self.ucs = {}
        self.defined = set()
        self.nfrs, self.brs = {}, {}
        self.sensitive = clean(" ".join(l for _, l in meaningful(doc.body("Sensitive surface")))).lower()


def parse_spec(doc, out):
    sp = Spec(doc)

    def define(id_, no, store, data):
        if id_ in sp.defined:
            out.append(doc.finding(no, "id-dup", f"`{id_}` is defined twice"))
        sp.defined.add(id_)
        store[id_] = data

    for headers, rows in tables(doc.body("Functional requirements")):
        ii, pi, si, ui = col(headers, "id"), col(headers, "priority"), col(headers, "source"), col(headers, "use case")
        if ii is None:
            continue
        for no, cells in rows:
            fid = clean(cell(cells, ii))
            if not re.fullmatch(r"FR\d+", fid):
                if fid:
                    out.append(doc.finding(no, "id-format", f"FR id `{fid}` should look like FR1"))
                continue
            define(fid, no, sp.frs, {"line": no, "priority": clean(cell(cells, pi)), "source": cell(cells, si), "uc": cell(cells, ui)})
    for headers, rows in tables(doc.body("Acceptance criteria")):
        ii, fi, ti = col(headers, "id"), col(headers, "fr"), col(headers, "type")
        gi, wi, thi = col(headers, "given"), col(headers, "when"), col(headers, "then")
        if ii is None:
            continue
        for no, cells in rows:
            aid = clean(cell(cells, ii))
            m = re.fullmatch(r"AC-(FR\d+)\.\d+", aid)
            if not m:
                if aid:
                    out.append(doc.finding(no, "id-format", f"AC id `{aid}` should look like AC-FR1.1"))
                continue
            define(aid, no, sp.acs, {"line": no, "fr": m.group(1), "type": clean(cell(cells, ti)).lower()})
            if clean(cell(cells, fi)) and clean(cell(cells, fi)) != m.group(1):
                out.append(doc.finding(no, "ac-format", f"`{aid}` is filed under {clean(cell(cells, fi))}, not {m.group(1)}"))
            if sp.acs[aid]["type"] not in ("positive", "negative", "edge"):
                out.append(doc.finding(no, "ac-format", f"`{aid}` type must be positive, negative or edge"))
            for idx, label in ((gi, "Given"), (wi, "When"), (thi, "Then")):
                if empty_value(cell(cells, idx)):
                    out.append(doc.finding(no, "ac-format", f"`{aid}` has no {label}"))
    for uid, (no, block) in subsections(doc.body("Use cases"), "UC").items():
        if uid.endswith("#dup"):
            out.append(doc.finding(no, "id-dup", f"`{uid[:-4]}` is defined twice"))
            continue
        define(uid, no, sp.ucs, {"line": no})
        for f in ("Actor", "Preconditions", "Main flow", "Alternate flows", "Exception flows", "Postconditions"):
            value, _ = field(block, f)
            if value is None or empty_value(value):
                out.append(doc.finding(no, "uc-fields", f"`{uid}` has no **{f}**"))
    for name, prefix, store in (("Business rules", "BR", sp.brs), ("Non-functional requirements", "NFR", sp.nfrs)):
        for headers, rows in tables(doc.body(name)):
            ii = col(headers, "id")
            if ii is None:
                continue
            mi = col(headers, "measure", "metric", "threshold")
            for no, cells in rows:
                rid = clean(cell(cells, ii))
                if not re.fullmatch(prefix + r"\d+", rid):
                    if rid:
                        out.append(doc.finding(no, "id-format", f"`{rid}` in `## {name}` should look like {prefix}1"))
                    continue
                define(rid, no, store, {"line": no})
                if prefix == "NFR" and (mi is None or not re.search(r"\d", cell(cells, mi))):
                    out.append(doc.finding(no, "nfr-measure", f"`{rid}` needs a number in its measure / threshold"))
    for name, prefix in (("UI & screens", "SCR"), ("Edge cases & failure modes", "EC")):
        for headers, rows in tables(doc.body(name)):
            ii = col(headers, "id")
            if ii is None:
                continue
            for no, cells in rows:
                rid = clean(cell(cells, ii))
                if re.fullmatch(prefix + r"\d+", rid):
                    define(rid, no, {}, None)
    return sp


def check_spec(doc, slug):
    out = check_header(doc, "spec", slug)
    sp = parse_spec(doc, out)
    profile = sp.profile if sp.profile in PROFILES else "full"
    out += check_sections(doc, "spec", profile)
    strict = profile in ("standard", "full")
    for fid, fr in sp.frs.items():
        pr = fr["priority"].lower().replace("’", "'")
        if pr not in ("must", "should", "could", "won't", "wont"):
            out.append(doc.finding(fr["line"], "fr-fields", f"`{fid}` priority must be Must, Should, Could or Won't"))
        if empty_value(fr["source"]):
            out.append(doc.finding(fr["line"], "fr-fields", f"`{fid}` has no source (Q-id, stakeholder, BR or document)"))
        if strict and not re.search(r"\bUC\d+\b", fr["uc"]):
            out.append(doc.finding(fr["line"], "fr-fields", f"`{fid}` names no use case"))
        acs = [a for a in sp.acs.values() if a["fr"] == fid]
        if pr.startswith("won"):
            continue
        if not acs:
            out.append(doc.finding(fr["line"], "fr-ac", f"`{fid}` has no acceptance criterion"))
        elif strict and pr == "must":
            if len(acs) < 2:
                out.append(doc.finding(fr["line"], "fr-ac", f"`{fid}` is Must: needs ≥ 2 acceptance criteria"))
            if not any(a["type"] == "negative" for a in acs):
                out.append(doc.finding(fr["line"], "fr-ac", f"`{fid}` is Must: needs a negative acceptance criterion"))
    for aid, ac in sp.acs.items():
        if ac["fr"] not in sp.frs:
            out.append(doc.finding(ac["line"], "ref", f"`{aid}` points at {ac['fr']}, which is not defined"))
    out += check_refs(doc, sp.defined)
    for name, kw, label in (("Data requirements", "erDiagram", "ERD"), ("State model", "stateDiagram", "state diagram")):
        if doc.has(name) and meaningful(doc.body(name)) and not section_is_na(doc, name):
            if not any(k.startswith(kw) for _, k in mermaid_blocks(doc.body(name))):
                out.append(doc.finding(doc.line_of(name), "mermaid", f"`## {name}` needs a ```mermaid {kw} block ({label})"))
    out += check_open_questions(doc)
    return out, sp


def check_refs(doc, defined, extra_ok=()):
    out, seen = [], set()
    for no, line in enumerate(doc.lines, 1):
        for m in ID_RE.finditer(line):
            i = m.group(0)
            if i not in defined and i not in extra_ok and (i, no) not in seen:
                seen.add((i, no))
                out.append(doc.finding(no, "ref", f"`{i}` is not defined in the SPEC"))
    return out


# ---------------------------------------------------------------- design / plan / tickets


def check_design(doc, slug, sp):
    out = check_header(doc, "design", slug)
    profile = sp.profile if sp else "full"
    out += check_sections(doc, "design", profile)
    if not sp:
        return out
    out += check_refs(doc, sp.defined)
    if doc.has("System context") and not any(k in ("flowchart", "graph") or k.startswith("C4") for _, k in mermaid_blocks(doc.body("System context"))):
        out.append(doc.finding(doc.line_of("System context"), "mermaid", "`## System context` needs a ```mermaid flowchart or C4 block"))
    flows = doc.body_text("Key flows")
    if doc.has("Key flows") and not any(k == "sequenceDiagram" for _, k in mermaid_blocks(doc.body("Key flows"))):
        out.append(doc.finding(doc.line_of("Key flows"), "mermaid", "`## Key flows` needs at least one ```mermaid sequenceDiagram"))
    must_ucs = set()
    for fr in sp.frs.values():
        if fr["priority"].lower() == "must":
            must_ucs.update(re.findall(r"\bUC\d+\b", fr["uc"]))
    for uc in sorted(must_ucs, key=lambda u: int(u[2:])):
        if uc in sp.ucs and not re.search(r"\b" + uc + r"\b", flows):
            out.append(doc.finding(doc.line_of("Key flows"), "design-flow", f"`{uc}` backs a Must FR but has no key flow"))
    tests = doc.body_text("Test strategy")
    for fid, fr in sp.frs.items():
        if fr["priority"].lower().startswith("won"):
            continue
        if not re.search(r"\b" + fid + r"\b", tests):
            out.append(doc.finding(doc.line_of("Test strategy"), "design-trace", f"`{fid}` has no test in `## Test strategy`"))
    for nid in sp.nfrs:
        if not re.search(r"\b" + nid + r"\b", doc.text):
            out.append(doc.finding(doc.line_of("Design drivers"), "design-nfr", f"`{nid}` is not addressed anywhere in the DESIGN"))
    sensitive = sp.sensitive and not sp.sensitive.startswith("none")
    if profile == "full" or sensitive:
        sec = doc.body_text("Security design").lower()
        missing = [s for s in STRIDE if s not in sec]
        if missing:
            out.append(doc.finding(doc.line_of("Security design"), "design-stride", "STRIDE table missing: " + ", ".join(missing)))
    out += check_open_questions(doc)
    return out


def check_plan(doc, slug, sp, ticket_ids):
    out = check_header(doc, "plan", slug)
    profile = sp.profile if sp else "full"
    out += check_sections(doc, "plan", profile)
    steps = subsections(doc.body("Work breakdown"), "S")
    for sid, (no, block) in steps.items():
        if sid.endswith("#dup"):
            out.append(doc.finding(no, "id-dup", f"`{sid[:-4]}` is defined twice"))
            continue
        for f in ("Covers", "Files", "Change", "Tests", "Run", "Expected", "Size"):
            value, _ = field(block, f)
            if value is None or empty_value(value):
                out.append(doc.finding(no, "plan-step", f"`{sid}` has no **{f}**"))
        size, sno = field(block, "Size")
        if size is not None and clean(size).split()[0:1] and clean(size).split()[0].upper() not in ("XS", "S", "M", "L"):
            out.append(doc.finding(sno or no, "plan-step", f"`{sid}` size must be XS, S, M or L — split anything bigger"))
    if not sp:
        return out
    out += check_refs(doc, sp.defined)
    traced = {}
    for headers, rows in tables(doc.body("Traceability")):
        ri, si, ti, tsi = col(headers, "requirement"), col(headers, "plan step", "step"), col(headers, "ticket"), col(headers, "test")
        if ri is None:
            continue
        for no, cells in rows:
            for rid in ID_RE.findall(cell(cells, ri)):
                traced[rid] = no
            for s in re.findall(r"\bS\d+\b", cell(cells, si)):
                if s not in steps:
                    out.append(doc.finding(no, "ref", f"step `{s}` is not in `## Work breakdown`"))
            if not re.search(r"\bS\d+\b", cell(cells, si)):
                out.append(doc.finding(no, "plan-trace", "row names no plan step"))
            tcell = cell(cells, ti)
            if ticket_ids is not None:
                for t in re.findall(r"\bT\d+\b", tcell):
                    if t not in ticket_ids:
                        out.append(doc.finding(no, "ref", f"ticket `{t}` is not in the TICKETS file"))
            if profile != "lite" and not re.search(r"\bT\d+\b", tcell):
                out.append(doc.finding(no, "plan-trace", "row names no ticket"))
            if empty_value(cell(cells, tsi)):
                out.append(doc.finding(no, "plan-trace", "row names no test"))
    for group in (sp.frs, sp.nfrs, sp.brs):
        for rid in group:
            if rid in sp.frs and sp.frs[rid]["priority"].lower().startswith("won"):
                continue
            if rid not in traced:
                out.append(doc.finding(doc.line_of("Traceability"), "plan-trace", f"`{rid}` is not in the traceability table"))
    out += check_open_questions(doc)
    return out


def ticket_blocks(doc):
    return subsections(doc.body("Tickets"), "T")


def check_tickets(doc, slug, sp):
    out = check_header(doc, "tickets", slug)
    profile = sp.profile if sp else "full"
    out += check_sections(doc, "tickets", profile)
    if doc.has("Dependency graph") and not any(k in ("flowchart", "graph") for _, k in mermaid_blocks(doc.body("Dependency graph"))):
        out.append(doc.finding(doc.line_of("Dependency graph"), "mermaid", "`## Dependency graph` needs a ```mermaid flowchart"))
    blocks = ticket_blocks(doc)
    ids = {t for t in blocks if not t.endswith("#dup")}
    covered = set()
    for tid, (no, block) in blocks.items():
        if tid.endswith("#dup"):
            out.append(doc.finding(no, "id-dup", f"`{tid[:-4]}` is defined twice"))
            continue
        for f in ("Kind", "Priority", "Size", "Covers", "Goal", "Acceptance criteria", "Test cases", "Out of scope", "Files", "Verify", "Edge cases", "Blocked by", "Status"):
            value, _ = field(block, f)
            if value is None or (f != "Blocked by" and empty_value(value)):
                out.append(doc.finding(no, "ticket-fields", f"`{tid}` has no **{f}**"))
        size, sno = field(block, "Size")
        if size is None or clean(size).split()[0:1] == [] or clean(size).split()[0].upper() not in ("XS", "S", "M", "L"):
            out.append(doc.finding(sno or no, "ticket-size", f"`{tid}` size must be XS, S, M or L — split anything bigger"))
        cases = [c for h, rows in tables(block) if col(h, "id") is not None for _, c in rows if re.fullmatch(rf"TC-{tid}\.\d+", clean(cell(c, col(h, 'id'))))]
        if not cases:
            out.append(doc.finding(no, "ticket-test", f"`{tid}` has no test case row `TC-{tid}.1`"))
        cov, cno = field(block, "Covers")
        covered.update(ID_RE.findall(cov or ""))
        blocked, bno = field(block, "Blocked by")
        for t in re.findall(r"\bT\d+\b", blocked or ""):
            if t not in blocks:
                out.append(doc.finding(bno, "ref", f"`{tid}` is blocked by `{t}`, which does not exist"))
    if sp:
        out += check_refs(doc, sp.defined)
        for fid, fr in sp.frs.items():
            if fr["priority"].lower().startswith("won"):
                continue
            if fid not in covered:
                out.append(doc.finding(doc.line_of("Tickets"), "ticket-cover", f"`{fid}` is covered by no ticket"))
    return out, ids


# ---------------------------------------------------------------- entry points


def load(art_dir, kind, slug):
    path = pathlib.Path(art_dir) / DIRS[kind] / f"{slug}.md"
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    if not (interview_v2(text) if kind == "research" else is_v2(text)):
        return None
    try:
        display = path.resolve().relative_to(pathlib.Path.cwd().resolve()).as_posix()
    except ValueError:
        display = path.as_posix()
    return Doc(path, text, display)


def lint(art_dir, slug, kinds=KINDS):
    """All findings for the v2 artifacts of `slug` under `art_dir` (an `artifacts/` directory)."""
    docs = {k: load(art_dir, k, slug) for k in KINDS}
    findings, sp, ticket_ids, rs = [], None, None, None
    if docs["research"]:
        f, rs = check_research(docs["research"], slug)
        if "research" in kinds:
            findings += f
        if ("research" in kinds or ("spec" in kinds and docs["spec"])) and needs_interview_review(art_dir, slug, rs):
            findings += check_interview_review(art_dir, slug, rs)  # once, whichever kinds ask (FR14, FR18)
    if docs["spec"]:
        f, sp = check_spec(docs["spec"], slug)
        if "spec" in kinds:
            findings += f + check_spec_interview(docs["spec"], rs, art_dir, slug)
    if docs["tickets"]:
        f, ticket_ids = check_tickets(docs["tickets"], slug, sp)
        if "tickets" in kinds:
            findings += f
    if docs["design"] and "design" in kinds:
        findings += check_design(docs["design"], slug, sp)
    if docs["plan"] and "plan" in kinds:
        findings += check_plan(docs["plan"], slug, sp, ticket_ids)
    order = {DIRS[k]: i for i, k in enumerate(KINDS)}
    return sorted(findings, key=lambda f: (min((v for d, v in order.items() if f"/{d}/" in f"/{f.path}"), default=9), f.line))


def content_hash(text):
    """sha256 of an artifact without its Status line and Approval body, so approving does not invalidate a review."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"^- \*\*Status:\*\*.*\n?", "", text, count=1, flags=re.MULTILINE)
    text = re.sub(r"(^##[ \t]+Approval\b[^\n]*\n).*?(?=^## |\Z)", r"\1", text, flags=re.MULTILINE | re.DOTALL)
    text = "\n".join(l.rstrip() for l in text.strip().split("\n"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_templates(tdir):
    out = []
    for kind, fname in TEMPLATE_FILES.items():
        p = pathlib.Path(tdir) / fname
        if not p.is_file():
            out.append(f"{p}: missing")
            continue
        text = blank_comments(p.read_text(encoding="utf-8", errors="replace"))
        if not is_v2(text):
            out.append(f"{p}: header has no `- **Template:** v2`")
        found = []
        for m in re.finditer(r"^##[ \t]+(.+?)\s*$", text, re.MULTILINE):
            mm = re.match(r"^(.*?)\s*\[([^\]]*)\]\s*$", m.group(1))
            if not mm:
                out.append(f"{p}: `## {m.group(1)}` has no [L S F] / [S F] / [F] / [opt] marker")
                continue
            marks = mm.group(2).strip()
            code = "" if marks == "opt" else "".join(marks.split())
            found.append((mm.group(1).strip(), code))
        want = [(n, pr) for n, pr, _ in SECTIONS[kind]]
        if found != want:
            for i in range(max(len(found), len(want))):
                f = found[i] if i < len(found) else None
                w = want[i] if i < len(want) else None
                if f != w:
                    out.append(f"{p}: heading #{i + 1} is {f}, lint table expects {w}")
                    break
    return out


def git_root():
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return pathlib.Path(p.stdout.strip()) if p.returncode == 0 else pathlib.Path.cwd()


def main(argv):
    args = argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if args else 2
    if args[0] == "--check-templates":
        if len(args) < 2:
            print("usage: spec_lint.py --check-templates DIR", file=sys.stderr)
            return 2
        errs = check_templates(args[1])
        for e in errs:
            print(e)
        return 1 if errs else 0
    slug, kinds, art, want_hash = args[0], KINDS, None, False
    i = 1
    while i < len(args):
        a = args[i]
        if a == "--only" and i + 1 < len(args):
            kinds = tuple(k.strip() for k in args[i + 1].split(","))
            if any(k not in KINDS for k in kinds):
                print(f"--only takes {', '.join(KINDS)}", file=sys.stderr)
                return 2
            i += 2
        elif a == "--artifacts" and i + 1 < len(args):
            art, i = pathlib.Path(args[i + 1]), i + 2
        elif a == "--hash":
            want_hash, i = True, i + 1
        else:
            print(f"unknown argument {a}", file=sys.stderr)
            return 2
    art = art or git_root() / "artifacts"
    if want_hash:
        print("| Artifact | Content sha256 |\n|----------|----------------|")
        for k in kinds:
            if k == "research":
                continue  # research is linted, never hashed
            p = art / DIRS[k] / f"{slug}.md"
            if p.is_file():
                print(f"| artifacts/{DIRS[k]}/{slug}.md | {content_hash(p.read_text(encoding='utf-8'))} |")
        return 0
    present = [k for k in kinds if load(art, k, slug)]
    if not present:
        print(f"spec-lint: no v2 artifacts for `{slug}` under {art} (v1 files are not linted)")
        return 0
    findings = lint(art, slug, kinds)
    for f in findings:
        print(f)
    rules = sorted({f.rule for f in findings})
    if findings:
        print(f"spec-lint: {len(findings)} finding(s) in {', '.join(present)} — rules: {', '.join(rules)}")
        return 1
    print(f"spec-lint: ok ({', '.join(present)})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
