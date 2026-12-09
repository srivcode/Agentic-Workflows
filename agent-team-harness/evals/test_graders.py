"""Meta-evals: each grader must pass the good fixture and fail the bad one.

Free and deterministic, runs in CI. If a grader stops telling good from bad,
the live evals that use it can't be trusted either.
"""
from pathlib import Path

import pytest

from bundle import load_bundle
from graders import GRADERS

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize("role", sorted(GRADERS))
def test_good_fixture_passes(role):
    grade = GRADERS[role](load_bundle(FIXTURES / role / "good"))
    assert grade.passed(), grade.report()


@pytest.mark.parametrize("role", sorted(GRADERS))
def test_bad_fixture_fails(role):
    grade = GRADERS[role](load_bundle(FIXTURES / role / "bad"))
    assert not grade.passed(), grade.report()
    assert grade.score < 0.5, grade.report()


def test_tester_must_find_planted_bug():
    from graders import grade_test_report
    good = grade_test_report(load_bundle(FIXTURES / "tester" / "good"), planted_ac="AC2")
    assert good.passed(), good.report()
    missed = grade_test_report(load_bundle(FIXTURES / "tester" / "good"), planted_ac="AC3")
    assert not missed.passed()


def test_rerun_failure_is_critical():
    from graders import grade_backend_change
    grade = grade_backend_change(load_bundle(FIXTURES / "developer" / "good"), tests_passed=False)
    assert not grade.passed() and "test suite passes when re-run by the grader" in grade.critical_failed
