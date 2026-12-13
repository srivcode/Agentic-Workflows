---
name: triage
description: Turn new GitHub issues on fell-and-baste into work items and assign each to one team. Use at the start of every session and whenever Harshit says there is new work.
---
# Triage (CEO)

0. **Answers first.** For every escalation in `vault/escalations/` with `status: raised`, read its issue:
   `gh issue view <number> --repo srivcode/fell-and-baste --comments`
   If Harshit (srivcode) has answered, record it under `## Decision` (`status: decided`), close the issue with a comment saying what happens next, and set the blocked item back to `ready`. An unanswered escalation older than 3 days goes on line 1 of the next digest again; never open a second issue for it.
1. List open issues that no team owns yet:
   `gh issue list --repo srivcode/fell-and-baste --state open --limit 50 --json number,title,labels,body`
   Skip issues labelled `needs-harshit`, `digest`, or any `team:*` label.
2. For each issue pick the one team that owns the next step (see `org.json`):
   | Issue is about | Team |
   |---|---|
   | a big goal, roadmap, re-architecture, "how should the system look", a review of the org's plan | `architecture` |
   | build, Docker, CI, running it, environments | `infra` |
   | a feature or bug in code | `analysis` first for a spec, unless the issue already has clear acceptance criteria, then `engineering` |
   | UI, copy, look and feel | `design` |
   | "should we / which supplier / what does X cost" | `research` |
   | numbers, metrics | `analysis` |
   | test gaps, regressions | `qa` |
   | vulnerabilities, auth, secrets, dependencies | `security` |
   | GDPR, DPDP, consumer law, GST, VAT, process checks | `audit` |
3. Create `vault/board/items/WI-NNN.md` from `vault/board/_item-template.md` (next free number). Copy the issue title and body in, set `issue: <number>`, `team: <id>`, `status: ready`.
4. Label and acknowledge on GitHub:
   `gh label create team:<id> --repo srivcode/fell-and-baste --force` (once per team), then
   `gh issue edit <number> --repo srivcode/fell-and-baste --add-label team:<id>` and
   `gh issue comment <number> --repo srivcode/fell-and-baste --body "Picked up as WI-NNN by the <Team name> team."`
5. Order the ready items: escalation follow-ups first, then bugs, then items that unblock others, then the rest.
