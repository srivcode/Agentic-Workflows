---
name: propose-improvement
description: Write a proposal to change the harness itself (an agent prompt, skill, hook, permission or CLAUDE.md). Agents cannot edit the harness directly; the human reviews and applies proposals. Use from the retro, or whenever a role hits the same harness limit twice.
---
# Propose a harness change

1. Pick the next number: count files in `vault/proposals/`.
2. Write `vault/proposals/NNN-short-title.md`:

```markdown
---
id: NNN
status: proposed
target: .claude/agents/developer.md
evidence: [[sprint-3]], vault/logs/2026-12-09.jsonl
evals: [dev-implement]   # live eval cases that should improve
---
## Problem
What went wrong, how often, with evidence.

## Change
The exact edit, as a unified diff in a ```diff block, against the current file.

## Expected effect
Which metric in vault/metrics/sprints.md and which eval case in evals/cases/ should move, and by how much.

## Risk
What could get worse. Never propose widening the sandbox, network or permissions
without saying so in the first line of Risk.
```

3. Tell the Scrum Master; it lists open proposals for the human at the sprint review.
4. The human applies it with `python scripts/apply_proposal.py NNN` (shows the diff, asks y/n, applies it, sets `status: applied`), or rejects it by setting `status: rejected` with a reason. Rejected proposals are a lesson too.
