---
name: run-org
description: Run the org's work loop: pick ready work items, start at most 3 teams, delegate to managers, route cross-team work, ship pull requests and raise escalations. Use after triage, or when the owner says "go", "continue" or "work on the backlog".
---
# Work loop (CEO)

0. **Plan first.** If there is no current plan in `vault/plans/` for the open work, or the ready items span more than one goal, ask `architecture-manager` for a plan and order the ready items by it.

Repeat until no item is `ready` or `in-progress`, or every remaining one waits on the owner:

1. **Pick.** Take the highest ready item whose team can start (fewer than 3 teams active, or the team is already active). Set `status: in-progress` in its front matter.
2. **Delegate.** Call the team's manager with: item id and path, issue link, what done means, the files to read, and the attempt number. Managers may run their specialists in parallel; you may run up to 3 managers in parallel.
3. **Record.** Paste the manager's `## Handoff` into the item's `## History` with today's date.
4. **Route** by the handoff status:
   - `done`: if the item needs another team (spec -> design -> engineering -> QA -> security -> architecture review), create the next step as a new item linked with `follows: WI-NNN` and set this one `done`. If it was the last step, ship it (below).
   - `in-progress` with `needs:`: create a linked item for that team; park this one (`status: parked`) until it returns.
   - `blocked`: answer the question yourself if the charter or the vault settles it, then retry (attempt + 1). After 2 failed attempts, escalate.
   - `escalate`: run the `escalate` skill.
5. **Review, then ship.** Code changes get an architecture review: a linked item for `architecture` with the branch name. `changes needed` sends it back to `engineering` (counts as an attempt). When QA passed, Security passed (when the change touches auth, payments, agent tool permissions or customer data) and the review is `approve` or `approve with notes`:
   `git -C workspace/your-product push -u origin <branch>` then
   `gh pr create --repo your-org/your-product --head <branch> --base main --title "<conventional title>" --body "<summary, evidence, review verdict, Closes #N, WI-NNN>"`.
   Set the item `status: review` with the PR link. The owner merges.
6. **Stop** when nothing can move. Run the `digest` skill before ending the session.

Rules: never call a specialist directly; never merge; one item per team at a time unless the manager asks for more.
If the Agent tool refuses nested calls (Claude Code cannot nest subagents on this machine), the owner sets `limits.nesting` to false in `org.json`; then ask the manager for a plan, and call the listed specialists yourself in that order.
