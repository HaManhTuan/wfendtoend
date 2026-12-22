# Research: Share a note by link

- **Slug:** `share-note`
- **Interview:** v2
- **Mode:** discover
- **Profile:** standard
- **Date:** `2026-12-22`
- **Question:** How should a user share a note with someone outside the app?

## Profile

standard — one feature with a new entity (share link) and a screen; not an epic.

## Known from context

- Notes are owned by one user, no sharing today — `src/notes.py:12`.

## Q&A log

### Q1. Who is blocked today, and what do they do instead?

**Area:** problem

**User:** writers paste notes into email, about 30 times a week

**A:** Writers copy notes into email about 30 times a week; edits get lost.

### Q2. Who may create and revoke a share link?

**Area:** roles

**User:** only the note owner

**A:** Only the note owner creates or revokes links; anyone with the link may read.

### Q3. Walk me through sharing a note.

**Area:** flows

**User:** owner clicks Share, copies link, reader opens it read-only

**A:** Owner clicks Share and copies the link; the reader opens it read-only; a revoked or expired link shows "Link no longer valid".

### Q4. How long does a link live?

**Area:** rules

**User:** 7 days, max 5 links per note

**A:** A link expires 7 days after creation; at most 5 active links per note; the 6th is refused with a message.

### Q5. What is stored for a link?

**Area:** data

**User:** token hash, note id, created, expires

**A:** Token hash, note id, created at, expires at, revoked at.

### Q6. Which screens change?

**Area:** screens

**User:** Share dialog, reader page

**A:** Share dialog (empty, list, error) and a read-only reader page.

### Q7. What if the note is deleted while a link is open?

**Area:** edge

**User:** reader sees not found

**A:** The reader gets "Note not found"; links of a deleted note stop working at once.

### Q8. Performance or accessibility targets?

**Area:** nfr

**User:** reader page under 300 ms

**A:** Reader page p95 under 300 ms; keyboard usable.

### Q9. What is out of scope?

**Area:** scope

**User:** no edit by link, no password links

**A:** Must: read-only links. Won't: edit by link, password-protected links.

### Q10. Constraints?

**Area:** constraints

**User:** Python CLI app, ship in one sprint

**A:** Existing Python app, one sprint, verified by integration tests on the link endpoints.

### Q11. Three months from now nobody uses share links. Why?

**Area:** premortem

**User:** links expire too fast

**A:** Links expiring after 7 days annoy readers; mitigation: owner can extend once.
