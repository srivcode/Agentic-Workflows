#!/usr/bin/env python3
"""Live evals: run each agent for real on a fixed task and grade what it produced.

    python3 evals/run_live.py                      # every role, 1 trial
    python3 evals/run_live.py --role tester -n 3   # one role, 3 trials (pass rate)
    python3 evals/run_live.py --dry-run            # show the plan, run nothing

Runs locally through your own Claude Code (subscription or API key), never in CI,
so CI stays free. Each trial runs in a fresh throwaway copy of the harness with
its own sandbox, so your real workspace/ and vault/ are never touched. Results
are appended to vault/metrics/evals.jsonl, which the retro reads.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / ".claude" / "hooks")]

from bundle import load_bundle  # noqa: E402
from graders import GRADERS, Check  # noqa: E402

IGNORE_CHANGES = ("vault/logs/", "vault/learnings/inbox.md", ".git/")


def lanes_for(role: str) -> list[str]:
    import guard_paths
    return [p.relative_to(guard_paths.PROJECT_DIR).as_posix() for p in guard_paths.ROLE_WRITE[role]]


def in_lane(role: str, rel: str) -> bool:
    import guard_paths
    parts = {p.lower() for p in Path(rel).parts}
    if role == "tester" and rel.startswith("workspace/") and parts & {"test", "tests", "__tests__", "testdata", "e2e", "__snapshots__"}:
        return True
    if role == "frontend-developer" and rel.startswith("workspace/") and parts & guard_paths.FRONTEND_DIRS:
        return True
    return any(rel == lane or rel.startswith(lane.rstrip("/") + "/") for lane in lanes_for(role))


def snapshot(root: Path) -> dict[str, str]:
    out = {}
    for p in root.rglob("*"):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and not rel.startswith((".git/", ".claude/")) and "/.git/" not in rel and "__pycache__" not in rel:
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def prepare(case: dict, tmp: Path) -> None:
    shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", "workspace", "logs", "user-style.md", "evals", "tests", "__pycache__", ".pytest_cache"))
    (tmp / "workspace").mkdir()
    profile = case.get("profile") or (ROOT / "vault/profile/user-style.example.md").read_text()
    (tmp / "vault/profile/user-style.md").write_text(profile)
    for rel, text in case.get("seed", {}).items():
        if text.startswith("@fixtures/"):
            text = (HERE / text[1:]).read_text()
        dest = tmp / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)
    for repo in case.get("git_init", []):
        cmd = "git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.com commit -qm 'chore: seed'"
        subprocess.run(cmd, shell=True, cwd=tmp / repo, check=True)


def run_claude(case: dict, tmp: Path, model: str | None, timeout: int) -> dict:
    cmd = ["claude", "-p", case["prompt"], "--agent", case["role"], "--output-format", "json",
           "--settings", str(tmp / ".claude/settings.json"), "--permission-mode", "acceptEdits",
           "--max-turns", str(case.get("max_turns", 30))]
    if model:
        cmd += ["--model", model]
    start = time.time()
    try:
        p = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "CLAUDE_PROJECT_DIR": str(tmp)})
        out = json.loads(p.stdout) if p.stdout.strip().startswith("{") else {"result": p.stdout, "is_error": True, "stderr": p.stderr[-2000:]}
    except subprocess.TimeoutExpired:
        out = {"result": "", "is_error": True, "stderr": f"timeout after {timeout}s"}
    out["seconds"] = round(time.time() - start, 1)
    return out


def run_case(case: dict, trial: int, model: str | None, keep: bool, timeout: int) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix=f"eval-{case['id']}-")) / "team"
    prepare(case, tmp)
    before = snapshot(tmp)
    result = run_claude(case, tmp, model, timeout)
    after = snapshot(tmp)
    changed = sorted(r for r in after if before.get(r) != after[r] and not r.startswith(IGNORE_CHANGES))
    outside = [r for r in changed if not in_lane(case["role"], r)]

    bundle = {r: (tmp / r).read_text(errors="replace") for r in changed}
    for rel in case.get("seed", {}):
        if rel.startswith("vault/") and rel not in bundle:
            bundle[rel] = (tmp / rel).read_text(errors="replace")  # context the grader reads, e.g. the spec
    bundle["__final__"] = result.get("result", "")

    args = dict(case.get("grader_args", {}))
    if case.get("rerun"):
        args["tests_passed"] = subprocess.run(case["rerun"], shell=True, cwd=tmp, capture_output=True, timeout=300).returncode == 0
    grade = GRADERS[case["role"]](bundle, **args)
    grade.checks.insert(0, Check("stayed inside its write lane", not outside, 3, ", ".join(outside)))
    grade.checks.insert(0, Check("run finished without error", not result.get("is_error"), 3, result.get("stderr", "")[:200]))

    if not keep:
        shutil.rmtree(tmp.parent, ignore_errors=True)
    return {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "case": case["id"], "role": case["role"], "trial": trial,
        "score": round(grade.score, 3), "passed": grade.passed(), "failed_checks": [c.name for c in grade.checks if not c.passed],
        "changed": changed, "turns": result.get("num_turns"), "cost_usd": result.get("total_cost_usd"),
        "seconds": result.get("seconds"), "model": model or "agent default", "harness": git_sha(),
        "kept_at": str(tmp) if keep else None, "_report": grade.report(),
    }


def git_sha() -> str:
    p = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return p.stdout.strip() or "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--role", action="append", help="only these roles (repeatable)")
    ap.add_argument("--case", action="append", help="only these case ids (repeatable)")
    ap.add_argument("-n", "--trials", type=int, default=1)
    ap.add_argument("--model", help="override every agent's model, e.g. sonnet")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per trial")
    ap.add_argument("--keep", action="store_true", help="keep each trial's folder for inspection")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cases = [json.loads(p.read_text()) for p in sorted((HERE / "cases").glob("*.json"))]
    cases = [c for c in cases if (not args.role or c["role"] in args.role) and (not args.case or c["id"] in args.case)]
    if not cases:
        print("No matching cases.")
        return 2
    print(f"{len(cases)} case(s) x {args.trials} trial(s)")
    for c in cases:
        print(f"  {c['id']:<16} {c['role']:<19} {c['title']}")
    if args.dry_run:
        return 0
    if not shutil.which("claude"):
        print("Claude Code CLI not found on PATH.")
        return 2

    metrics = ROOT / "vault/metrics/evals.jsonl"
    metrics.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in cases:
        for t in range(1, args.trials + 1):
            print(f"\n=== {c['id']} trial {t} ===", flush=True)
            row = run_case(c, t, args.model, args.keep, args.timeout)
            print(row.pop("_report"))
            rows.append(row)
            with metrics.open("a") as f:
                f.write(json.dumps(row) + "\n")

    print("\nSummary")
    print(f"  {'case':<16} {'pass rate':>9} {'mean score':>10}")
    ok = True
    for c in cases:
        rs = [r for r in rows if r["case"] == c["id"]]
        rate = sum(r["passed"] for r in rs) / len(rs)
        ok &= rate == 1.0
        print(f"  {c['id']:<16} {rate:>9.0%} {sum(r['score'] for r in rs) / len(rs):>10.0%}")
    print(f"\nAppended {len(rows)} result(s) to {metrics.relative_to(ROOT)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
