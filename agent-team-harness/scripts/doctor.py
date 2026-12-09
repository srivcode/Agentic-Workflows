#!/usr/bin/env python3
"""Check that this machine can run the harness safely.

    python3 scripts/doctor.py [harness-folder]
"""
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
ok = True


def check(name: str, passed: bool, fix: str = "") -> None:
    global ok
    ok &= passed
    print(f"  [{'ok' if passed else '!!'}] {name}" + ("" if passed else f"  -> {fix}"))


print(f"Harness doctor for {root}")
check("python 3.10+", sys.version_info >= (3, 10), "install Python 3.10 or newer")
check("git", shutil.which("git") is not None, "install git")
try:
    import pytest  # noqa: F401
    check("pytest (static evals)", True)
except ImportError:
    check("pytest (static evals)", False, "python3 -m pip install --user pytest")
claude = shutil.which("claude")
check("claude CLI", claude is not None, "see https://code.claude.com/docs (native installer)")
if claude:
    out = subprocess.run([claude, "--version"], capture_output=True, text=True).stdout.strip()
    print(f"       version: {out}")

system = platform.system()
if system == "Linux":
    is_wsl = "microsoft" in platform.release().lower()
    check("bubblewrap (sandbox)", shutil.which("bwrap") is not None, "sudo apt install bubblewrap")
    check("socat (sandbox network proxy)", shutil.which("socat") is not None, "sudo apt install socat")
    if is_wsl:
        print("       WSL detected: use WSL2, WSL1 cannot sandbox.")
elif system == "Darwin":
    check("macOS Seatbelt sandbox", True)
else:
    check("supported OS", False, "run inside WSL2 on Windows")

try:
    settings = json.loads((root / ".claude" / "settings.json").read_text())
    check("sandbox enabled and fail-closed",
          settings["sandbox"]["enabled"] and settings["sandbox"].get("failIfUnavailable", False))
except Exception as exc:  # noqa: BLE001
    check("settings.json readable", False, str(exc))

profile = root / "vault" / "profile" / "user-style.md"
print(f"  [--] profile: {'present' if profile.exists() else 'missing, the onboarding interview will run on first start'}")
sys.exit(0 if ok else 1)
