# Tickets: <title>

- **Slug:** `<slug>`
- **Template:** v2
- **Plan:** `artifacts/plans/<slug>.md`
- **SPEC:** `artifacts/specs/<slug>.md`

<!--
HOW TO FILL — one block per ticket; tracer bullets (thin end-to-end slices), one focused session each.
Kind: behavior | migration | contract | observability | chore.
  migration / contract tickets block the behavior that needs them; a production-critical path gets an
  observability ticket unless the user waives it.
Priority mirrors the SPEC FR. Size XS/S/M/L (XL = split it). Covers = SPEC ids. Every FR (except Won't)
is covered by some ticket; every ticket has at least one test case `TC-T<n>.<m>`, including a negative
case when it covers a negative AC. Keep the graph, the frontier and **Blocked by** in sync.
Lint: python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug> --only plan,tickets
Worked example: ${CLAUDE_PLUGIN_ROOT}/templates/examples/tickets/team-invites.md
-->

## Dependency graph [L S F]

```mermaid
flowchart LR
  T1 --> T2
```

## Ready frontier [L S F]

Tickets whose **Blocked by** are all done:

- `<T1, or "none">`

## Tickets [L S F]

### T1 — `<verb + outcome>`

- **Kind:** behavior | migration | contract | observability | chore
- **Priority:** Must | Should | Could
- **Size:** XS | S | M | L
- **Covers:** `<FR1, AC-FR1.1, AC-FR1.2, BR1>`
- **Goal:** `<one paragraph: the user or operator outcome>`
- **Acceptance criteria:**
  - `<AC-FR1.1, AC-FR1.2 from the SPEC>`
  - `<ticket-specific: Given … when … then …>`
- **Test cases:**

  | ID | Type | Given / input | Expected | Level |
  |----|------|---------------|----------|-------|
  | TC-T1.1 | positive | `<concrete input>` | `<concrete result>` | `<unit / integration / e2e>` |
  | TC-T1.2 | negative | `<invalid input>` | `<rejection, nothing written>` | `<level>` |

- **Out of scope:** `<what a reviewer should not expect in this ticket>`
- **Files:** `<likely paths>`
- **Verify:** `<command and the expected signal>`
- **Edge cases:** `<EC ids or concrete cases, or "none">`
- **Blocked by:** —
- **Blocks:** `<T2 or —>`
- **Parallel?** yes | no
- **Status:** todo | doing | done
