"""Shared helpers for the harness hooks.

Every hook gets one JSON object on stdin from Claude Code and answers with an
exit code (0 = fine, 2 = block, stderr is the reason) or a JSON object on stdout.
Only the Python standard library is used, so there is nothing to install.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# The main session's role name, used when a hook event has no agent_type.
MAIN_ROLE = "scrum-master"

PROJECT_DIR = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2])).resolve()
WORKSPACE = PROJECT_DIR / "workspace"
VAULT = PROJECT_DIR / "vault"
PROFILE = VAULT / "profile" / "user-style.md"

# Folders the agents may write to. Everything else in the repo is the harness
# itself, and only a human changes it (through scripts/apply_proposal.py).
WRITABLE_ROOTS = [WORKSPACE, VAULT]
# Inside the writable roots, these stay read-only for agents.
PROTECTED = [VAULT / "learnings" / "lessons.md"]
# Readable on top of the writable roots: the harness config, so agents can
# understand their own rules.
READABLE_EXTRA = [PROJECT_DIR / ".claude", PROJECT_DIR / "CLAUDE.md", PROJECT_DIR / "docs", PROJECT_DIR / "README.md"]


def read_event() -> dict:
    try:
        return json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def resolve(path_str: str, cwd: str | None = None) -> Path:
    """Turn a tool path into an absolute, symlink-free path."""
    p = Path(os.path.expanduser(path_str))
    if not p.is_absolute():
        p = Path(cwd or PROJECT_DIR) / p
    return p.resolve()


def is_inside(path: Path, roots: list[Path]) -> bool:
    for root in roots:
        try:
            path.relative_to(root.resolve())
            return True
        except ValueError:
            continue
    return False


def deny(reason: str, event: str = "PreToolUse") -> None:
    """Block a tool call with a reason Claude can read and act on."""
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": event,
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))
    sys.exit(0)


def add_context(text: str, event: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))
    sys.exit(0)


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
