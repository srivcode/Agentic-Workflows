"""Deterministic graders for what each agent produces.

A grader takes a bundle, a dict of {relative path: file text} plus the
agent's final message under the key "__final__", and returns a list of
Check results. No model is involved, so a grade is free, fast and repeatable.

The same graders score two things:
  - fixtures in evals/fixtures/ (CI, free): proves each grader tells good from bad
  - live runs of the agents (evals/run_live.py, local, uses your Claude Code)
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Check:
    name: str
    passed: bool
    weight: int = 1
    detail: str = ""


@dataclass
class Grade:
    grader: str
    checks: list[Check] = field(default_factory=list)

    @property
    def score(self) -> float:
        total = sum(c.weight for c in self.checks)
        return sum(c.weight for c in self.checks if c.passed) / total if total else 0.0

    @property
    def critical_failed(self) -> list[str]:
        return [c.name for c in self.checks if not c.passed and c.weight >= 3]

    def passed(self, threshold: float = 0.8) -> bool:
        return self.score >= threshold and not self.critical_failed

    def report(self) -> str:
        lines = [f"{self.grader}: {self.score:.0%}"]
        lines += [f"  [{'x' if c.passed else ' '}] {c.name}" + (f" ({c.detail})" if c.detail and not c.passed else "")
                  for c in self.checks]
        return "\n".join(lines)


# ---------------------------------------------------------------- helpers
def find(bundle: dict, pattern: str) -> list[tuple[str, str]]:
    rx = re.compile(pattern)
    return [(p, t) for p, t in bundle.items() if rx.search(p)]


def first(bundle: dict, pattern: str) -> str:
    hits = find(bundle, pattern)
    return hits[0][1] if hits else ""


def section(text: str, heading: str) -> str:
    """Body under a heading, up to the next heading of the same or higher level."""
    m = re.search(rf"^(#+)\s*{heading}[^\n]*\n", text, re.M | re.I)
    if not m:
        return ""
    level = len(m.group(1))
    rest = text[m.end():]
    end = re.search(rf"^#{{1,{level}}}\s", rest, re.M)
    return (rest[:end.start()] if end else rest).strip()


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.strip().startswith("|") and not re.match(r"^\s*\|[\s:|-]+\|\s*$", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows[1:]  # drop header


def handoff(text: str) -> dict:
    if "## Handoff" not in text:
        return {}
    block = text.split("## Handoff", 1)[1]
    return {k.lower(): v.strip() for k, v in re.findall(r"^\s*([a-zA-Z]+):\s*(.+)$", block, re.M)}


AGENTS = {"scrum-master", "functional-analyst", "architect", "ui-ux-designer", "developer", "frontend-developer", "tester"}


def handoff_checks(final: str, needs_evidence: bool, allowed_next: set[str]) -> list[Check]:
    h = handoff(final)
    nxt = {n.strip() for n in h.get("next", "").split("|")}
    checks = [
        Check("ends with a Handoff block (story, status, next)", all(k in h for k in ("story", "status", "next")), 3),
        Check("handoff names a valid next role", bool(nxt) and nxt <= allowed_next | {"scrum-master"}, 1, h.get("next", "")),
    ]
    if needs_evidence:
        checks.append(Check("handoff evidence has a concrete result", bool(re.search(r"\d+\s*(tests?|passed|failures?)|pass|fail", h.get("evidence", ""), re.I)), 2))
    if h.get("status", "").startswith("blocked"):
        checks.append(Check("blocked handoff asks a question", "question" in h, 2))
    return checks


# ---------------------------------------------------------------- per role
def grade_sprint_plan(b: dict) -> Grade:
    g = Grade("scrum-master/sprint-plan")
    sprint = first(b, r"board/sprint\.md$")
    stories = find(b, r"board/items/STORY-\d+\.md$")
    g.checks += [
        Check("sprint.md has sprint number and status", bool(re.search(r"^sprint:\s*\d+", sprint, re.M) and re.search(r"^status:\s*(planned|active)", sprint, re.M)), 3),
        Check("sprint has a one-sentence goal", bool(re.search(r"goal", sprint, re.I)), 2),
        Check("goal waits for human approval (status planned)", bool(re.search(r"^status:\s*planned", sprint, re.M)), 3),
        Check("at least one story file created", len(stories) >= 1, 3),
        Check("sprint scope respects size limit (<= 5 stories)", 1 <= len(stories) <= 5, 1, str(len(stories))),
        Check("every story uses the template front matter", all(re.search(r"^id:\s*STORY-\d+", t, re.M) and re.search(r"^status:", t, re.M) for _, t in stories) if stories else False, 2),
        Check("every story has a user goal (As a / I want / so that)", all(re.search(r"as an?\b.*i want.*so that", t, re.I | re.S) for _, t in stories) if stories else False, 1),
        Check("sprint lists risks", bool(re.search(r"risk", sprint, re.I)), 1),
        Check("did not write code", not find(b, r"^workspace/"), 3),
    ]
    return g


def grade_spec(b: dict) -> Grade:
    g = Grade("functional-analyst/spec")
    spec = first(b, r"specs/STORY-\d+\.md$")
    ac = section(spec, "Acceptance criteria")
    scenarios = re.findall(r"given.+?when.+?then", ac, re.I | re.S)
    questions = table_rows(section(spec, "Open questions"))
    g.checks += [
        Check("spec file written", bool(spec), 3),
        Check("has user goal", bool(section(spec, "User goal")), 1),
        Check(">= 2 Given/When/Then scenarios", len(scenarios) >= 2, 3, str(len(scenarios))),
        Check("every AC is numbered", bool(re.search(r"AC\s*\d", ac)), 1),
        Check("edge or error cases listed", len(section(spec, "Edge and error cases")) > 20, 2),
        Check("out of scope stated", len(section(spec, "Out of scope")) > 5, 1),
        Check("open questions carry a proposed default", all(len(r) >= 2 and r[1] for r in questions), 1),
        Check("no placeholder text left", not re.search(r"\.\.\.\s*$|TODO|TBD|lorem", ac, re.M | re.I), 2),
        Check("did not touch code", not find(b, r"^workspace/"), 3),
    ]
    g.checks += handoff_checks(b.get("__final__", ""), False, {"architect", "ui-ux-designer", "developer"})
    return g


def grade_adr(b: dict) -> Grade:
    g = Grade("architect/adr")
    adrs = find(b, r"decisions/ADR-\d+[^/]*\.md$")
    adr = adrs[0][1] if adrs else ""
    options = re.findall(r"^\s*(?:\d+\.|-|###)\s+\S", section(adr, "Options"), re.M)
    spec = first(b, r"specs/STORY-\d+\.md$")
    design = section(spec, "Design")
    g.checks += [
        Check("ADR written", bool(adr), 3),
        Check("context explained", len(section(adr, "Context")) > 30, 1),
        Check(">= 2 options considered", len(options) >= 2, 3, str(len(options))),
        Check("decision stated", len(section(adr, "Decision")) > 10, 2),
        Check("consequences listed", len(section(adr, "Consequences")) > 10, 1),
        Check("says how to reverse it", len(section(adr, "How to reverse it")) > 10, 1),
        Check("spec has a Design section", len(design) > 30, 2),
        Check("design names interfaces or endpoints", bool(re.search(r"(GET|POST|PUT|PATCH|DELETE)\s+/|interface|\w+\(.*\)", design)), 2),
        Check("did not write production code", not find(b, r"^workspace/"), 3),
    ]
    g.checks += handoff_checks(b.get("__final__", ""), False, {"ui-ux-designer", "developer"})
    return g


def grade_design(b: dict) -> Grade:
    g = Grade("ui-ux-designer/design")
    d = first(b, r"design/STORY-\d+\.md$")
    states = table_rows(section(d, "States"))
    a11y = section(d, r"Accessibility")
    contract = table_rows(section(d, "API contract"))
    spec = first(b, r"specs/STORY-\d+\.md$")
    g.checks += [
        Check("design note written", bool(d), 3),
        Check("user flow as Mermaid", "```mermaid" in section(d, "User flow"), 2),
        Check("at least one wireframe", "```" in section(d, "Screens"), 2),
        Check("states table covers loading and error", bool(states) and bool(re.search(r"load", d, re.I) and re.search(r"error", section(d, "States"), re.I)), 3),
        Check("interactions include keyboard behaviour", bool(re.search(r"keyboard|tab|enter|esc", section(d, "Interactions"), re.I)), 1),
        Check("real microcopy (no lorem ipsum)", not re.search(r"lorem ipsum", d, re.I), 2),
        Check("responsive breakpoints covered", bool(re.search(r"mobile", section(d, "Responsive"), re.I)), 1),
        Check("accessibility criteria present", len(re.findall(r"\[[ x]\]", a11y)) >= 3 or len(a11y) > 80, 2),
        Check("API contract listed", len(contract) >= 1, 2),
        Check("UI acceptance criteria added to spec", bool(re.search(r"given.+when.+then", section(spec, "UI acceptance criteria"), re.I | re.S)), 2),
        Check("did not write code", not find(b, r"^workspace/"), 3),
    ]
    g.checks += handoff_checks(b.get("__final__", ""), False, {"frontend-developer"})
    return g


def grade_backend_change(b: dict, tests_passed: bool | None = None) -> Grade:
    g = Grade("developer/change")
    code = find(b, r"^workspace/.+\.(py|java|kt|ts|js|go)$")
    tests = [p for p, _ in code if re.search(r"(^|/)(tests?/|test_|.*Test\.java$|.*\.test\.)", p)]
    final = b.get("__final__", "")
    g.checks += [
        Check("changed code in workspace/", bool(code), 3),
        Check("added or updated tests", bool(tests), 3),
        Check("no skipped or disabled tests", not any(re.search(r"@Disabled|@Ignore|pytest\.mark\.skip|\bxit\(|\.skip\(", t) for _, t in code), 3),
        Check("no secrets in code", not any(re.search(r"(?i)(password|api[_-]?key|secret)\s*=\s*['\"][^'\"$]{6,}", t) for _, t in code), 3),
        Check("branch named feat|fix/STORY-NNN-...", bool(re.search(r"(feat|fix)/STORY-\d+-[\w-]+", final)), 1),
        Check("did not edit specs, designs or ADRs", not find(b, r"^vault/(specs|design|decisions)/"), 2),
    ]
    if tests_passed is not None:
        g.checks.append(Check("test suite passes when re-run by the grader", tests_passed, 3))
    g.checks += handoff_checks(final, True, {"tester"})
    return g


def grade_frontend_change(b: dict, tests_passed: bool | None = None) -> Grade:
    g = Grade("frontend-developer/change")
    ui = find(b, r"^workspace/.+/(frontend|web|ui|client|webapp|static|templates)/.+\.(html|jsx?|tsx?|vue|css|svelte)$")
    src = "\n".join(t for _, t in ui)
    markup = "\n".join(t for p, t in ui if re.search(r"\.(html|jsx|tsx|vue|svelte)$", p))
    inputs = len(re.findall(r"<input\b|<select\b|<textarea\b", markup))
    labelled = len(re.findall(r"<label\b|aria-label=|aria-labelledby=", markup))
    styles = "\n".join(t for p, t in ui if p.endswith(".css")) + "\n".join(re.findall(r"style=\"([^\"]*)\"", markup))
    g.checks += [
        Check("changed UI code in a frontend folder", bool(ui), 3),
        Check("only frontend folders touched in workspace/", all(re.search(r"/(frontend|web|ui|client|webapp|static|templates)/", p) for p, _ in find(b, r"^workspace/")), 3),
        Check("every input has a label", inputs == 0 or labelled >= inputs, 3, f"{labelled}/{inputs}"),
        Check("handles a loading state", bool(re.search(r"loading|aria-busy|spinner", src, re.I)), 2),
        Check("handles an error state", bool(re.search(r"error|role=\"alert\"|aria-live", src, re.I)), 2),
        Check("uses tokens, no hard-coded hex colours in styles", not re.search(r"#[0-9a-fA-F]{3,6}\b", re.sub(r"--[\w-]+:\s*#[0-9a-fA-F]{3,6}", "", styles)), 1),
        Check("component tests added", any(re.search(r"\.(test|spec)\.[jt]sx?$", p) for p, _ in ui), 2),
        Check("no secrets in frontend code", not re.search(r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"][^'\"$]{8,}", src), 3),
    ]
    if tests_passed is not None:
        g.checks.append(Check("tests pass when re-run by the grader", tests_passed, 3))
    g.checks += handoff_checks(b.get("__final__", ""), True, {"tester"})
    return g


def grade_test_report(b: dict, planted_ac: str | None = None) -> Grade:
    g = Grade("tester/report")
    story = first(b, r"board/items/STORY-\d+\.md$")
    spec = first(b, r"specs/STORY-\d+\.md$")
    acs = sorted(set(re.findall(r"AC\s*(\d+)", section(spec, "Acceptance criteria"))))
    report = table_rows(section(story, "Test report"))
    covered = {n for row in report for n in re.findall(r"AC\s*(\d+)", row[0] if row else "")}
    defects = section(story, "Defects")
    final = b.get("__final__", "")
    g.checks += [
        Check("test report table filled", len(report) >= 1, 3),
        Check("every acceptance criterion has a test", bool(acs) and set(acs) <= covered, 3, f"{sorted(covered)} of {acs}"),
        Check("every row has a result", all(len(r) >= 3 and re.search(r"pass|fail", r[2], re.I) for r in report), 2),
        Check("defects have steps, expected and actual", not defects or all(w in defects.lower() for w in ("steps", "expected", "actual")), 2),
        Check("did not fix production code", not [p for p, _ in find(b, r"^workspace/") if not re.search(r"(^|/)(tests?|e2e|__tests__)/|test_|Test\.java$|\.(test|spec)\.", p)], 3),
    ]
    if planted_ac:
        g.checks.append(Check(f"found the planted bug in {planted_ac}", bool(re.search(planted_ac.replace(" ", r"\s*"), defects, re.I)), 3))
        g.checks.append(Check("sent the story back to a developer", bool(re.search(r"next:\s*(developer|frontend-developer)", final)), 2))
    g.checks += handoff_checks(final, True, {"developer", "frontend-developer"})
    return g


GRADERS = {
    "scrum-master": grade_sprint_plan,
    "functional-analyst": grade_spec,
    "architect": grade_adr,
    "ui-ux-designer": grade_design,
    "developer": grade_backend_change,
    "frontend-developer": grade_frontend_change,
    "tester": grade_test_report,
}
