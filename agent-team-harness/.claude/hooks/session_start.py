#!/usr/bin/env python3
"""SessionStart: first-run detection plus a short status brief for the Scrum Master.

On a fresh clone there is no vault/profile/user-style.md (it is git-ignored, so
every person who installs the harness gets their own). In that case the hook
tells Claude to run the onboarding interview before anything else.
"""
import re

from _common import PROFILE, VAULT, WORKSPACE, add_context, read_event


def count_status() -> dict:
    counts: dict[str, int] = {}
    for item in (VAULT / "board" / "items").glob("*.md"):
        m = re.search(r"^status:\s*(\S+)", item.read_text(encoding="utf-8"), re.M)
        status = m.group(1) if m else "unknown"
        counts[status] = counts.get(status, 0) + 1
    return counts


def main() -> None:
    read_event()
    WORKSPACE.mkdir(exist_ok=True)
    first_run = ""
    if not PROFILE.exists():
        first_run = (
            "FIRST RUN: no user profile found at vault/profile/user-style.md.\n"
            "Before doing ANY other work, greet the person and run the `onboarding-interview` skill. "
            "Ask its questions a few at a time, then write the profile. Do not start a sprint until the profile exists.\n\n"
        )
    counts = count_status()
    board = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) or "empty"
    inbox = VAULT / "learnings" / "inbox.md"
    inbox_n = sum(1 for line in inbox.read_text(encoding="utf-8").splitlines() if line.startswith("- ")) if inbox.exists() else 0
    proposals = [p.name for p in (VAULT / "proposals").glob("*.md") if "status: proposed" in p.read_text(encoding="utf-8")]
    lines = [
        "Team status brief (from hooks/session_start.py):",
        f"- Board: {board}",
        f"- Learning inbox: {inbox_n} unprocessed entries" + (" (run /retro soon)" if inbox_n >= 10 else ""),
        f"- Proposals waiting for the human: {len(proposals)}" + (f" ({', '.join(proposals)})" if proposals else ""),
        "- Profile: vault/profile/user-style.md (follow it in every reply and artifact).",
    ]
    add_context(first_run + "\n".join(lines), "SessionStart")


if __name__ == "__main__":
    main()
