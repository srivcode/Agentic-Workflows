---
name: digest
description: Write the daily digest for Harshit, a five-line summary of what the org did, plus a pinned GitHub issue. Use once per working day before the session ends (the Stop hook reminds you).
---
# Daily digest (CEO)

1. Gather today's facts: items whose `## History` has today's date, PRs opened (`gh pr list --repo srivcode/fell-and-baste --author @me --state open`), escalations raised or decided, tests run.
2. Write `vault/digests/YYYY-MM-DD.md`:
   ```
   # Digest YYYY-MM-DD
   1. Needs you: <n> decisions (links to needs-harshit issues) | nothing
   2. Ready to merge: <PR links> | none
   3. Done: <items, one line each>
   4. In progress: <items and team>
   5. Spend: 0 EUR (total approved so far: X of 5 EUR)

   ## Details
   <one short paragraph per team that worked today>
   ```
   Lines 1 to 5 are the whole message for Harshit. Details are for later.
3. Post it:
   `gh label create digest --repo srivcode/fell-and-baste --color 0E8A16 --force`
   Unpin and close yesterday's digest issue if open (`gh issue unpin <n>`, `gh issue close <n>`), then
   `gh issue create --repo srivcode/fell-and-baste --label digest --title "Digest YYYY-MM-DD" --body-file vault/digests/YYYY-MM-DD.md` and `gh issue pin <new number> --repo srivcode/fell-and-baste`.
