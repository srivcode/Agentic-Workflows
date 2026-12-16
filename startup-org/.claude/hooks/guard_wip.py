#!/usr/bin/env python3
"""PreToolUse guard for the Agent tool: keep the org small enough for one Claude plan.

1. Delegation follows the org chart: the CEO calls managers, a manager calls
   only its own team's members (Claude Code's `tools: Agent(...)` lists say the
   same thing; this is the second wall). If `limits.nesting` is false in
   org.json (Claude Code cannot nest subagents), the CEO may call members
   directly, following the plan their manager returned.
2. At most `limits.max_active_teams` teams work at once. A team is active when a
   work item in vault/board/items/ has `team: <id>` and `status: in-progress`.
   Starting a new team past the limit is refused; finish or park an item first.
   Teams in `limits.exempt_from_limit` (the Architecture team: short plans and
   reviews that gate every PR) neither count nor wait, by the owner's decision
   of 2026-12-13.
"""
from _common import VAULT, deny, front_matter, load_org, read_event, roles


def active_teams(exempt: set[str]) -> set[str]:
    teams = set()
    for item in (VAULT / "board" / "items").glob("*.md"):
        meta = front_matter(item)
        if meta.get("status") == "in-progress" and meta.get("team") and meta["team"] not in exempt:
            teams.add(meta["team"])
    return teams


def main() -> None:
    event = read_event()
    if event.get("tool_name") not in {"Agent", "Task"}:
        return
    org = load_org()
    caller = event.get("agent_type") or org["ceo"]["agent"]
    target = (event.get("tool_input") or {}).get("subagent_type", "")
    all_roles = roles(org)
    if target not in all_roles:
        deny(f"{target or 'That agent'} is not in the org chart (org.json).")
    c, t = all_roles.get(caller, {}), all_roles[target]
    nesting = org["limits"].get("nesting", True)
    if c.get("kind") == "ceo" and t["kind"] == "member" and not nesting:
        pass  # fallback when Claude Code cannot nest subagents: the CEO runs the manager's plan itself
    elif c.get("kind") == "ceo" and t["kind"] != "manager":
        deny(f"The CEO delegates to team managers, not to {target}. Ask the {org['teams'][t['team']]['manager']}.")
    if c.get("kind") == "manager" and (t["kind"] != "member" or t["team"] != c["team"]):
        deny(f"{caller} may delegate only inside its own team. Hand cross-team work back to the CEO in your report.")
    if c.get("kind") == "member":
        deny("Specialists do not delegate. Put what you need in your handoff.")
    exempt = set(org["limits"].get("exempt_from_limit", []))
    if t["kind"] == "manager" and t["team"] not in exempt:
        active = active_teams(exempt)
        limit = org["limits"]["max_active_teams"]
        if t["team"] not in active and len(active) >= limit:
            deny(f"{len(active)} teams are already active ({', '.join(sorted(active))}); the limit is {limit}. "
                 "Finish or park one of their items (status: parked) before starting the "
                 f"{org['teams'][t['team']]['name']} team. Also set the new item to in-progress first.")


if __name__ == "__main__":
    main()
