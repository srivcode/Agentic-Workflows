---
title: Org charter
owner: your-github-user
decided: YYYY-MM-DD
---
# Charter

The owner's rules for the org. Every agent follows them. Only the owner changes this file (agents are denied write access by `settings.json`).

> **Template.** Replace the `<...>` parts with your own answers before the first run. `scripts/install.sh` already fills in the product repo and your GitHub user; keep the gates below unless you have a reason to loosen them.

## Mission
Make **your-product** (your-org/your-product, <one line: what the product is, its stack>) ready for real customers, one GitHub issue at a time.

## How the org runs
- Claude Code on the owner's computer. The CEO is the main session; each team is a manager subagent that delegates to its own specialists.
- Costs nothing beyond the owner's Claude plan. **Total spend on anything else stays under 5 EUR, and every euro needs the owner's OK first.** (Change the amount here and in `org.json` → `limits.budget_eur`.)
- At most 3 teams work at the same time, and only teams that have work. Architecture plans and reviews do not count toward the 3.

## What the org may do on its own
Create branches, commit, run builds and tests, push feature branches, open pull requests, open and comment on issues, and write in the vault.

## What waits for the owner (escalate, never do)
1. Merging anything, or pushing to `main`.
2. Payments and spend: payment providers, live Claude API calls, paid services, anything with a price.
3. Customer data and any database that is not local.
4. Secrets, deploys, releases, repository settings.
5. A choice between two product directions.
6. A security or compliance finding (for the jurisdictions you sell in: <list them>) rated high or critical.
7. A build or test failure a team could not fix in 2 tries.

## What the owner sees
- One **escalation issue** per decision, labelled `needs-owner`, with the options and a recommendation.
- One **daily digest**: `vault/digests/YYYY-MM-DD.md` plus a pinned issue labelled `digest`. Five lines, then links.
- Nothing else. Teams solve everything else themselves.

## Work intake
GitHub issues on your-org/your-product. The CEO triages new issues to a team (label `team:<id>`). The owner can also tell the CEO directly.

## About the owner
<How you like to work: main languages, what to explain, how terse the digest should be. Example: "Codes mainly in Java; prefer Java for product code."
Agents read this section; keep it to a few lines.>
