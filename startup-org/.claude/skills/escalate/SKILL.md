---
name: escalate
description: Raise a decision to the owner as one GitHub issue labelled needs-owner, with options and a recommendation. Use only for what the charter lists (merges, spend, payments, customer data, secrets, deploys, product direction, high or critical security or compliance findings, failures after 2 attempts).
---
# Escalate (CEO)

1. Check the charter's list. If the decision is not on it, decide yourself, record why in the item, and stop here.
2. Make sure `vault/escalations/ESC-NNN.md` exists (a manager may have written it) with front matter `status: open`, `item: WI-NNN`, and sections: Decision needed (one sentence), Options (2 to 4, each with its consequence), Recommendation (and why), Evidence (links, files, test output), Cost (in EUR, 0 if none).
3. Raise it once:
   `gh label create needs-owner --repo your-org/your-product --color B60205 --force`
   `gh issue create --repo your-org/your-product --label needs-owner --title "Decision: <one line>" --body-file vault/escalations/ESC-NNN.md`
   Write the issue number into the escalation and set `status: raised`. Set the item `status: blocked`.
4. Do not ask again. When the owner answers on the issue, record the answer under `## Decision` in the escalation (`status: decided`), close the issue with a comment saying what happens next, and move the item back to `ready`.

Spend rule: any cost above 0 EUR is an escalation, and the total must stay under 5 EUR. Track approved spend in `vault/escalations/spend.md`.
