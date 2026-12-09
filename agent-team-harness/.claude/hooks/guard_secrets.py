#!/usr/bin/env python3
"""PreToolUse guard: refuse to write anything that looks like a secret."""
import re

from _common import deny, read_event

PATTERNS = {
    "AWS access key": r"AKIA[0-9A-Z]{16}",
    "private key": r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----",
    "GitHub token": r"gh[pousr]_[A-Za-z0-9]{36,}",
    "Anthropic key": r"sk-ant-[A-Za-z0-9_-]{20,}",
    "generic API key": r"(?i)(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]",
}


def main() -> None:
    event = read_event()
    ti = event.get("tool_input") or {}
    text = "\n".join(str(ti.get(k, "")) for k in ("content", "new_string"))
    for edit in ti.get("edits", []) or []:
        text += "\n" + str(edit.get("new_string", ""))
    for name, pattern in PATTERNS.items():
        if re.search(pattern, text):
            deny(f"This write looks like it contains a {name}. Use an environment variable or a placeholder "
                 "such as ${MY_API_KEY}, and never commit real secrets.")


if __name__ == "__main__":
    main()
