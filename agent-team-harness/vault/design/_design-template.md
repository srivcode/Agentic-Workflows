---
story: STORY-NNN
status: draft
spec: "[[specs/STORY-NNN]]"
---
# STORY-NNN design

## User flow
```mermaid
flowchart LR
  A[Entry] --> B[Step] --> C{Valid?}
  C -->|yes| D[Success]
  C -->|no| E[Error with fix hint]
```

## Screens
### Screen name
```
+----------------------------------+
| Header                           |
| [ Field label         ]          |
| [Primary action] [Secondary]     |
+----------------------------------+
```
Components and hierarchy:

## States
| Component | Empty | Loading | Populated | Error | Disabled |
|---|---|---|---|---|---|

## Interactions and copy
| Control | Action | Keyboard | Message |
|---|---|---|---|

## Responsive
- Mobile (≤640px):
- Tablet:
- Desktop:

## Accessibility (WCAG 2.2 AA)
- [ ] Contrast 4.5:1 text, 3:1 UI
- [ ] Every input has a label; errors linked with aria-describedby
- [ ] Logical focus order, visible focus
- [ ] Target size ≥ 24px
- [ ] Respects prefers-reduced-motion

## Tokens used

## API contract needed
| Call | Request | Response | Errors |
|---|---|---|---|
