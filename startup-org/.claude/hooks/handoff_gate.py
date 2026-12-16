#!/usr/bin/env python3
"""SubagentStop: nobody finishes without a proper handoff block.

Members end with:            Managers end with the same block plus `escalate:`.

    ## Handoff                   ## Handoff
    item: WI-012                 item: WI-012
    status: done                 status: done | in-progress | blocked | escalate
    next: eng-manager            next: ceo
    evidence: ./test.sh 68 ok    evidence: ...
                                 escalate: none | <one line for the owner>

A missing block sends the agent back once. A blocked or escalated handoff must
say what is needed (question: or escalate:).
"""
import re
import sys

from _common import load_org, read_event, roles

REQUIRED = ("item:", "status:", "next:", "evidence:")


def main() -> None:
    ev = read_event()
    if ev.get("stop_hook_active"):
        return  # already sent back once; let it stop rather than loop
    agent = ev.get("agent_type") or ""
    kind = roles(load_org()).get(agent, {}).get("kind")
    msg = ev.get("last_assistant_message") or ""
    block = msg.split("## Handoff", 1)[1].lower() if "## Handoff" in msg else ""
    missing = [k for k in REQUIRED if k not in block]
    if kind == "manager" and "escalate:" not in block:
        missing.append("escalate:")
    if missing:
        print("Finish with a '## Handoff' block that has: " + ", ".join(missing) +
              " and update the work item in vault/board/items/ to match.", file=sys.stderr)
        sys.exit(2)
    if re.search(r"status:\s*blocked", block) and "question:" not in block:
        print("A blocked handoff needs a 'question:' line saying what you need and from whom.", file=sys.stderr)
        sys.exit(2)
    if re.search(r"status:\s*escalate", block) and re.search(r"escalate:\s*(none)?\s*$", block, re.M):
        print("status: escalate needs an 'escalate:' line with the one-line decision the owner must make.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
