#!/usr/bin/env python3
"""PreToolUse guard for file tools: keep every agent inside its own lane.

Lanes come from org.json. Reads are allowed inside workspace/, vault/ and the
org docs. Writes are allowed only where the calling role may write:
- the CEO and the managers write only in the vault (they never write code),
- members write where org.json says, where `@product`, `@frontend` and `@tests`
  stand for the product checkout, its frontend folders and its test folders.
"""
from _common import (FRONTEND_DIRS, INBOX, PROJECT_DIR, PROTECTED, READABLE_EXTRA, TEST_DIRS,
                     WORKSPACE, WRITABLE_ROOTS, deny, is_inside, load_org, read_event, resolve, roles)

WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}


def lane_allows(lane: str, path, product_dir) -> bool:
    parts = {p.lower() for p in path.parts}
    if lane == "@product":
        return is_inside(path, [product_dir])
    if lane == "@frontend":
        return is_inside(path, [WORKSPACE]) and bool(parts & FRONTEND_DIRS)
    if lane == "@tests":
        return is_inside(path, [WORKSPACE]) and bool(parts & TEST_DIRS)
    return is_inside(path, [PROJECT_DIR / lane])


def main() -> None:
    event = read_event()
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input", {}) or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path") or tool_input.get("path")
    if not raw:
        return  # Glob/Grep with no path search the project root: allowed.
    path = resolve(raw, event.get("cwd"))
    org = load_org()
    role = event.get("agent_type") or org["ceo"]["agent"]

    if tool not in WRITE_TOOLS:
        if not is_inside(path, WRITABLE_ROOTS + READABLE_EXTRA) and path != PROJECT_DIR:
            deny(f"Read outside the org folder is blocked: {path}. Only workspace/, vault/ and the org docs are readable.")
        return

    if not is_inside(path, WRITABLE_ROOTS):
        deny(f"Write outside the sandbox is blocked: {path}. Agents write only in workspace/ and vault/. "
             "To change the org itself (agents, hooks, org.json), write a proposal in vault/proposals/.")
    if is_inside(path, PROTECTED):
        deny(f"{path.name} is changed only by the owner (through scripts/apply_proposal.py).")
    if is_inside(path, [INBOX]):
        return  # everyone may note a surprise
    spec = roles(org).get(role)
    if spec is None:
        deny(f"Unknown role {role}: it is not in org.json, so it has no write lane.")
    product_dir = (PROJECT_DIR / org["product"]["dir"]).resolve()
    if any(lane_allows(lane, path, product_dir) for lane in spec["writes"]):
        return
    lanes = ", ".join(spec["writes"])
    deny(f"The {role} role may not write {path.relative_to(PROJECT_DIR)}. Its lanes are: {lanes}. "
         "Hand the work to the role that owns it through the work item file instead.")


if __name__ == "__main__":
    main()
