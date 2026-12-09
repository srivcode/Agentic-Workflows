---
name: sprint
description: Run one sprint of the agent team end to end, from goal to demo. Use when the human gives a goal or says "start a sprint", "work on the backlog" or "continue".
---
# Sprint loop (Scrum Master runs this)

## 1. Plan (one human gate)
- Read profile, lessons, backlog. Pick stories that fit the sprint size in the profile.
- Write `vault/board/sprint.md`: `sprint: N`, `status: planned`, goal in one sentence, story list, risks.
- Ask the human to approve the goal. After approval set `status: active`. From here the team runs on its own.

## 2. For each story (max 2 in progress)
1. `functional-analyst` -> spec with acceptance criteria. Story status `ready-for-design` or `ready-for-dev`.
2. `architect` -> only if the spec touches structure, data, APIs or dependencies. ADR + design section.
3. `ui-ux-designer` -> only if the story has a UI. Flow, screens, states, microcopy, accessibility criteria, API contract. Adds UI acceptance criteria to the spec.
4. `developer` (backend) and/or `frontend-developer` -> branch, code, tests, green build. Run them in parallel when both are needed; the shared API contract keeps them in step. Status `ready-for-test` once both hand off.
5. `tester` -> verify every criterion, including UI criteria, end-to-end flow and accessibility scan. On defects: back to the owning developer (max 3 rounds, then `blocked`).
6. You review the handoff evidence against the definition of done in the profile. Status `done`.

After each subagent returns, copy its handoff into the story's `## History` with the date.
If any role reports `blocked` with a question about intent, collect all such questions and ask the human once.

## 3. Review and demo
- Summarise what is done, what is not and why, with evidence (test results, branch names).
- Ask before any `git push` or merge. Never push to `main` directly.

## 4. Close
- Set `status: complete` in `sprint.md`.
- Run the `retro` skill (the Stop hook reminds you if you forget).
