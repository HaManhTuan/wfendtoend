# Research: Reject empty cart

- **Slug:** `empty-cart`
- **Interview:** v2
- **Mode:** discover
- **Profile:** lite
- **Date:** `2026-12-22`
- **Question:** What must happen when a shopper checks out an empty cart?

## Profile

lite — one rule on one route; no new entity, no new screen.

## Known from context

- Checkout handler accepts any cart today — `src/checkout/routes.ts:42`.
- Orders table has no minimum-lines constraint — `db/schema.sql:118`.

## Q&A log

### Q1. Who is hurt by empty orders today, and how often?

**Area:** problem

**User:** support deletes about 40 empty orders a week by hand

**A:** Support deletes about 40 empty orders a week by hand.

### Q2. What should the shopper see when the cart is empty at checkout?

**Area:** flows, rules

**User:** Reject with 422 and the message "Your cart is empty"

**A:** Checkout returns 422 with "Your cart is empty"; no order row is written.

### Q3. What if the cart is emptied in another tab during checkout?

**Area:** edge

**User:** same 422

**A:** Same 422; the check runs inside the order transaction.

### Q4. Anything out of scope?

**Area:** scope

**User:** no cart UI changes

**A:** No cart UI changes in this task.

### Q5. Constraints?

**Area:** constraints

**User:** must ship this sprint, existing TypeScript API

**A:** Ship this sprint on the existing TypeScript API; verified by a POST /checkout integration test.
