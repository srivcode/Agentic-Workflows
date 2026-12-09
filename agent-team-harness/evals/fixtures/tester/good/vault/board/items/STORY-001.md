---
id: STORY-001
title: Apply a discount code
status: ready-for-dev
---
## Goal
As a shopper, I want to apply a discount code, so that I pay less.

## Test report
| Criterion | Test | Result |
|---|---|---|
| AC1 valid code | test_valid_code_reduces_total | pass |
| AC2 expired code | test_expired_code_rejected | fail |
| AC3 one code per order | test_second_code_replaces_first | pass |

## Defects
### D1: expired code is accepted (AC2)
Steps: apply OLD5 (expired yesterday) to a 100.00 cart.
Expected: "This code has expired", total 100.00.
Actual: total 95.00, no message. Failing test: test_expired_code_rejected.
