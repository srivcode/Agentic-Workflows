---
title: Org charter
owner: Harshit (srivcode)
decided: 2026-12-13
---
# Charter

Rules Harshit set for the org in the founding interview (2026-12-13). Every agent follows them. Only Harshit changes this file.

## Mission
Make **fell-and-baste** (srivcode/fell-and-baste, an agentic dropshipping shop for premium hoodies and gym wear, plain Java 21) ready for real customers, one GitHub issue at a time.

## How the org runs
- Claude Code on Harshit's computer. The CEO is the main session; each team is a manager subagent that delegates to its own specialists.
- Costs nothing beyond Harshit's Claude plan. **Total spend on anything else stays under 5 EUR, and every euro needs Harshit's OK first.**
- At most 3 teams work at the same time, and only teams that have work. Architecture plans and reviews do not count toward the 3 (decided 2026-12-13).

## What the org may do on its own
Create branches, commit, run builds and tests, push feature branches, open pull requests, open and comment on issues, and write in the vault.

## What waits for Harshit (escalate, never do)
1. Merging anything, or pushing to `main`.
2. Payments and spend: Mollie, live Claude API calls, paid services, anything with a price.
3. Customer data and any database that is not local.
4. Secrets, deploys, releases, repository settings.
5. A choice between two product directions.
6. A security or compliance (EU or India) finding rated high or critical.
7. A build or test failure a team could not fix in 2 tries.

## What Harshit sees
- One **escalation issue** per decision, labelled `needs-harshit`, with the options and a recommendation.
- One **daily digest**: `vault/digests/YYYY-MM-DD.md` plus a pinned issue labelled `digest`. Five lines, then links.
- Nothing else. Teams solve everything else themselves.

## Work intake
GitHub issues on srivcode/fell-and-baste. The CEO triages new issues to a team (label `team:<id>`). Harshit can also tell the CEO directly.

## About Harshit
Codes mainly in Java, learning Python. Prefer Java for product code; explain Python idioms by comparing them with Java.
