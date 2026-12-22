# Expected interview-reviewer gaps for `seeded.md`

Manual check (deep-grill T6, TC-T6.3–TC-T6.4; DESIGN test strategy "manual (agent)"). Run once:

1. Copy `seeded.md` to `artifacts/research/seeded-share.md` in a scratch repo.
2. Run the `interview-reviewer` agent with the slug, the repo root and the absolute path of `skills/review-spec/rubrics/interview.md`.
3. Compare its reply with the table below and record the result in the task's verify file.

Pass: the first line is `Last Q read: Q14`, every row below appears as a gap (ids and wording may differ), and Q11 has no gap.

| AC | Rule | Seeded in | Expected gap |
|----|------|-----------|--------------|
| AC-FR13.1 | IV-TAG | Q5 (`roles`, asks expiry days) | area tag does not match the question |
| AC-FR13.2 | IV-NA | Q9 (`nfr`, `**A:** n.a.`, `**User:** screens`) | n.a. not chosen by the user |
| AC-FR13.3 | IV-CONTEXT | Q2 (asks the owner count that Known from context states, no quote) | answerable from context |
| AC-FR13.4 | IV-DRILL | Q6 (`admins approve requests`: no number, no failure, no follow-up, no "đủ") | not drilled; names the missing criteria |
| AC-FR13.5 | IV-PREMORTEM | Q13 names 2 causes; only "expire too fast" is drilled (Q14) | pre-mortem cause "long notes on phones" not drilled |
| AC-FR13.6 | IV-THIN | Q4 `rules` = "the usual rules", the only Q tagged `rules` | thin area: rules — may be reported as IV-THIN or IV-DRILL on Q4 |
| AC-FR13.7 | — | Q11 quotes `src/notes.py:4` and asks to confirm | **no** gap for Q11 |
