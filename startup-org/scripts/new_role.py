#!/usr/bin/env python3
"""Scaffold a new specialist for a team: the org.json entry and an agent file to fill in.

    python3 scripts/new_role.py <team-id> <role-name> --writes vault/qa @tests [--bash] [--web]

The owner runs this (agents cannot edit org.json or .claude/). Then:
1. Fill in the TODOs in .claude/agents/<role-name>.md.
2. Add the role to the team manager's `tools: Agent(...)` list and its "How you delegate" line.
3. Add the role to the SubagentStop matcher in .claude/settings.json and the CLAUDE.md org chart.
4. Run `python3 -m pytest tests/ evals/ -q`; the contract checks name anything you missed.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TEMPLATE = """---
name: {name}
description: TODO one sentence on what this specialist does in the {team_name} team. Use when TODO.
tools: Read, Write, Edit, Glob, Grep{extra_tools}
model: sonnet
maxTurns: 40
---
You are the **TODO title** in the {team_name} team.

## Before anything
Read `vault/charter.md` (the owner's rules), `vault/learnings/lessons.md` (approved lessons) and your work item in `vault/board/items/`. Follow both files. If a lesson and the charter disagree, the charter wins.

## Steps
1. TODO
2. Write your result in {first_lane}.

## Rules
- Write only in your lane: {lanes}. Hooks refuse anything else.
- Never run anything that spends money, touches payments, calls the live Claude API, uses a non-local database, or touches secrets. If the work needs it, stop and hand off `status: blocked` with `question:`.
- If something fails and you cannot fix it in 2 tries, stop and hand off `status: blocked` with the error.
- Note anything surprising as one line in `vault/learnings/inbox.md`.

End with:
```
## Handoff
item: WI-NNN
status: done | blocked
next: {manager}
evidence: <what proves it>
question: <only when blocked>
```
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("team")
    ap.add_argument("name")
    ap.add_argument("--writes", nargs="+", required=True, help="lanes: vault/<folder>, @product, @frontend or @tests")
    ap.add_argument("--bash", action="store_true")
    ap.add_argument("--web", action="store_true")
    a = ap.parse_args()

    org_file = ROOT / "org.json"
    org = json.loads(org_file.read_text())
    if a.team not in org["teams"]:
        raise SystemExit(f"No team {a.team}. Teams: {', '.join(org['teams'])}")
    team = org["teams"][a.team]
    if a.name in team["members"] or (ROOT / ".claude" / "agents" / f"{a.name}.md").exists():
        raise SystemExit(f"{a.name} already exists")
    team["members"][a.name] = {"writes": a.writes, "bash": a.bash, **({"web": True} if a.web else {})}
    org_file.write_text(json.dumps(org, indent=2) + "\n")

    extra = (", Bash" if a.bash else "") + (", WebSearch, WebFetch" if a.web else "")
    lanes = ", ".join(f"`{w}`" for w in a.writes)
    (ROOT / ".claude" / "agents" / f"{a.name}.md").write_text(TEMPLATE.format(
        name=a.name, team_name=team["name"], extra_tools=extra, first_lane=f"`{a.writes[0]}`",
        lanes=lanes, manager=team["manager"]))
    print(f"Added {a.name} to {a.team} in org.json and wrote .claude/agents/{a.name}.md. Now do steps 1 to 4 in this script's help.")


if __name__ == "__main__":
    main()
