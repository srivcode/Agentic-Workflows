#!/usr/bin/env python3
"""PostToolUseFailure: drop every failed tool call into the learning inbox.

Step 1 of the self-improvement loop (capture). The retro turns repeated
entries into lessons or proposals.
"""
from _common import MAIN_ROLE, VAULT, now_iso, read_event


def main() -> None:
    ev = read_event()
    ti = ev.get("tool_input") or {}
    target = (ti.get("command") or ti.get("file_path") or "")[:160].replace("\n", " ")
    error = str(ev.get("error") or ev.get("tool_response") or "")[:240].replace("\n", " ")
    inbox = VAULT / "learnings" / "inbox.md"
    inbox.parent.mkdir(parents=True, exist_ok=True)
    with inbox.open("a", encoding="utf-8") as f:
        f.write(f"- {now_iso()} [{ev.get('agent_type') or MAIN_ROLE}] {ev.get('tool_name')} `{target}` failed: {error}\n")


if __name__ == "__main__":
    main()
