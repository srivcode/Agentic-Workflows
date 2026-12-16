#!/usr/bin/env python3
"""PreToolUse guard for Bash: block commands that escape the sandbox or do damage.

The OS sandbox is the real wall. This hook gives fast, readable refusals and
catches things the sandbox allows, such as rewriting git history.
"""
import re
import shlex

from _common import PROJECT_DIR, deny, read_event, resolve

BLOCKED = [
    (r"\bsudo\b|\bsu\s", "Privilege escalation is never allowed."),
    (r"\brm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)+(/|~|\$HOME|\.\.)", "Recursive delete outside the project is blocked."),
    (r"\b(curl|wget|nc|ncat|telnet|ssh|scp|rsync)\b", "Raw network tools are blocked. Ask the Scrum Master to use WebFetch, or add a domain through a proposal."),
    (r"\|\s*(ba|z)?sh\b|\beval\b|base64\s+(-d|--decode).*\|", "Piping text into a shell is blocked."),
    (r"\bgit\s+push\b.*(--force|-f\b)|\bgit\s+reset\s+--hard|\bgit\s+clean\s+-[a-z]*f", "History-rewriting or destructive git is blocked."),
    (r"\bgit\s+config\s+--global", "Global git config is outside the sandbox."),
    (r"\b(printenv|env)\s*($|\|)|\bset\s*$", "Dumping environment variables can leak secrets."),
    (r"(>|\btee\b|\bsed\s+-i|\bmv\b|\bcp\b|\brm\b).*(\.claude/|CLAUDE\.md|scripts/|tools/archway|lessons\.md)", "The harness files are read-only for agents. Write a proposal in vault/proposals/."),
    (r"\bchmod\s+(-R\s+)?777", "World-writable permissions are blocked."),
    (r"\b(docker|podman)\b.*(--privileged|-v\s*/:)", "Privileged containers are blocked."),
]
# Absolute paths an agent may name outside the project (tools, temp, devices).
OK_PREFIXES = ("/tmp", "/dev/null", "/dev/stdout", "/dev/stderr", "/usr", "/bin", "/opt", "/etc/alternatives")


def main() -> None:
    event = read_event()
    cmd = (event.get("tool_input") or {}).get("command", "")
    for pattern, reason in BLOCKED:
        if re.search(pattern, cmd):
            deny(f"Blocked by guard_bash: {reason}")
    try:
        tokens = shlex.split(cmd, posix=True)
    except ValueError:
        tokens = cmd.split()
    for tok in tokens:
        for part in re.split(r"[=:]", tok):
            if part.startswith(("~", "$HOME", "/", "..")):
                if part.startswith(OK_PREFIXES):
                    continue
                path = resolve(part.replace("$HOME", "~"), event.get("cwd"))
                try:
                    path.relative_to(PROJECT_DIR)
                except ValueError:
                    deny(f"Blocked by guard_bash: '{part}' points outside the project folder. Work inside workspace/.")


if __name__ == "__main__":
    main()
