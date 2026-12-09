#!/usr/bin/env python3
"""SubagentStop: a role may only finish once it has written a proper handoff.

Every role ends its last message with a block like:

    ## Handoff
    story: STORY-012
    status: ready-for-test
    next: tester
    evidence: workspace/orders/target/surefire-reports, 14 tests green

If the block is missing, the hook sends the agent back once to write it.
"""
import re
import sys

from _common import read_event

REQUIRED = ("story:", "status:", "next:")
TESTERS_NEED_EVIDENCE = {"developer", "frontend-developer", "tester"}


def main() -> None:
    ev = read_event()
    if ev.get("stop_hook_active"):
        return  # already sent back once; let it stop rather than loop
    msg = ev.get("last_assistant_message") or ""
    block = msg.split("## Handoff", 1)[1] if "## Handoff" in msg else ""
    missing = [k for k in REQUIRED if k not in block.lower()]
    if ev.get("agent_type") in TESTERS_NEED_EVIDENCE and "evidence:" not in block.lower():
        missing.append("evidence:")
    if missing:
        print("Finish with a '## Handoff' block that has: " + ", ".join(missing) +
              " Update the story file in vault/board/items/ to match.", file=sys.stderr)
        sys.exit(2)
    if re.search(r"status:\s*blocked", block, re.I) and "question:" not in block.lower():
        print("A blocked handoff needs a 'question:' line saying what you need and from whom.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
