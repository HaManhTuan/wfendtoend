# Research: Share a note by link (seeded for interview-reviewer)

- **Slug:** `seeded-share`
- **Interview:** v2
- **Mode:** discover
- **Profile:** standard
- **Date:** `2026-12-22`
- **Question:** How should a user share a note with someone outside the app?

<!--
Seeded fixture for a manual interview-reviewer run (deep-grill T6, TC-T6.3–TC-T6.4). Lint-clean on purpose:
every required area is tagged and answered, so only the reviewer can find the defects. Expected gaps: expected.md.
-->

## Profile

standard — a new entity (share link), a screen and an access rule.

## Known from context

- Notes are owned by exactly one user; there is no sharing today — `src/notes.py:12`.
- Note ids are UUIDv4 — `src/notes.py:4`.

## Q&A log

### Q1. Who is blocked today, and what do they do instead?

**Area:** problem

**User:** writers paste notes into email, about 30 times a week, and edits get lost

**A:** Writers paste notes into email about 30 times a week; later edits never reach the reader.

### Q2. Can a note have more than one owner today?

**Area:** data

**User:** no, one owner

**A:** One owner per note.

### Q3. Walk me through sharing a note.

**Area:** flows

**User:** owner clicks Share, copies the link, reader opens it read-only; if the link is dead the reader sees "Link no longer valid"

**A:** Owner clicks Share and copies the link; the reader opens it read-only; a revoked or expired link shows "Link no longer valid".

### Q4. Which rules apply to links?

**Area:** rules

**User:** the usual rules

**A:** The usual rules.

### Q5. How many days should a link stay valid?

**Area:** roles

**User:** 7 days

**A:** A link expires 7 days after creation.

### Q6. Who approves a share request from a non-owner?

**Area:** roles

**User:** admins approve requests

**A:** Admins approve requests.

### Q7. What is stored for a link?

**Area:** data

**User:** token hash, note id, created, expires

**A:** Token hash, note id, created at, expires at, revoked at.

### Q8. Which screens change?

**Area:** screens

**User:** Share dialog with list, empty and error states; a reader page

**A:** Share dialog (empty, list, error) and a read-only reader page.

### Q9. Performance or accessibility targets?

**Area:** nfr

**User:** screens

**A:** n.a. — internal tool, no targets.

### Q10. What if the note is deleted while a link is open?

**Area:** edge

**User:** reader gets "Note not found" at once

**A:** The reader gets "Note not found"; links of a deleted note stop working immediately.

### Q11. The context says note ids are UUIDv4 (`src/notes.py:4`). Can the share link reuse the note id, or must it carry its own token?

**Area:** constraints

**User:** its own token; never expose the note id

**A:** The link carries its own random token; the note id is never in the URL.

### Q12. What is out of scope?

**Area:** scope

**User:** no edit by link, no password links

**A:** Must: read-only links. Won't: edit by link, password-protected links.

### Q13. Three months from now nobody uses share links. Why?

**Area:** premortem

**User:** links expire too fast, and readers on phones cannot read long notes

**A:** Two causes: links expire too fast; long notes are unreadable on phones.

### Q14. If links expire too fast, what should the owner be able to do?

**Area:** premortem

**User:** extend once by 7 days, from the Share dialog

**A:** The owner can extend a link once by 7 more days from the Share dialog; a second extension is refused with a message.
