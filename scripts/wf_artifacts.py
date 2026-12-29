"""Read wf artifacts: the one place that knows their paths and Markdown format.

`Artifacts(dir)` answers what the edit gate asks (was the user grilled, is it approved, what does the
review say). The functions above it are the parsing rules it shares with scripts/spec_lint.py.
Text that cannot be read is reported or counts as missing, never as fine. Python 3 stdlib only.
"""

import hashlib
import pathlib
import re

DIRS = {"spec": "specs", "design": "designs", "plan": "plans", "tickets": "tickets"}
PATHS = {
    **{kind: d + "/{}.md" for kind, d in DIRS.items()},
    "research": "research/{}.md",
    "bug": "research/{}-bug.md",
    "review": "reviews/{}-spec-review.md",
    "run-log": "reviews/{}-run-log.md",
    "verify": "reviews/{}-verify.md",
}
PLACEHOLDER_RE = re.compile(r"<(/?)([A-Za-z][^<>\n]{0,120})>|\b(TBD|TODO|FIXME)\b")


# ---------------------------------------------------------------- Markdown


def blank_comments(text):
    """Replace HTML comments with blank lines so line numbers survive."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def header_value(text, key):
    m = re.search(r"^- \*\*" + re.escape(key) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip().strip("`").strip() if m else None


def is_v2(text):
    return (header_value(text, "Template") or "").lower() == "v2"


def is_approved(text):
    """True when the header (everything before the first `## `) says approved. The body never counts."""
    header = re.split(r"^## ", blank_comments(text), maxsplit=1, flags=re.MULTILINE)[0]
    m = re.search(r"^[ \t]*(?:[-*][ \t]+)?\*\*Status:\*\*[ \t]*(.*)$", header, re.MULTILINE)
    return bool(m and re.match(r"`?approved\b", m.group(1), re.IGNORECASE))


def heading_name(raw):
    return re.sub(r"\s*\[[^\]]*\]\s*$", "", raw).strip()


def norm_heading(name):
    return re.sub(r"\s+", " ", heading_name(name)).casefold()


class Doc:
    """A wf Markdown artifact: sections by normalized heading, HTML comments removed, line numbers kept."""

    def __init__(self, text):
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


def clean(value):
    return value.strip().strip("`*").strip()


def empty_value(value):
    v = clean(value)
    return not v or v in {"—", "-", "–"} or bool(PLACEHOLDER_RE.fullmatch(v))


def unanswered(value):
    """True for an answer nobody gave. Stricter than `empty_value`: here `n/a` is not an answer either."""
    v = re.sub(r"^\s*(?:[-*]|\d+[.)])\s+", "", value).strip().strip("`").strip()
    return empty_value(v) or v.startswith(("<", "_(")) or v.lower() in {"tbd", "todo", "n/a"}


def content_hash(text):
    """sha256 of an artifact without its Status line and Approval body, so approving does not invalidate a review."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"^- \*\*Status:\*\*.*\n?", "", text, count=1, flags=re.MULTILINE)
    text = re.sub(r"(^##[ \t]+Approval\b[^\n]*\n).*?(?=^## |\Z)", r"\1", text, flags=re.MULTILINE | re.DOTALL)
    text = "\n".join(l.rstrip() for l in text.strip().split("\n"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- artifacts of one repo


class Finding:
    """One row of a findings table."""

    def __init__(self, row):
        self.id = row.get("id", "")
        self.rule = row.get("rule", "")
        self.text = row.get("finding", "")
        self.severity = row.get("severity", "").strip("*_ ").lower()
        self.status = row.get("status", "").strip("*_ ").lower()

    @property
    def blocks(self):
        """Not fixed, and not known to be harmless: an unknown or missing severity counts as a blocker."""
        return self.severity not in ("major", "minor") and self.status != "fixed"

    @property
    def fingerprint(self):
        """Binds an acceptance to one finding: its rule and text. A reused id is a different finding."""
        text = re.sub(r"\s+", " ", f"{self.rule}|{self.text}").strip().casefold()
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


class Review:
    """An artifact review. `unread` says what could not be parsed; it is never taken for "no findings".

    A findings table is any table with an ID column and a Severity, Rule or Finding column, under any heading.
    """

    def __init__(self, text):
        self.findings, self.unread = [], []
        numbered = list(enumerate(text.split("\n"), 1))  # raw text: a commented-out blocker still counts
        table_lines, found = set(), False
        for head, rows in tables(numbered):
            table_lines.update(no for no, _ in rows)
            if "id" in head and {"severity", "rule", "finding"} & set(head):
                found = True
                self.findings += [Finding(row) for row in as_dicts(head, rows)]
        if not found:
            self.unread.append("it has no findings table (keep the table header even when nothing was found)")
        for no, line in numbered:
            m = re.match(r"\s*\|[\s`*]*(R\d+)\b", line)
            if m and no not in table_lines:
                self.unread.append(f"line {no}: {m.group(1)} is outside a table (a blank line splits it, or the header is missing)")
        self.hashes = {
            row.get("artifact", ""): row.get("content sha256", "")
            for head, rows in tables(Doc(text).body("Reviewed artifacts")) for row in as_dicts(head, rows)
        }

    def find(self, finding_id):
        return next((f for f in self.findings if f.id.upper() == finding_id.upper()), None)


def as_dicts(head, rows):
    return [{h: clean(c) for h, c in zip(head, cells)} for _, cells in rows]


class Artifacts:
    """The artifacts under one `artifacts/` directory, by slug. A missing file reads as empty."""

    def __init__(self, art_dir):
        self.dir = pathlib.Path(art_dir)

    def path(self, kind, slug):
        return self.dir / PATHS[kind].format(slug)

    def text(self, kind, slug):
        """Bad bytes are replaced: a stray Latin-1 byte must not switch the gate off."""
        try:
            return self.path(kind, slug).read_text(encoding="utf-8", errors="replace")
        except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
            return ""

    def doc(self, kind, slug):
        return Doc(self.text(kind, slug))

    def grill_recorded(self, slug):
        """The research holds a real answer: a Q&A log entry, or a `Confirmed from chat` bullet."""
        research = self.doc("research", slug)
        log = research.body_text("Q&A log")
        for m in re.finditer(r"(?<!`)\*\*A:\*\*[ \t]*(.*)", log):  # a quoted `**A:**` is instruction text
            answer = m.group(1)
            if not answer.strip():
                tail = log[m.end():].lstrip("\n").split("\n", 1)[0]
                answer = "" if tail.startswith("#") else tail
            if not unanswered(answer):
                return True
        facts = [l for _, l in research.body("Confirmed from chat") if re.match(r"\s*[-*]\s+", l)]
        return any(not unanswered(l) for l in facts)

    def waiver_text(self, slug):
        """What the research claims the user typed to skip the grill, or "". Whether they did is the hook's check."""
        m = re.search(r"\*\*User text:\*\*[ \t]*(.+)", self.doc("research", slug).body_text("Waiver"))
        return "" if not m or unanswered(m.group(1)) else m.group(1)

    def root_cause_filled(self, slug):
        return any(l.strip() and not unanswered(l) for _, l in self.doc("bug", slug).body("Root cause"))

    def approved(self, kind, slug):
        return is_approved(self.text(kind, slug))

    def is_v2(self, kind, slug):
        return is_v2(self.text(kind, slug))

    def profile(self, slug):
        return (header_value(self.text("spec", slug), "Profile") or "").lower()

    def review(self, slug):
        text = self.text("review", slug)
        return Review(text) if text else None
