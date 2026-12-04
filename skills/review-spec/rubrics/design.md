# Rubric: design review (DESIGN vs SPEC)

**Viewpoint:** a software architect who will be on call for this. Question: *does this design deliver every Must FR, rule and NFR in the SPEC, safely, in the way this codebase already works — and is it the simplest design that does?*

**Standards:** arc42 (building blocks, runtime view, cross-cutting concepts, decisions), ISO/IEC 25010 quality attributes, OWASP ASVS 4 (V1 architecture, V2 authentication, V3 session, V4 access control, V5 validation, V7 logging, V8 data protection), STRIDE threat modelling.

**Skill to apply:** `codebase-design` — deep modules, seams, no shallow wrappers; read the code paths named in `## Current state`.

**Inputs:** `artifacts/specs/<slug>.md`, `artifacts/designs/<slug>.md`, the code paths the design cites, `docs/adr/`. Not the author's chat.

## Rules

| Rule | Checks | Standard | Typical severity |
|------|--------|----------|------------------|
| DS-COV | Every Must FR, every BR and every NFR is realized by a named component, flow, contract or constraint; no design element serves nothing in the SPEC. | arc42 §1 quality goals, §5 building blocks | blocker for an uncovered Must FR / BR; major for NFR |
| DS-CONTRACT | Each API/event contract matches the SPEC: every error an AC promises has a status/shape; fields that screens show exist; auth stated per endpoint; idempotency and pagination where lists or retries exist. | arc42 §3 context / interfaces | blocker when a Must AC cannot be met through the contract |
| DS-DATA | Schema supports every FR and BR (constraints, uniqueness, indexes for the queries used); migration is expand → migrate → contract or explicitly reversible; PII retention matches the SPEC. | arc42 §8 persistence | major; blocker for lost or corrupt data |
| DS-CONC | Every BR invariant still holds under concurrent requests, retries and partial failure (transactions, locks, unique constraints, idempotency keys, ordering). | 25010 reliability | major; blocker when a Must BR can be broken by a race |
| DS-FAIL | Each external dependency and each failure mode in the SPEC has detection, user-visible behavior and system action; no partial writes; timeouts and retries are bounded. | 25010 reliability / fault tolerance | major |
| DS-SEC | Access control enforced at every entry point per the permissions matrix; authentication, input validation, secret/token storage, sensitive data in logs; STRIDE table complete when there is a sensitive surface. | OWASP ASVS V1–V8; STRIDE | blocker for a missing authz check or a stored secret in clear on a sensitive path |
| DS-OBS | An operator can tell the critical path is broken: logs, metrics, alerts named with thresholds. | 25010 maintainability; SRE golden signals | major on a production-critical path; minor otherwise |
| DS-PERF | Every performance NFR has a mechanism and a measurement; no N+1, unbounded query or list, or sync call on a hot path. | 25010 performance efficiency | major |
| DS-ALT | Real alternatives with concrete reasons; a hard-to-reverse choice has an ADR. | arc42 §9 decisions; MADR | minor; major when the chosen option violates a driver |
| DS-SIMPLE | Simplest design that meets the drivers: no speculative generality, no new layer or service without a driver, deep modules over shallow wrappers. | codebase-design; YAGNI | minor; major when complexity adds real risk |
| DS-FIT | Fits the existing codebase: reuses existing modules, conventions and patterns found in the cited paths; does not duplicate an existing capability. | arc42 §4 solution strategy | major |

## Questions for the user

A trade-off only the user can make (cost vs latency, consistency vs availability, scope) becomes a question with the finding id; the finding stays `open`.
