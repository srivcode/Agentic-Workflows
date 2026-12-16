# Agent team harness

A seven-role Scrum team for Claude Code that works on its own inside a sandbox folder:
**PO/Scrum Master, Functional Analyst, Architect, UI/UX Designer, Backend Developer, Frontend Developer, Tester**.
It keeps a second-brain vault, improves itself after every sprint (with your approval), and interviews each new user to learn their style.

Design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · Overview and diagrams: [repo README](../README.md)

## Install (macOS, Linux, or WSL2 on Windows)

```bash
git clone https://github.com/<your-org>/Agentic-Workflows.git
cd Agentic-Workflows/agent-team-harness
./scripts/install.sh ~/agent-teams/my-team     # copies the harness into its own sandbox folder
cd ~/agent-teams/my-team
claude                                          # accept the trust prompt; the interview starts
```

Needs Claude Code, Python 3.10+, git; on Linux/WSL2 also `bubblewrap` and `socat` for the sandbox.
`python3 scripts/doctor.py` checks all of it.

## Use

1. Answer the onboarding interview (about 10 minutes, once).
2. Bring code in: `git clone <your repo> workspace/<name>` from a normal terminal, or let the team start a new project.
3. Give the Scrum Master a goal. Approve the sprint goal it proposes. The team runs.
4. At the end it demos, asks before any push, and runs a retro.
5. Review what the retro proposed:
   ```bash
   python3 scripts/apply_proposal.py --list
   python3 scripts/apply_proposal.py 001
   python3 scripts/apply_proposal.py --lessons sprint-1
   ```

## Layout

```
.claude/
  settings.json        sandbox, permissions, hooks, main agent = scrum-master
  agents/              scrum-master, functional-analyst, architect, ui-ux-designer,
                       developer (backend), frontend-developer, tester
  skills/              onboarding-interview, sprint, retro, propose-improvement, vault-note
  hooks/               9 Python hooks (guards, logging, handoff gate, retro trigger)
CLAUDE.md              team charter, lanes, human gates, definition of done
workspace/             the sandbox: all code lives here
vault/                 second brain (Obsidian-compatible): board, specs, decisions, design, knowledge,
                       learnings, proposals, retros, metrics, profile
scripts/               install.sh, doctor.py, apply_proposal.py (human-only)
evals/                 agent evals: contracts, graders, live runner
tests/                 hook tests: python3 -m pytest tests/ -q
```

## Evals

```bash
python3 -m pytest evals -q            # free checks on every agent (also run in CI)
python3 evals/run_live.py             # run each agent on a fixed task and grade it (uses your Claude Code)
```
See [evals/README.md](evals/README.md).

## Customise

- Network: add registries to `sandbox.network.allowedDomains`.
- Build tools: add allow rules (e.g. `Bash(./gradlew *)`) in `permissions.allow`.
- Models and turn limits: `model:` and `maxTurns:` in each agent file.
- Role lanes: `ROLE_WRITE` and `FRONTEND_DIRS` in `.claude/hooks/guard_paths.py`.
