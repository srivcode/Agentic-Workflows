#!/usr/bin/env python3
"""Fail if a file shared by agent-team-harness/ and startup-org/ has drifted.

    python3 tools/check_shared.py
"""
import filecmp
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ["agent-team-harness", "startup-org"]


def main() -> int:
    names = [line.strip() for line in (ROOT / "tools" / "shared-files.txt").read_text().splitlines()
             if line.strip() and not line.startswith("#")]
    bad = []
    for name in names:
        a, b = (ROOT / FOLDERS[0] / name), (ROOT / FOLDERS[1] / name)
        if not a.exists() or not b.exists():
            bad.append(f"{name}: missing in {FOLDERS[0] if not a.exists() else FOLDERS[1]}")
        elif not filecmp.cmp(a, b, shallow=False):
            bad.append(f"{name}: the two copies differ")
    for line in bad:
        print(f"drift: {line}")
    print(f"{len(names) - len(bad)}/{len(names)} shared files in sync")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
