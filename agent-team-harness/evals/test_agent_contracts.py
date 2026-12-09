"""Static evals: check every agent definition against its contract.

Free and deterministic, runs in CI and after every applied harness proposal
(scripts/apply_proposal.py), so a self-improvement change can't quietly break
a role's tools, lanes or handoff format.
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
AGENTS_DIR = ROOT / ".claude" / "agents"

# The contract per role: tools it must have, tools it must never have,
# the lane folders its prompt must name, and handoff fields it must emit.
CONTRACTS = {
    "scrum-master": dict(must={"Agent", "Read", "Write", "Edit", "Skill"}, never=set(), lanes=["vault/board"], handoff=False),
    "functional-analyst": dict(must={"Read", "Write", "Edit"}, never={"Bash", "Agent", "WebFetch"}, lanes=["vault/specs"], handoff=True),
    "architect": dict(must={"Read", "Write", "Edit"}, never={"Bash", "Agent"}, lanes=["vault/decisions"], handoff=True),
    "ui-ux-designer": dict(must={"Read", "Write", "Edit"}, never={"Bash", "Agent"}, lanes=["vault/design"], handoff=True),
    "developer": dict(must={"Read", "Write", "Edit", "Bash"}, never={"Agent", "WebFetch"}, lanes=["workspace/"], handoff=True, evidence=True),
    "frontend-developer": dict(must={"Read", "Write", "Edit", "Bash"}, never={"Agent", "WebFetch"}, lanes=["frontend"], handoff=True, evidence=True),
    "tester": dict(must={"Read", "Write", "Edit", "Bash"}, never={"Agent", "WebFetch"}, lanes=["test"], handoff=True, evidence=True),
}
VALID_MODELS = {"opus", "sonnet", "haiku", "fable", "inherit"}


def parse(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    assert m, f"{path.name}: missing YAML front matter"
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2)


def tools_of(meta: dict) -> set[str]:
    raw = re.sub(r"\([^)]*\)", "", meta.get("tools", ""))
    return {t.strip() for t in raw.split(",") if t.strip()}


AGENT_FILES = sorted(AGENTS_DIR.glob("*.md"))


def test_every_role_has_a_contract_and_a_file():
    assert {p.stem for p in AGENT_FILES} == set(CONTRACTS)


@pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.stem)
def test_front_matter(path):
    meta, body = parse(path)
    assert meta.get("name") == path.stem
    assert len(meta.get("description", "")) >= 60, "description too short to route on"
    assert re.search(r"\buse\b", meta["description"], re.I), "description should say when to use the agent"
    assert meta.get("model") in VALID_MODELS
    assert meta.get("permissionMode", "default") not in {"bypassPermissions"}, "no agent may bypass permissions"
    if path.stem != "scrum-master":
        assert meta.get("maxTurns", "").isdigit() and int(meta["maxTurns"]) <= 80, "subagents need a turn budget"


@pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.stem)
def test_least_privilege_tools(path):
    meta, _ = parse(path)
    c = CONTRACTS[path.stem]
    tools = tools_of(meta)
    assert c["must"] <= tools, f"missing tools: {c['must'] - tools}"
    assert not (c["never"] & tools), f"forbidden tools: {c['never'] & tools}"


@pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.stem)
def test_prompt_reads_profile_and_lessons(path):
    _, body = parse(path)
    assert "profile" in body, "every role must follow the user's style profile"
    assert "lessons" in body, "every role must follow the approved lessons"


@pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.stem)
def test_prompt_names_its_lane(path):
    _, body = parse(path)
    for lane in CONTRACTS[path.stem]["lanes"]:
        assert lane in body, f"prompt never names its lane {lane}"


@pytest.mark.parametrize("path", [p for p in AGENT_FILES if CONTRACTS[p.stem]["handoff"]], ids=lambda p: p.stem)
def test_handoff_template(path):
    _, body = parse(path)
    block = body.split("## Handoff", 1)[1] if "## Handoff" in body else ""
    for field in ("story:", "status:", "next:"):
        assert field in block, f"handoff template lacks {field}"
    if CONTRACTS[path.stem].get("evidence"):
        assert "evidence:" in block
    nxt = re.search(r"next:\s*(.+)", block).group(1)
    for role in [r.strip() for r in nxt.split("|")]:
        assert role in CONTRACTS, f"handoff points to unknown role {role}"


def test_scrum_master_can_reach_every_role():
    meta, _ = parse(AGENTS_DIR / "scrum-master.md")
    allowed = re.search(r"Agent\(([^)]*)\)", meta["tools"]).group(1)
    assert {r.strip() for r in allowed.split(",")} == set(CONTRACTS) - {"scrum-master"}


def test_hooks_and_lanes_cover_every_role():
    import guard_paths  # noqa: E402  (path set in conftest)
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    gated = set(settings["hooks"]["SubagentStop"][0]["matcher"].split("|"))
    assert gated == set(CONTRACTS) - {"scrum-master"}, "every subagent needs the handoff gate"
    assert set(guard_paths.ROLE_WRITE) == set(CONTRACTS), "every role needs a write lane"
    assert settings["sandbox"]["enabled"] and settings["sandbox"]["failIfUnavailable"]
    assert settings["sandbox"]["allowUnsandboxedCommands"] is False


def test_docs_list_every_role():
    claude_md = (ROOT / "CLAUDE.md").read_text()
    sprint = (ROOT / ".claude" / "skills" / "sprint" / "SKILL.md").read_text()
    for role in CONTRACTS:
        assert f"`{role}`" in claude_md, f"CLAUDE.md team table misses {role}"
        if role != "scrum-master":
            assert role in sprint, f"sprint skill never uses {role}"


def test_every_role_has_a_grader_and_a_live_case():
    from graders import GRADERS
    cases = {json.loads(p.read_text())["role"] for p in (Path(__file__).parent / "cases").glob("*.json")}
    assert set(GRADERS) == set(CONTRACTS)
    assert cases == set(CONTRACTS), f"live cases missing for {set(CONTRACTS) - cases}"
