---
story: STORY-001
status: ready
---
# STORY-001: Apply a discount code at checkout

## User goal
As a shopper, I want to apply a discount code at checkout, so that I pay the promoted price.

## Acceptance criteria
1. **AC1: valid code**
   Given a cart of 100.00 EUR and an active code SAVE10 worth 10%
   When I apply SAVE10
   Then the total shows 90.00 EUR and the code is listed under the total
2. **AC2: expired code**
   Given the code OLD5 expired yesterday
   When I apply OLD5
   Then I see "This code has expired" and the total is unchanged
3. **AC3: one code per order**
   Given SAVE10 is already applied
   When I apply another valid code
   Then the new code replaces SAVE10 and I see which code is active

## UI acceptance criteria
1. **UI1: inline error**
   Given I typed an expired code
   When I press Apply
   Then an error appears under the field and focus stays in the field

## Edge and error cases
- Codes are case-insensitive and trimmed.
- Unknown code: "We don't recognise this code".
- Service unavailable: total unchanged, retry message.

## Non-functional needs
- Code check answers within 300 ms at p95.

## Out of scope
- Stacking several codes; free-shipping codes.

## Open questions
| Question | Proposed default | Answer |
|---|---|---|
| Round half up or half even? | Half up to 2 decimals | |

## Design
`POST /api/cart/{cartId}/discount` with body `{"code": "SAVE10"}` returns `200 {"total": 90.00, "code": "SAVE10"}`,
`422 {"error": "expired"}` or `404 {"error": "unknown"}`. `DiscountService.apply(cartId, code)` in the cart module.
