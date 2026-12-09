---
id: ADR-001
status: proposed
---
# ADR-001: Where discount rules live

## Context
Discount codes must be validated on every cart change and the rules will grow (expiry, one per order).

## Options
1. Validate in the cart controller.
2. A DiscountService in the cart module with a DiscountCode repository.
3. A separate pricing microservice.

## Decision
Option 2: DiscountService, called by the cart module.

## Consequences
One place for rules and tests; no network hop. A later pricing service can wrap it.

## How to reverse it
Inline DiscountService into the controller; no schema change is shared.
