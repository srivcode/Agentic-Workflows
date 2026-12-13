"""Static contract checks: the agent files, settings, docs and org.json agree.

Free and deterministic. Runs in CI and after every applied proposal
(scripts/apply_proposal.py), so a self-improvement change cannot quietly break
the org chart, a role's tools or the handoff format.
"""
import json
import re
from pathlib import Path

import pytest

from _common import roles

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / ".claude" / "agents"
ORG = json.loads((ROOT / "org.json").read_text())
ROLES = roles(ORG)
FILES = sorted(AGENTS.glob("*.md"))
VALID_MODELS = {"opus", "sonnet", "haiku", "fable", "inherit"}


def parse(path: Path) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", path.read_text(encoding="utf-8"), re.S)
    assert m, f"{path.name}: missing front matter"
    meta = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    return {k.strip(): v.strip() for k, v in meta.items()}, m.group(2)


def tools(meta: dict) -> set[str]:
    return {t.strip() for t in re.sub(r"\([^)]*\)", "", meta.get("tools", "")).split(",") if t.strip()}


def delegates(meta: dict) -> set[str]:
    m = re.search(r"Agent\(([^)]*)\)", meta.get("tools", ""))
    return {r.strip() for r in m.group(1).split(",")} if m else set()


def test_every_role_has_exactly_one_agent_file():
    assert {p.stem for p in FILES} == set(ROLES)


def test_nine_teams_each_with_a_manager_and_specialists():
    assert set(ORG["teams"]) == {"architecture", "infra", "engineering", "analysis", "research", "qa", "design", "security", "audit"}
    for team in ORG["teams"].values():
        assert team["manager"].endswith("-manager") and len(team["members"]) >= 2


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_front_matter(path):
    meta, body = parse(path)
    assert meta["name"] == path.stem
    assert len(meta["description"]) >= 60 and re.search(r"\buse\b", meta["description"], re.I)
    assert meta["model"] in VALID_MODELS
    assert meta.get("permissionMode", "default") != "bypassPermissions"
    if ROLES[path.stem]["kind"] != "ceo":
        assert meta.get("maxTurns", "").isdigit() and int(meta["maxTurns"]) <= 80
    assert "charter" in body and "lessons" in body, "every role follows the charter and lessons"


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_delegation_matches_the_org_chart(path):
    meta, _ = parse(path)
    r = ROLES[path.stem]
    if r["kind"] == "ceo":
        assert delegates(meta) == {t["manager"] for t in ORG["teams"].values()}
    elif r["kind"] == "manager":
        assert delegates(meta) == set(ORG["teams"][r["team"]]["members"])
        assert not ({"Bash", "WebFetch"} & tools(meta)), "managers plan and check; they do not run code"
    else:
        assert "Agent" not in tools(meta), "specialists never delegate"
        assert ("Bash" in tools(meta)) == bool(r.get("bash"))
        assert ("WebFetch" in tools(meta)) == bool(r.get("web"))


@pytest.mark.parametrize("path", [p for p in FILES if ROLES[p.stem]["kind"] != "ceo"], ids=lambda p: p.stem)
def test_handoff_template(path):
    meta, body = parse(path)
    block = body.split("## Handoff", 1)[1]
    for field in ("item:", "status:", "next:", "evidence:"):
        assert field in block
    nxt = re.search(r"next:\s*(.+)", block).group(1).strip()
    r = ROLES[path.stem]
    if r["kind"] == "manager":
        assert nxt == "ceo" and "escalate:" in block
    else:
        assert nxt == ORG["teams"][r["team"]]["manager"], "specialists report to their own manager"


def test_settings_wire_every_hook_and_role():
    s = json.loads((ROOT / ".claude" / "settings.json").read_text())
    assert s["agent"] == ORG["ceo"]["agent"]
    assert int(s["env"]["CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"]) >= 2, "CEO -> manager -> specialist needs depth 2"
    assert set(s["hooks"]["SubagentStop"][0]["matcher"].split("|")) == set(ROLES) - {ORG["ceo"]["agent"]}
    wired = json.dumps(s["hooks"])
    for hook in (ROOT / ".claude" / "hooks").glob("*.py"):
        if not hook.name.startswith("_"):
            assert hook.name in wired, f"{hook.name} is not wired in settings.json"
    sb = s["sandbox"]
    assert sb["enabled"] and sb["failIfUnavailable"] and sb["allowUnsandboxedCommands"] is False
    assert "api.anthropic.com" not in sb["network"]["allowedDomains"]
    assert "api.mollie.com" not in sb["network"]["allowedDomains"]
    deny = s["permissions"]["deny"]
    for rule in ("Bash(gh pr merge *)", "Edit(./org.json)", "Edit(./vault/charter.md)", "WebFetch(domain:api.mollie.com)"):
        assert rule in deny


def test_docs_name_every_role():
    claude_md = (ROOT / "CLAUDE.md").read_text()
    for role in ROLES:
        assert f"`{role}`" in claude_md, f"CLAUDE.md org chart misses {role}"


def test_charter_keeps_harshits_gates():
    charter = (ROOT / "vault" / "charter.md").read_text().lower()
    for words in ("merg", "payments", "5 eur", "secrets", "needs-harshit", "digest", "2 tries"):
        assert words in charter


def test_skills_and_hooks_name_the_product_from_org_json():
    """Skills are prose, so they spell the repo out; it must be the one in org.json."""
    repo = ORG["product"]["repo"]
    for skill in (ROOT / ".claude" / "skills").glob("*/SKILL.md"):
        for found in re.findall(r"--repo\s+([\w.-]+/[\w.-]+)", skill.read_text()):
            assert found == repo, f"{skill.parent.name} names {found}, org.json says {repo}"
    import _common
    assert _common.MAIN_ROLE == ORG["ceo"]["agent"]
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    assert settings["agent"] == _common.MAIN_ROLE
