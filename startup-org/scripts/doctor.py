#!/usr/bin/env python3
"""Check that this machine can run the org: tools, versions, GitHub login, product checkout.

    python3 scripts/doctor.py [org-folder]
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]).resolve()
MIN_CLAUDE = (2, 1, 217)  # first version with CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH (nested subagents)


def run(*cmd: str) -> str:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return p.stdout + p.stderr
    except (OSError, subprocess.TimeoutExpired):
        return ""


def check(ok: bool, label: str, fix: str = "") -> bool:
    print(f"  [{'ok' if ok else '!!'}] {label}" + ("" if ok or not fix else f"\n       fix: {fix}"))
    return ok


def main() -> int:
    org = json.loads((ROOT / "org.json").read_text())
    print(f"Checking {ROOT}")
    good = True
    good &= check(bool(shutil.which("claude")), "Claude Code installed", "https://code.claude.com/docs")
    v = re.search(r"(\d+)\.(\d+)\.(\d+)", run("claude", "--version"))
    if v:
        version = tuple(map(int, v.groups()))
        good &= check(version >= MIN_CLAUDE, f"Claude Code {'.'.join(v.groups())} supports nested subagents",
                      "claude update  (or set limits.nesting to false in org.json)")
    good &= check(bool(shutil.which("java")) and "21" in run("java", "-version"), "JDK 21", "sdk install java 21-tem")
    good &= check(bool(shutil.which("git")), "git")
    gh = bool(shutil.which("gh"))
    good &= check(gh, "GitHub CLI (gh)", "brew install gh  /  https://cli.github.com")
    if gh:
        good &= check("Logged in" in run("gh", "auth", "status"), "gh is logged in", "gh auth login")
    product = ROOT / org["product"]["dir"]
    good &= check(product.exists(), f"product checkout at {org['product']['dir']}",
                  f"git clone https://github.com/{org['product']['repo']} {product}")
    check(bool(shutil.which("docker")), "Docker (optional, for the Infra team)")
    print("Ready." if good else "Fix the items marked !! and run this again.")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
