#!/usr/bin/env python3
"""PreToolUse guard for file tools: keep every agent inside its own lane.

Layer 3 of the guardrails (the OS sandbox and permission rules come first).
Reads are allowed inside workspace/, vault/ and the harness docs.
Writes are allowed only where the calling role is allowed to write.
"""
from _common import (PROJECT_DIR, READABLE_EXTRA, PROTECTED, VAULT, WORKSPACE,
                     WRITABLE_ROOTS, deny, is_inside, read_event, resolve)

WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
INBOX = VAULT / "learnings" / "inbox.md"

# Where each role may write. The main session (no agent_type) is the Scrum Master.
ROLE_WRITE = {
    "scrum-master": [VAULT],
    "functional-analyst": [VAULT / "specs", VAULT / "board", INBOX],
    "architect": [VAULT / "decisions", VAULT / "specs", VAULT / "board", INBOX],
    "ui-ux-designer": [VAULT / "design", VAULT / "specs", VAULT / "board", INBOX],
    "developer": [WORKSPACE, VAULT / "board", INBOX],
    "frontend-developer": [VAULT / "board", INBOX],  # plus frontend folders, see below
    "tester": [VAULT / "board", VAULT / "specs", INBOX],  # plus test folders, see below
}


FRONTEND_DIRS = {"frontend", "web", "ui", "client", "webapp", "static", "templates"}


def is_frontend_path(path) -> bool:
    parts = {p.lower() for p in path.parts}
    return is_inside(path, [WORKSPACE]) and bool(parts & FRONTEND_DIRS)


def is_test_path(path) -> bool:
    parts = {p.lower() for p in path.parts}
    return is_inside(path, [WORKSPACE]) and bool(parts & {"test", "tests", "__tests__", "testdata", "e2e", "__snapshots__"})


def main() -> None:
    event = read_event()
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input", {}) or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path") or tool_input.get("path")
    if not raw:
        return  # Glob/Grep with no path search the project root: allowed.
    path = resolve(raw, event.get("cwd"))
    role = event.get("agent_type") or "scrum-master"

    if tool not in WRITE_TOOLS:
        if not is_inside(path, WRITABLE_ROOTS + READABLE_EXTRA + [PROJECT_DIR / "workspace"]) and path != PROJECT_DIR:
            deny(f"Read outside the sandbox is blocked: {path}. Only workspace/, vault/ and the harness docs are readable.")
        return

    if not is_inside(path, WRITABLE_ROOTS):
        deny(f"Write outside the sandbox is blocked: {path}. Agents write only in workspace/ and vault/. "
             "To change the harness itself, write a proposal in vault/proposals/ instead.")
    if is_inside(path, PROTECTED):
        deny(f"{path.name} is curated by the retro and changed only through an approved proposal.")
    allowed = ROLE_WRITE.get(role, [VAULT / "board", INBOX])
    if role == "tester" and is_test_path(path):
        return
    if role == "frontend-developer" and is_frontend_path(path):
        return
    if not is_inside(path, allowed):
        lanes = ", ".join(str(p.relative_to(PROJECT_DIR)) for p in allowed)
        deny(f"The {role} role may not write {path.relative_to(PROJECT_DIR)}. Its lanes are: {lanes}. "
             "Hand the work to the right role through the story file instead.")


if __name__ == "__main__":
    main()
