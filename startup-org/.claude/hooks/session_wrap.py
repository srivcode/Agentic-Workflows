#!/usr/bin/env python3
"""Stop: before the CEO stops on a day with work, make sure the daily digest exists.

The owner sees the org through the digest and through escalation issues only, so
a working day without a digest is invisible to him. Asks once.
"""
import json

from _common import VAULT, read_event, today


def worked_today() -> bool:
    log = VAULT / "logs" / f"{today()}.jsonl"
    return log.exists() and log.stat().st_size > 0


def main() -> None:
    ev = read_event()
    if ev.get("stop_hook_active"):
        return
    if worked_today() and not (VAULT / "digests" / f"{today()}.md").exists():
        print(json.dumps({"decision": "block",
                          "reason": "The org worked today but there is no digest. Run the `digest` skill, then stop."}))


if __name__ == "__main__":
    main()
