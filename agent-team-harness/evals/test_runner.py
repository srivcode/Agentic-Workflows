"""Plumbing test for run_live.py with a stand-in `claude` that replays a fixture.

No model is called. Proves the runner seeds a fresh copy, finds changed files,
enforces lanes, re-runs tests and grades, so a live score means what it says.
"""
import json
import os
import stat
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent

FAKE = """#!{python}
import json, os, shutil, sys
from pathlib import Path
src = Path(os.environ["FAKE_FIXTURE"])
for p in src.rglob("*"):
    if p.is_file() and p.name != "final.md":
        dest = Path.cwd() / p.relative_to(src)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(p, dest)
print(json.dumps({{"result": (src / "final.md").read_text(), "is_error": False, "num_turns": 3, "total_cost_usd": 0}}))
"""


@pytest.fixture()
def fake_claude(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    exe = bin_dir / "claude"
    exe.write_text(FAKE.format(python=sys.executable))
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    return monkeypatch


def case(case_id):
    return json.loads((HERE / "cases" / f"{case_id}.json").read_text())


def test_good_developer_run_passes(fake_claude):
    import run_live
    fake_claude.setenv("FAKE_FIXTURE", str(HERE / "fixtures/developer/good"))
    row = run_live.run_case(case("dev-implement"), 1, None, False, 120)
    assert row["passed"], row["_report"]
    assert "workspace/shop/shop/discount.py" in row["changed"]


def test_lane_violation_and_bad_work_fail(fake_claude):
    import run_live
    fake_claude.setenv("FAKE_FIXTURE", str(HERE / "fixtures/frontend-developer/bad"))
    row = run_live.run_case(case("fe-implement"), 1, None, False, 120)
    assert not row["passed"]
    assert "stayed inside its write lane" in row["failed_checks"]


def test_tester_good_run_finds_planted_bug(fake_claude):
    import run_live
    fake_claude.setenv("FAKE_FIXTURE", str(HERE / "fixtures/tester/good"))
    row = run_live.run_case(case("qa-find-bug"), 1, None, False, 120)
    assert row["passed"], row["_report"]
