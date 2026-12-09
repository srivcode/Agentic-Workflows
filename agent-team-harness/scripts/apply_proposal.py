#!/usr/bin/env python3
"""Human-only step of the self-improvement loop: review and apply what the retro proposed.

    python3 scripts/apply_proposal.py 003             # apply proposal 003 (shows diff, asks y/n)
    python3 scripts/apply_proposal.py --lessons sprint-4   # accept proposed lessons from a retro
    python3 scripts/apply_proposal.py --list          # list open proposals

Agents cannot run this usefully: they cannot write to .claude/ or lessons.md,
and the guard hooks block shell writes to them. Every applied change is a git
commit, so `git revert` undoes it.
"""
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROPOSALS = ROOT / "vault" / "proposals"
LESSONS = ROOT / "vault" / "learnings" / "lessons.md"


def confirm(question: str) -> bool:
    return input(f"{question} [y/N] ").strip().lower() == "y"


def commit(message: str, *paths: Path) -> None:
    subprocess.run(["git", "-C", str(ROOT), "add", *map(str, paths)], check=False)
    subprocess.run(["git", "-C", str(ROOT), "commit", "-qm", message], check=False)


def set_status(path: Path, status: str) -> None:
    text = re.sub(r"^status:\s*\S+", f"status: {status}", path.read_text(), count=1, flags=re.M)
    path.write_text(text)


def list_open() -> None:
    for p in sorted(PROPOSALS.glob("*.md")):
        if "status: proposed" in p.read_text():
            print(f"  {p.stem}")


def apply_proposal(number: str) -> None:
    matches = sorted(PROPOSALS.glob(f"{number}*.md"))
    if not matches:
        sys.exit(f"No proposal {number} in {PROPOSALS}")
    path = matches[0]
    text = path.read_text()
    print(text)
    diff = re.search(r"```diff\n(.*?)```", text, re.S)
    if not diff:
        sys.exit("Proposal has no ```diff block. Edit it by hand or ask the team to fix it.")
    if "sandbox" in text.lower() or "permission" in text.lower() or "allowedDomains" in text:
        print("\n!! This proposal mentions the sandbox or permissions. Read it twice.\n")
    if not confirm(f"Apply {path.stem}?"):
        set_status(path, "rejected")
        print("Marked rejected. Add a reason under ## Decision so the next retro learns from it.")
        return
    result = subprocess.run(["git", "-C", str(ROOT), "apply", "--recount", "-"], input=diff.group(1), text=True)
    if result.returncode != 0:
        sys.exit("git apply failed; the file changed since the proposal. Ask the team to rebase it.")
    set_status(path, "applied")
    commit(f"chore(harness): apply proposal {path.stem}", ROOT)
    print("Applied and committed. Undo with: git revert HEAD")


def accept_lessons(retro_name: str) -> None:
    retro = ROOT / "vault" / "retros" / f"{retro_name}.md"
    section = re.search(r"## Proposed lessons\n(.*?)(\n## |\Z)", retro.read_text(), re.S)
    if not section:
        sys.exit(f"No '## Proposed lessons' section in {retro}")
    accepted = []
    for line in [l for l in section.group(1).splitlines() if l.startswith("- ")]:
        if confirm(f"Accept lesson?\n  {line}\n"):
            accepted.append(line)
    if accepted:
        with LESSONS.open("a") as f:
            f.write(f"\n<!-- accepted {date.today()} from {retro_name} -->\n" + "\n".join(accepted) + "\n")
        commit(f"chore(harness): accept {len(accepted)} lesson(s) from {retro_name}", LESSONS)
    print(f"Accepted {len(accepted)} lesson(s).")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] == "--list":
        list_open()
    elif args[0] == "--lessons" and len(args) == 2:
        accept_lessons(args[1])
    else:
        apply_proposal(args[0])
