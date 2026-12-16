---
name: retro
description: Retrospective that drives the org's self-improvement loop. Reads logs, handoffs, audit findings and the learning inbox, then proposes at most 3 lessons and 3 org changes for the owner to approve. Use when the inbox has 10+ entries or a batch of items is done.
---
# Retro (CEO)

## Reflect
Read: `vault/logs/*.jsonl` (calls per role, refused calls, failures), `vault/learnings/inbox.md`, the `## History` of items finished since the last retro, the latest `vault/audit/*-process.md`, and the owner's comments on PRs and escalations.

## Write `vault/retros/retro-YYYY-MM-DD.md`
- What went well, with evidence.
- What went wrong, with evidence, and the root cause: spec gap, design gap, code habit, tooling, routing (wrong team), or an org rule.
- Numbers: items done, PRs opened, PRs the owner merged without changes, escalations, refused calls per role, fix attempts per item.
- `## Proposed lessons`: at most 3, each "When <situation>, <do this>, because <evidence>."

## Propose
For a change to an agent, skill, hook or `org.json`, use the `propose-improvement` skill (one proposal per change). The owner applies lessons with `python3 scripts/apply_proposal.py --lessons retro-YYYY-MM-DD` and proposals with `python3 scripts/apply_proposal.py NNN`.
Then move the processed inbox lines under `## Processed` at the end of the retro.
