"""Tests for the org's guardrail and loop hooks. Run: python3 -m pytest tests/ evals/ -q"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1]


@pytest.fixture()
def org(tmp_path):
    root = tmp_path / "org"
    shutil.copytree(SRC, root, ignore=shutil.ignore_patterns("tests", "__pycache__", "logs", ".pytest_cache"))
    (root / "workspace" / "your-product" / "src").mkdir(parents=True)
    return root


def run(root: Path, hook: str, event: dict):
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(root)}
    event.setdefault("cwd", str(root))
    p = subprocess.run([sys.executable, str(root / ".claude" / "hooks" / hook)],
                       input=json.dumps(event), capture_output=True, text=True, env=env)
    out = json.loads(p.stdout) if p.stdout.strip() else {}
    return p.returncode, out, p.stderr


def denied(out: dict) -> bool:
    return out.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"


def item(root: Path, n: int, team: str, status: str) -> None:
    (root / "vault" / "board" / "items" / f"WI-{n:03}.md").write_text(
        f"---\nid: WI-{n:03}\nteam: {team}\nstatus: {status}   # comment\n---\n## Goal\n")


# guard_paths ---------------------------------------------------------------
P = "workspace/your-product/"
@pytest.mark.parametrize("role,rel,ok", [
    (None, "vault/board/items/WI-001.md", True),          # main thread = CEO
    (None, "vault/escalations/ESC-001.md", True),
    (None, P + "src/Main.java", False),                    # the CEO never codes
    (None, "vault/charter.md", False),                     # the owner only
    (None, "vault/learnings/lessons.md", False),
    ("eng-manager", "vault/board/items/WI-001.md", True),
    ("eng-manager", "vault/escalations/ESC-002.md", True),
    ("eng-manager", P + "src/Main.java", False),           # managers never code
    ("backend-developer", P + "src/main/java/fb/Api.java", True),
    ("backend-developer", "workspace/other/Main.java", False),
    ("backend-developer", "vault/specs/WI-001.md", False),
    ("frontend-developer", P + "web/index.html", True),
    ("frontend-developer", P + "src/main/java/fb/Api.java", False),
    ("test-engineer", P + "src/test/java/fb/Checks.java", True),
    ("test-engineer", P + "src/main/java/fb/Api.java", False),
    ("appsec-engineer", "vault/security/WI-001.md", True),
    ("appsec-engineer", P + "src/main/java/fb/Api.java", False),  # security finds, never fixes
    ("compliance-auditor", "vault/audit/WI-001.md", True),
    ("compliance-auditor", "vault/security/WI-001.md", False),
    ("market-researcher", "vault/research/WI-001.md", True),
    ("build-engineer", P + "pom.xml", True),
    ("business-analyst", "vault/specs/WI-001.md", True),
    ("ux-designer", "vault/design/WI-001.md", True),
    ("ux-designer", P + "web/index.html", False),
    ("process-auditor", "vault/learnings/inbox.md", True),  # everyone may note a surprise
    ("backend-developer", "org.json", False),
    ("backend-developer", ".claude/settings.json", False),
    ("rogue-agent", "vault/board/items/WI-001.md", False),
    ("planning-architect", "vault/plans/PLAN-001-launch.md", True),
    ("planning-architect", "vault/board/items/WI-009.md", False),       # the CEO makes items from the plan
    ("review-architect", "vault/reviews/WI-001.md", True),
    ("review-architect", P + "src/main/java/fb/Api.java", False),       # reviewers never fix
    ("architecture-manager", "vault/plans/roadmap.md", True),
])
def test_write_lanes(org, role, rel, ok):
    ev = {"tool_name": "Write", "tool_input": {"file_path": str(org / rel), "content": "x"}}
    if role:
        ev["agent_type"] = role
    _, out, _ = run(org, "guard_paths.py", ev)
    assert denied(out) != ok, out


def test_reads_outside_are_blocked(org):
    _, out, _ = run(org, "guard_paths.py", {"tool_name": "Read", "tool_input": {"file_path": "/etc/passwd"}})
    assert denied(out)
    _, out, _ = run(org, "guard_paths.py", {"tool_name": "Read", "tool_input": {"file_path": str(org / "org.json")}})
    assert not denied(out)


# guard_bash ----------------------------------------------------------------
@pytest.mark.parametrize("role,cmd,ok", [
    ("backend-developer", "./test.sh", True),
    ("backend-developer", "git switch -c feat/WI-001-maven", True),
    ("backend-developer", "git push -u origin feat/WI-001-maven", True),
    ("backend-developer", "git -C workspace/your-product push -u origin feat/WI-001-main-page", True),
    ("backend-developer", "git push origin main", False),
    ("backend-developer", "git -C workspace/your-product push origin HEAD:main", False),
    ("backend-developer", "git push", False),                       # branch must be named
    ("backend-developer", "git push --force origin feat/x", False),
    (None, "gh pr merge 3 --squash", False),
    (None, "gh pr create --repo your-org/your-product --head feat/x --base main --title t --body b", True),
    (None, "gh issue list --repo your-org/your-product --state open", True),
    (None, "gh issue create --repo someone/else --title x", False),
    (None, "gh secret set MOLLIE_API_KEY", False),
    (None, "gh api repos/your-org/your-product", False),
    (None, "gh release create v1", False),
    ("backend-developer", "gh issue list", False),                  # only the CEO uses gh
    ("backend-developer", "ANTHROPIC_API_KEY=sk-x ./run.sh", False),
    ("backend-developer", "PAYMENTS=mollie MOLLIE_API_KEY=test_x ./run.sh", False),
    ("backend-developer", "STRIPE_SECRET_KEY=sk_test_x ./run.sh", False),
    ("backend-developer", "curl -s https://api.stripe.com/v1/charges", False),
    ("appsec-engineer", "grep -rn MOLLIE_API_KEY src/", True),      # reading about keys is fine
    ("platform-engineer", "DATABASE_URL=jdbc:postgresql://localhost:5432/fb ./run.sh", True),
    ("platform-engineer", "DATABASE_URL=jdbc:postgresql://prod.example.com:5432/fb ./run.sh", False),
    ("build-engineer", "docker build -t fb:dev .", True),
    ("build-engineer", "docker push ghcr.io/your-org/app", False),
    ("build-engineer", "kubectl apply -f k8s.yml", False),
    ("backend-developer", "curl https://example.com", False),
    ("backend-developer", "echo x > .claude/settings.json", False),
    ("backend-developer", "sed -i s/a/b/ org.json", False),
    ("review-architect", "python3 tools/archway/scripts/validate_model.py vault/decisions/architecture/model.yaml --repo workspace/your-product", True),
    ("review-architect", "python3 tools/archway/scripts/discover.py workspace/your-product --out vault/reviews/WI-001-map", True),
    ("review-architect", "cp evil.py tools/archway/scripts/validate_model.py", False),   # the add-on is read-only
    ("backend-developer", "cat ~/.ssh/id_rsa", False),
])
def test_bash_gates(org, role, cmd, ok):
    ev = {"tool_name": "Bash", "tool_input": {"command": cmd}}
    if role:
        ev["agent_type"] = role
    _, out, _ = run(org, "guard_bash.py", ev)
    assert denied(out) != ok, out


# guard_wip -----------------------------------------------------------------
def call(org, caller, target):
    ev = {"tool_name": "Agent", "tool_input": {"subagent_type": target, "prompt": "WI-001"}}
    if caller:
        ev["agent_type"] = caller
    return run(org, "guard_wip.py", ev)[1]


def test_ceo_calls_managers_not_specialists(org):
    assert not denied(call(org, None, "eng-manager"))
    assert denied(call(org, None, "backend-developer"))


def test_managers_stay_in_their_team(org):
    assert not denied(call(org, "eng-manager", "backend-developer"))
    assert denied(call(org, "eng-manager", "appsec-engineer"))
    assert denied(call(org, "eng-manager", "qa-manager"))
    assert denied(call(org, "backend-developer", "test-engineer"))
    assert denied(call(org, None, "general-purpose"))
    assert not denied(call(org, None, "architecture-manager"))
    assert not denied(call(org, "architecture-manager", "review-architect"))
    assert denied(call(org, "architecture-manager", "architect"))       # Engineering's architect is not theirs


def test_at_most_three_active_teams(org):
    for n, team in enumerate(["infra", "engineering", "security"], 1):
        item(org, n, team, "in-progress")
    item(org, 4, "research", "ready")
    assert denied(call(org, None, "research-manager"))      # a 4th team may not start
    assert not denied(call(org, None, "infra-manager"))      # an active team may continue
    item(org, 1, "infra", "done")
    assert not denied(call(org, None, "research-manager"))


def test_architecture_reviews_are_exempt_from_the_limit(org):
    for n, team in enumerate(["infra", "engineering", "qa"], 1):
        item(org, n, team, "in-progress")
    item(org, 4, "architecture", "in-progress")
    assert not denied(call(org, None, "architecture-manager"))   # reviews never wait for a slot
    item(org, 1, "infra", "done")
    assert not denied(call(org, None, "security-manager"))       # and never take one


def test_nesting_fallback_lets_ceo_call_members(org):
    cfg = json.loads((org / "org.json").read_text())
    cfg["limits"]["nesting"] = False
    (org / "org.json").write_text(json.dumps(cfg))
    assert not denied(call(org, None, "backend-developer"))


# handoff_gate --------------------------------------------------------------
MEMBER_OK = "Done.\n## Handoff\nitem: WI-001\nstatus: done\nnext: eng-manager\nevidence: ./test.sh 68 ok"


@pytest.mark.parametrize("agent,msg,ok", [
    ("backend-developer", MEMBER_OK, True),
    ("backend-developer", "All done!", False),
    ("backend-developer", MEMBER_OK.replace("evidence: ./test.sh 68 ok", ""), False),
    ("eng-manager", MEMBER_OK, False),                                    # managers need escalate:
    ("eng-manager", MEMBER_OK + "\nescalate: none", True),
    ("eng-manager", MEMBER_OK.replace("status: done", "status: escalate") + "\nescalate: none", False),
    ("eng-manager", MEMBER_OK.replace("status: done", "status: escalate") + "\nescalate: merge PR 4?", True),
    ("backend-developer", MEMBER_OK.replace("status: done", "status: blocked"), False),
    ("backend-developer", MEMBER_OK.replace("status: done", "status: blocked") + "\nquestion: which JDK?", True),
])
def test_handoff_gate(org, agent, msg, ok):
    code, _, _ = run(org, "handoff_gate.py", {"agent_type": agent, "last_assistant_message": msg})
    assert (code == 0) == ok


# session hooks -------------------------------------------------------------
def test_session_start_brief(org):
    item(org, 1, "engineering", "in-progress")
    (org / "vault" / "escalations" / "ESC-001.md").write_text("---\nstatus: raised\n---\n")
    _, out, _ = run(org, "session_start.py", {})
    text = out["hookSpecificOutput"]["additionalContext"]
    assert "Active teams: 1/3 (engineering)" in text
    assert "ESC-001" in text


def test_stop_asks_for_digest_once(org):
    logs = org / "vault" / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / f"{datetime.now():%Y-%m-%d}.jsonl").write_text('{"tool": "Bash"}\n')
    _, out, _ = run(org, "session_wrap.py", {})
    assert out.get("decision") == "block"
    _, out, _ = run(org, "session_wrap.py", {"stop_hook_active": True})
    assert out == {}
    (org / "vault" / "digests" / f"{datetime.now():%Y-%m-%d}.md").write_text("# Digest\n")
    _, out, _ = run(org, "session_wrap.py", {})
    assert out == {}


def test_secrets_never_reach_disk(org):
    ev = {"tool_name": "Write", "tool_input": {"file_path": str(org / "vault/x.md"), "content": "key = 'sk-ant-" + "a" * 30 + "'"}}
    _, out, _ = run(org, "guard_secrets.py", ev)
    assert denied(out)
