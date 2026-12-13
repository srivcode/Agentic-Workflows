#!/usr/bin/env python3
"""PostToolUse: append one line per tool call to vault/logs/<date>.jsonl.

The retro (and, in the startup org, the process auditor) reads these logs to find
repeated failures, slow work and which role touched what. Inputs are summarised,
never copied in full.
"""
from _common import MAIN_ROLE, VAULT, append_jsonl, now_iso, read_event, today


def summarise(tool: str, ti: dict) -> str:
    if tool == "Bash":
        return ti.get("command", "")[:200]
    return str(ti.get("file_path") or ti.get("path") or ti.get("pattern") or ti.get("subagent_type") or "")[:200]


def main() -> None:
    ev = read_event()
    tool = ev.get("tool_name", "")
    append_jsonl(VAULT / "logs" / f"{today()}.jsonl", {
        "ts": now_iso(),
        "session": ev.get("session_id", "")[:8],
        "role": ev.get("agent_type") or MAIN_ROLE,
        "tool": tool,
        "target": summarise(tool, ev.get("tool_input") or {}),
    })


if __name__ == "__main__":
    main()
