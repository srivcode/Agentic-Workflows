"""Shared helpers for the startup org hooks.

Every hook gets one JSON object on stdin from Claude Code and answers with an
exit code (0 = fine, 2 = block, stderr is the reason) or a JSON object on stdout.
The org chart (teams, managers, members, write lanes, limits) lives in org.json,
so adding a role never means editing a hook. Standard library only.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# The main session's role name, used when a hook event has no agent_type.
MAIN_ROLE = "ceo"

PROJECT_DIR = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2])).resolve()
WORKSPACE = PROJECT_DIR / "workspace"
VAULT = PROJECT_DIR / "vault"
ORG_FILE = PROJECT_DIR / "org.json"
INBOX = VAULT / "learnings" / "inbox.md"

WRITABLE_ROOTS = [WORKSPACE, VAULT]
PROTECTED = [VAULT / "learnings" / "lessons.md", VAULT / "charter.md"]
READABLE_EXTRA = [PROJECT_DIR / ".claude", PROJECT_DIR / "CLAUDE.md", PROJECT_DIR / "docs",
                  PROJECT_DIR / "README.md", ORG_FILE]

FRONTEND_DIRS = {"frontend", "web", "ui", "client", "webapp", "static", "templates"}
TEST_DIRS = {"test", "tests", "__tests__", "testdata", "e2e", "__snapshots__"}


def load_org() -> dict:
    return json.loads(ORG_FILE.read_text(encoding="utf-8"))


def roles(org: dict | None = None) -> dict[str, dict]:
    """Every agent in the org: name -> {kind, team, writes, bash, web}."""
    org = org or load_org()
    out = {org["ceo"]["agent"]: {"kind": "ceo", "team": None, "writes": org["ceo"]["writes"], "bash": True}}
    for team_id, team in org["teams"].items():
        out[team["manager"]] = {"kind": "manager", "team": team_id,
                                "writes": ["vault/board", team["folder"], "vault/escalations"], "bash": False}
        for name, spec in team["members"].items():
            out[name] = {"kind": "member", "team": team_id, **spec}
    return out


def team_of(agent: str, org: dict | None = None) -> str | None:
    return roles(org).get(agent, {}).get("team")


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


def front_matter(path: Path) -> dict:
    """Read the simple `key: value` lines between the first two `---` lines."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    meta = {}
    for line in text.split("---", 2)[1].splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.split("#", 1)[0].strip()
    return meta
