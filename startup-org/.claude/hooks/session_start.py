#!/usr/bin/env python3
"""SessionStart: a short status brief for the CEO.

Board by status and team, active teams against the limit, open escalations,
whether today's digest exists, the learning inbox and open proposals.
"""
from _common import VAULT, WORKSPACE, add_context, front_matter, load_org, read_event, today


def main() -> None:
    read_event()
    org = load_org()
    WORKSPACE.mkdir(exist_ok=True)
    by_status: dict[str, int] = {}
    active: set[str] = set()
    for item in (VAULT / "board" / "items").glob("*.md"):
        meta = front_matter(item)
        st = meta.get("status", "unknown")
        by_status[st] = by_status.get(st, 0) + 1
        if st == "in-progress" and meta.get("team") and meta["team"] not in org["limits"].get("exempt_from_limit", []):
            active.add(meta["team"])
    esc = [p.stem for p in (VAULT / "escalations").glob("ESC-*.md") if front_matter(p).get("status") in {"open", "raised"}]
    inbox = VAULT / "learnings" / "inbox.md"
    inbox_n = sum(1 for line in inbox.read_text(encoding="utf-8").splitlines() if line.startswith("- ")) if inbox.exists() else 0
    proposals = [p.stem for p in (VAULT / "proposals").glob("*.md") if front_matter(p).get("status") == "proposed"]
    product = WORKSPACE.parent / org["product"]["dir"]
    lines = [
        "Org status brief (hooks/session_start.py):",
        f"- Product checkout: {org['product']['dir']}" + ("" if product.exists() else
          f" MISSING. Clone it first: git clone https://github.com/{org['product']['repo']} {org['product']['dir']}"),
        f"- Board: {', '.join(f'{k}: {v}' for k, v in sorted(by_status.items())) or 'empty'}",
        f"- Active teams: {len(active)}/{org['limits']['max_active_teams']} ({', '.join(sorted(active)) or 'none'})",
        f"- Open escalations for the owner: {len(esc)}" + (f" ({', '.join(esc)})" if esc else ""),
        f"- Today's digest: {'written' if (VAULT / 'digests' / f'{today()}.md').exists() else 'not yet (run the digest skill before you stop)'}",
        f"- Learning inbox: {inbox_n} entries" + (" (run the retro skill soon)" if inbox_n >= 10 else ""),
        f"- Proposals waiting for the owner: {len(proposals)}" + (f" ({', '.join(proposals)})" if proposals else ""),
        "- Start with the triage skill to pick up new GitHub issues, then the run-org skill.",
    ]
    add_context("\n".join(lines), "SessionStart")


if __name__ == "__main__":
    main()
