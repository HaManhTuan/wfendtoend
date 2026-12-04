# GLOSSARY

Shared language for humans and agents. Prefer these terms in code, tickets, and chat.

| Term | Meaning | Avoid saying |
|------|---------|--------------|
| **Discover** | Grilling + research until intent is clear | “just start coding” |
| **Grill** | Relentless clarifying interview | vague “any thoughts?” |
| **Spec** | Locked description of *what* to build | vague chat summary |
| **Profile** | How much SPEC a change needs: `lite` (one route, rule or behavior; lint only), `standard` (one feature: DESIGN + review), `full` (product/epic/sensitive surface: + STRIDE) | one template size for everything |
| **Design** | Technical answer to an approved SPEC: context, flows, data, contracts, security, test strategy (`artifacts/designs/<slug>.md`) | design decided while coding |
| **Spec lint** | `scripts/spec_lint.py`: required sections filled, ids resolve, every FR has ACs and is traced to design, plan, tickets and tests | "looks complete" |
| **Artifact review** | Independent reviewer agents (requirements, design, plan) applying rubric rules (`RQ-*`, `DS-*`, `PL-*`) before approval; result in `<slug>-spec-review.md` | the author reviewing their own SPEC |
| **Accepted finding** | A review blocker the user chose to keep, typed as `accept finding: R<n> <reason>` and logged by the hook | an agent waving a blocker through |
| **Scope lock** | Explicit in/out + assumptions | “we’ll see later” |
| **Plan** | Ordered implementation steps with verification | wish list |
| **Ticket** | Tracer-bullet work item with blocking edges | mega-task |
| **Ready frontier** | Tickets whose blockers are all done | random pick from backlog |
| **Slice** | Smallest vertical deliverable that can be verified | huge PR |
| **Seam** | Clean module boundary you design/test against | “utils dump” |
| **Deep module** | Lots of behavior behind a small interface | shallow wrapper soup |
| **Wayfinder** | Decision map for work bigger than one session | one giant PLAN |
| **Prototype** | Disposable probe to answer a design question | shipping the spike |
| **Standards review** | Diff vs coding standards / smells | “LGTM” |
| **Spec review** | Diff vs originating Spec/tickets (dual-review axis, agent `spec-reviewer`). Not the artifact review, despite its file name `<slug>-spec-review.md` | style-only review |
| **Evidence** | Command output / test result proving a claim | “should work” |
| **Acceptance evidence** | Each acceptance criterion mapped to a command, exit code, or named waiver | a green suite with no link to the spec |
| **Ship** | Commit and/or open a pull request after verify. Code is in git | “users have it” |
| **Release** | Make a verified change available to its audience, with rollback named | calling a commit a release |
| **Sensitive surface** | Auth, PII, payment, upload, multi-tenant isolation, or a public API contract | “we’ll security-review later” with no note |
| **Integration verify** | Verify run on the merged integration tree | a green worktree that was never merged |
| **Worktree race** | Parallel agents, isolated checkouts, pick winner | shared dirty tree |
| **Handoff** | Compact artifact for the next agent/session | “continue somehow” |
| **Current task** | The slug in `artifacts/.wf/current`; hooks and `/wf:status` read it | "the thing we were doing" |
| **Edit gate** | PreToolUse hook that denies code edits until the current task has discovery + an approved SPEC (v2: lint-clean; standard/full: + approved DESIGN and a current artifact review), or a bug root cause | a rule nobody enforces |
| **Done gate** | Stop hook that sends an unverified "done" back to `verify` once | "should work" |
| **Gate waiver** | `skip grill: …` or `skip gate: …` typed by the user; the hook logs it, the agent cannot write it | an agent-written waiver |
| **Entry skill** | A skill the user types as `/wf:<name>`; Claude does not load it on its own | a phase skill hidden behind a slash |
| **Run log** | Append-only audit of slash + skill + outcome | invisible freestyle chat |
| **Skip-grill waiver** | User-typed `skip grill: …` recorded in research | silent assumptions |
| **ADR** | Architecture Decision Record | tribal memory only |
| **Retro** | Improve agent harness after a session | ignore friction |
| **Tidy** | Refactor while green; no new behavior | drive-by rewrite |

## Project-specific terms

_Add terms as you discover them. Keep definitions one sentence._

| Term | Meaning | Notes / ADR |
|------|---------|-------------|
| _(example)_ Checkout | Cart → payment handoff | see `docs/adr/0001-…` |
