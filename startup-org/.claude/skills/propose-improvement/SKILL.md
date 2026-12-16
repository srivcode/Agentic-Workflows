---
name: propose-improvement
description: Write a proposal to change the org itself (an agent prompt, skill, hook, permission, org.json or CLAUDE.md). Agents cannot edit these files; the owner reviews and applies proposals. Use from the retro, or whenever a role hits the same org limit twice.
---
# Propose a change to the org

1. Pick the next number: count files in `vault/proposals/`.
2. Write `vault/proposals/NNN-short-title.md`:

```markdown
---
id: NNN
status: proposed
target: .claude/agents/backend-developer.md
evidence: vault/retros/retro-2026-12-20.md, vault/logs/2026-12-19.jsonl
evals: []   # contract tests that should still pass
---
## Problem
What went wrong, how often, with evidence.

## Change
The exact edit, as a unified diff in a ```diff block, against the current file.

## Expected effect
Which retro number should move, and by how much.

## Risk
What could get worse. Never propose widening the sandbox, network or permissions
or the gates in vault/charter.md without saying so in the first line of Risk.
```

3. Tell the CEO; it lists open proposals in the next digest.
4. The owner applies it with `python scripts/apply_proposal.py NNN` (shows the diff, asks y/n, applies it, sets `status: applied`), or rejects it by setting `status: rejected` with a reason. Rejected proposals are a lesson too.
