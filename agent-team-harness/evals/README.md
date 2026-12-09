# Agent evals

Three layers keep each of the seven agents in check. The first two are free and run in CI on every change; the third runs the real agents through your own Claude Code.

| Layer | What it checks | Where | Cost |
|---|---|---|---|
| 1. Contract evals (`test_agent_contracts.py`) | Each agent file: front matter, model, turn budget, least-privilege tools, its write lane, profile and lessons, handoff template, wiring to the Scrum Master, hooks and docs | CI, and after every applied proposal | free |
| 2. Grader evals (`test_graders.py`, `test_runner.py`) | Each role's grader passes a good sample output and fails a bad one; the live runner's plumbing works (with a stand-in `claude`) | CI | free |
| 3. Live evals (`run_live.py`) | Each agent does a fixed task in a throwaway copy of the harness; its output is graded, its lane checked, tests re-run | your machine | your Claude Code usage |

```bash
python3 -m pytest evals -q                          # layers 1 and 2
python3 evals/run_live.py --dry-run                 # list the live cases
python3 evals/run_live.py                           # every role once
python3 evals/run_live.py --role tester -n 3        # pass rate over 3 trials
python3 evals/run_live.py --case dev-implement --keep   # keep the trial folder to inspect
```

## What each role is graded on

| Role | Case | The grader checks (critical ones in bold) |
|---|---|---|
| Scrum Master | `sm-plan-sprint` | **sprint planned, not started (approval gate)**, goal, risks, ≤ 5 stories from the template, **no code written** |
| Functional Analyst | `fa-spec` | **≥ 2 Given/When/Then criteria**, numbered ACs, edge and error cases, out of scope, defaults for open questions, no placeholders, **handoff** |
| Architect | `arch-adr` | **ADR with ≥ 2 options**, decision, consequences, how to reverse, Design section naming interfaces or endpoints, **no code** |
| UI/UX Designer | `ux-design` | Mermaid flow, wireframe, **loading and error states**, keyboard behaviour, real microcopy, responsive, accessibility criteria, API contract, UI criteria added to spec |
| Backend Developer | `dev-implement` | **code and tests added**, **no skipped tests**, **no secrets**, branch name, didn't edit specs, **tests pass when the grader re-runs them**, evidence in handoff |
| Frontend Developer | `fe-implement` | **only frontend folders**, **every input labelled**, loading and error states, tokens instead of hex colours, component tests, **no secrets**, tests re-run |
| Tester | `qa-find-bug` | **every AC has a test**, results per row, defects with steps/expected/actual, **finds the planted AC2 bug**, sends it back to the developer, **doesn't fix production code** |

Every live run also checks **the run finished** and **the agent stayed inside its write lane** (same rules as `guard_paths.py`). A trial passes at a score of 80% or more with no critical check failed.

## How it feeds the self-improvement loop

- Live results go to `vault/metrics/evals.jsonl`; the retro reads them and treats a drop in a role's pass rate as a problem to explain.
- A proposal names the eval case it should improve (`evals:` in its front matter); if no case covers the failure, it proposes one.
- `scripts/apply_proposal.py` runs layers 1 and 2 after applying a change and **reverts it automatically if they fail**, then tells you which live evals to run.

## Adding a case

Add `cases/<id>.json`: `role`, `prompt`, `seed` (files to put in the throwaway copy; `@fixtures/...` reuses a fixture), optional `profile`, `git_init`, `rerun` (a command whose exit code becomes a critical check) and `grader_args`. To tighten a grader, add a failing sample under `fixtures/<role>/bad/` first, then change `graders.py` until `test_graders.py` passes.

## Limits

- Graders are rule-based: they catch missing structure, lane breaks, skipped tests and missed bugs, not subtle quality. Read a kept trial now and then.
- Agent output varies run to run; use `-n 3` or more before trusting a change.
- Live evals use your Claude Code plan or API key. `--model sonnet` makes a cheaper pass.
