#!/usr/bin/env python3
"""Stop: when a sprint is marked complete, make sure the retro happened.

Step 2 of the self-improvement loop (reflect). Reads vault/board/sprint.md:
if it says `status: complete` and vault/retros/sprint-<n>.md does not exist,
Claude is asked once to run the retro skill before stopping.
"""
import json
import re

from _common import VAULT, read_event


def main() -> None:
    ev = read_event()
    if ev.get("stop_hook_active"):
        return
    sprint = VAULT / "board" / "sprint.md"
    if not sprint.exists():
        return
    text = sprint.read_text(encoding="utf-8")
    number = re.search(r"^sprint:\s*(\d+)", text, re.M)
    complete = re.search(r"^status:\s*complete", text, re.M)
    if complete and number and not (VAULT / "retros" / f"sprint-{number.group(1)}.md").exists():
        print(json.dumps({"decision": "block",
                          "reason": f"Sprint {number.group(1)} is complete but has no retro. Run the `retro` skill now."}))


if __name__ == "__main__":
    main()
