# ADR NNNN: <short title of the problem and the chosen solution>

- **Status:** proposed | accepted | rejected | deprecated | superseded by `docs/adr/NNNN-….md`
- **Date:** `<YYYY-MM-DD>`
- **Deciders:** `<names>`
- **Consulted:** `<people or teams asked>`
- **Informed:** `<people or teams told>`
- **Supersedes:** none | `docs/adr/NNNN-….md`
- **Related:** `<artifacts/specs/<slug>.md FR/NFR ids, artifacts/designs/<slug>.md>`
- **Glossary terms:** `<canonical words this decision locks>`

<!-- MADR format. Write an ADR only for a decision that is hard to reverse, surprising without context,
and the result of a real trade-off. Facts in Context; the choice in Decision outcome. -->

## Context and problem statement

`<The situation and the question, in two to four sentences. Constraints, scale, team, deadline — facts, not the decision.>`

## Decision drivers

- `<driver, e.g. NFR1 p95 < 300 ms>`
- `<driver, e.g. team knows Postgres, not Mongo>`

## Considered options

1. `<option 1>`
2. `<option 2>`
3. `<option 3>`

## Decision outcome

Chosen option: **`<option N>`**, because `<it is the only one that meets driver X / it trades Y for Z, which we accept because …>`.

### Consequences

- Good: `<what becomes easier>`
- Bad: `<what becomes harder, and the mitigation>`
- Neutral: `<side effects worth knowing>`

### Confirmation

`<How we will know the decision is followed and still right: a test, a lint rule, a review checklist item, a metric.>`

## Pros and cons of the options

### `<option 1>`

- Good, because `<…>`
- Bad, because `<…>`

### `<option 2>`

- Good, because `<…>`
- Bad, because `<…>`

## Revisit when

`<The observation that would reopen this. "Never" is not a valid answer; name a real trigger.>`
