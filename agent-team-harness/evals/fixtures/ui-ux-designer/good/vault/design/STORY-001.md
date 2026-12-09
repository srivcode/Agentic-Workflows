---
story: STORY-001
---
# STORY-001 design

## User flow
```mermaid
flowchart LR
  A[Checkout] --> B[Enter code] --> C{Valid?}
  C -->|yes| D[Total updated, code chip shown]
  C -->|no| E[Inline error, total unchanged]
```

## Screens
### Discount field
```
| Discount code [ SAVE10      ] [Apply] |
| SAVE10 applied: -10.00 EUR  [Remove]  |
```

## States
| Component | Empty | Loading | Populated | Error | Disabled |
|---|---|---|---|---|---|
| Code field | placeholder "Enter code" | Apply shows spinner, aria-busy | chip with code | "This code has expired" under field | while loading |

## Interactions and copy
| Control | Action | Keyboard | Message |
|---|---|---|---|
| Apply | validates code | Enter in field submits | "We don't recognise this code" |

## Responsive
- Mobile (<=640px): field and button stack full width.
- Desktop: one row.

## Accessibility (WCAG 2.2 AA)
- [x] Contrast 4.5:1
- [x] Label "Discount code" linked to input; error via aria-describedby
- [x] Focus stays in field on error
- [x] Target size >= 24px

## API contract needed
| Call | Request | Response | Errors |
|---|---|---|---|
| POST /api/cart/{id}/discount | {code} | {total, code} | 404 unknown, 422 expired |
