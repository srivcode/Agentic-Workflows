---
name: retro
description: Sprint retrospective that drives the self-improvement loop. Reads logs, defects and the learning inbox, writes the retro, proposes lessons and harness changes for the human to approve. Use at the end of every sprint or when the inbox has 10+ entries.
---
# Retro: the self-improvement loop

Capture (hooks, all sprint) -> **Reflect** -> **Distil** -> **Propose** -> human approves -> **Apply** -> **Measure** next sprint.

## Reflect
Read, for this sprint:
- `vault/logs/*.jsonl` (tool calls per role, blocked calls, failures)
- `vault/learnings/inbox.md`
- the `## Defects` and `## History` sections of every story in the sprint
- the human's corrections in the conversation

- `vault/metrics/evals.jsonl`: the latest live eval results per role (from `python3 evals/run_live.py`). A role whose pass rate dropped is a problem to explain.

Compute for `vault/metrics/sprints.md` (append one row): stories planned/done, defects found by tester, bounces dev<->test, guardrail blocks, human interventions.

## Write `vault/retros/sprint-N.md`
- What went well (keep doing)
- What went wrong, with evidence (file, log line, defect)
- Root cause per problem: spec gap, design gap, code habit, tooling, or harness rule
- Comparison with last sprint's metrics: did last retro's changes help?

## Distil and propose
For each root cause pick the smallest fix:
- **A lesson** (a rule all roles should follow): add it to the `## Proposed lessons` list in the retro. Lessons live in `vault/learnings/lessons.md`, which agents cannot edit; the human accepts them with `python scripts/apply_proposal.py --lessons sprint-N`.
- **A harness change** (agent prompt, skill, hook, permission): use the `propose-improvement` skill. One proposal per change. Name the eval case that should improve; if no case covers the failure, propose a new case in `evals/cases/` in the same proposal, so the fix is measured.
- **A profile change** (the human's preference was misunderstood): ask the human, then update the profile.

Then clear the processed entries from `vault/learnings/inbox.md` (move them under `## Processed in sprint N` at the bottom of the retro).

## Rules
- At most 3 lessons and 3 proposals per retro. Fewer, sharper changes are easier to measure.
- Every lesson says when it applies and why ("When adding a Spring endpoint, add a @WebMvcTest slice test, because sprint 2 had 3 defects from untested controllers").
- Remove or merge lessons that metrics show did not help.
- Ask the human to run the live evals for any role a proposal changes, before and after applying it: `python3 evals/run_live.py --role <role> -n 3`. Keep a change only if the pass rate did not drop.
