# Agentic-Workflows

Three things that work together to ship Java 21 services with AI in the loop:

1. **[Agent team harness](agent-team-harness/)**: a seven-role Scrum team for Claude Code that plans, designs, builds and tests software **on its own inside a sandbox folder** on your machine. It keeps a second-brain vault, improves itself after every sprint (you approve each change), and interviews every new user to learn their style.
2. **SDLC and CI/CD pipeline**: GitHub Actions workflows for build, security, release and environment promotion, with optional Claude review and triage. It is the template a product repo copies; the agents' pull requests are checked by the copy in the product repo.
3. **[Agent startup org](startup-org/)**: the harness grown into a small company for one product, [fell-and-baste](https://github.com/srivcode/fell-and-baste). A CEO agent, nine teams (Architecture, Infra, Engineering, Analyst, Research, QA, UI/UX, Security, Auditing), each with a manager that delegates to its own specialists. Work comes in as GitHub issues; you see only `needs-harshit` decisions and a daily digest. See [startup-org/README.md](startup-org/README.md).

## Repository architecture

```mermaid
flowchart TB
  subgraph Repo[Agentic-Workflows]
    H[agent-team-harness/<br/>7-role Scrum team, any project]
    O[startup-org/<br/>CEO + 9 teams, one product]
    S[tools/shared-files.txt<br/>hooks both ship, kept identical by CI]
    P[.github/ + docs/SDLC.md<br/>CI/CD pipeline template]
  end
  H -. same core .- S
  O -. same core .- S
  You((You)) -->|goal + sprint approval| H
  You -->|GitHub issues, merges, decisions| O
  O -->|branches + PRs| FB[(srivcode/fell-and-baste)]
  H -->|branches + PRs| ANY[(your project repo)]
  FB --> P
  ANY --> P
```

| Part | Use it when | You see | Runs on |
|---|---|---|---|
| [agent-team-harness](agent-team-harness/) | You want a team to build something with you sprint by sprint | Sprint goal, demo, retro | Your Claude Code, locally |
| [startup-org](startup-org/) | You want a standing org to work through one product's GitHub issues on its own | `needs-harshit` decisions, PRs to merge, a daily digest | Your Claude Code, locally |
| [SDLC pipeline](docs/SDLC.md) | A product repo needs build, security, release and promotion | GitHub checks | GitHub Actions (free on public repos) |

Both agent setups share one core: the OS sandbox, the guard hooks, the vault and the propose-then-approve self-improvement loop. Each installs into its own folder, so the shared files are copied, not imported; `tools/check_shared.py` fails CI if a copy drifts. Neither calls a paid API: they run on your Claude plan, and the Claude jobs in CI are off unless you turn them on.

Architecture review and the list of known gaps: [docs/ARCHITECTURE-REVIEW.md](docs/ARCHITECTURE-REVIEW.md).

---

## Install the agent team

**Requirements:** macOS, Linux, or Windows with WSL2 · [Claude Code](https://code.claude.com/docs) · Python 3.10+ · git.
On Linux/WSL2 also `bubblewrap` and `socat` (`sudo apt install bubblewrap socat`) so the OS sandbox can run.

```bash
git clone https://github.com/srivcode/Agentic-Workflows.git
cd Agentic-Workflows/agent-team-harness
./scripts/install.sh ~/agent-teams/my-team   # copies the harness into its own sandbox folder
cd ~/agent-teams/my-team
python3 scripts/doctor.py                     # checks Claude Code, Python, git and the sandbox
claude                                        # accept the folder trust prompt
```

Or install a packaged release instead of cloning (`harness-latest` tracks main; use a `harness-vX.Y.Z` tag for a stable version):

```bash
gh release download harness-latest -R srivcode/Agentic-Workflows -p '*.tar.gz*'
sha256sum -c agent-team-harness-*.tar.gz.sha256
tar -xzf agent-team-harness-*.tar.gz
./agent-team-harness-*/scripts/install.sh ~/agent-teams/my-team
```

On first start the **onboarding interview** runs (about 10 minutes, once): who you are, your stack (backend and frontend), code style, process, how much autonomy the team gets, and how it should talk to you. Your answers go to `vault/profile/user-style.md`, which is never committed, so everyone who installs the harness gets their own.

### Use it
1. Bring code in from a normal terminal (`git clone <repo> ~/agent-teams/my-team/workspace/<name>`), or let the team start a new project.
2. Tell the Scrum Master your goal. It writes a backlog and proposes a sprint goal; you approve it.
3. The team runs the sprint on its own and only stops to ask before a push or merge, a new dependency, a harness change, or anything irreversible.
4. At the end you get a demo with evidence (test results, branches) and a retro.
5. Review what the retro proposed:
   ```bash
   python3 scripts/apply_proposal.py --list
   python3 scripts/apply_proposal.py 001            # shows the diff, asks y/n, commits
   python3 scripts/apply_proposal.py --lessons sprint-1
   ```

---

## Harness architecture

Full design: [agent-team-harness/docs/ARCHITECTURE.md](agent-team-harness/docs/ARCHITECTURE.md).

### The team

```mermaid
flowchart LR
  H((Human)) <-->|goal, gates, demo| SM[PO / Scrum Master<br/>main session]
  SM -->|story| FA[Functional Analyst]
  FA -->|spec + acceptance criteria| AR[Architect]
  AR -->|ADR + API contract| UX[UI/UX Designer]
  AR -->|backend design| BE[Backend Developer]
  UX -->|flows, screens, states, a11y| FE[Frontend Developer]
  BE --> QA[Tester]
  FE --> QA
  QA -->|defects, max 3 rounds| BE
  QA -->|UI defects| FE
  QA -->|test report| SM
```

| Role | Agent file | Does | Writes only to |
|---|---|---|---|
| PO / Scrum Master | `scrum-master` | Backlog, sprint, delegation, demo, retro. Only role that talks to you. | `vault/` |
| Functional Analyst | `functional-analyst` | Spec with Given/When/Then acceptance criteria, edge cases, open questions | `vault/specs/` |
| Architect | `architect` | Structure, data, API contract, ADRs | `vault/decisions/` |
| UI/UX Designer | `ui-ux-designer` | User flows, wireframes, component states, microcopy, design tokens, WCAG 2.2 AA criteria | `vault/design/` |
| Backend Developer | `developer` | Server-side code and unit tests on a story branch | `workspace/` |
| Frontend Developer | `frontend-developer` | Components, pages, styles, API calls, component tests | frontend folders in `workspace/` |
| Tester | `tester` | Verifies every criterion, end-to-end and accessibility tests, files defects | test folders in `workspace/` |

The Architect's API contract lets the backend and frontend developers work in parallel. Steps are skipped when a story doesn't need them (no Architect for small changes, no Designer without a UI). Work passes between roles through story files in `vault/board/items/`, and a hook won't let a role stop without a handoff (story, status, next, evidence).

### Sandbox: four walls

| Wall | How | Stops |
|---|---|---|
| OS sandbox | Claude Code sandbox, fail-closed, no unsandboxed retry; network limited to package registries | Shell commands reading your home folder, writing outside the team folder, calling arbitrary hosts |
| Permissions | Block reads/writes outside the working folder, deny `.claude/`, `CLAUDE.md`, `.env`, keys, `sudo`, `curl`, force-push; bypass mode disabled | File tools leaving the folder; switching the guards off |
| Hooks | `guard_paths`, `guard_bash`, `guard_secrets` | A role writing outside its lane, `../` and symlink escapes, secrets written to disk |
| Process | WIP limit 2, max 3 dev/test rounds, turn limits, human gates | Runaway loops and scope creep |

### Hooks

| Event | Hook | Purpose |
|---|---|---|
| SessionStart | `session_start.py` | Starts the interview on first run; status brief |
| UserPromptSubmit | `onboarding_gate.py` | Keeps onboarding first |
| PreToolUse | `guard_paths.py`, `guard_bash.py`, `guard_secrets.py` | Guardrails |
| PostToolUse / Failure | `log_activity.py`, `capture_failure.py` | Logs and learning inbox |
| SubagentStop | `handoff_gate.py` | No handoff, no stop |
| Stop | `session_wrap.py` | A finished sprint must have a retro |

### Vault (second brain)

Obsidian-compatible Markdown: `board/`, `specs/`, `decisions/`, `design/`, `knowledge/`, `learnings/`, `proposals/`, `retros/`, `metrics/`, `profile/`. `CLAUDE.md` imports your profile and the approved lessons, so every role starts each session with them.

### Self-improvement loop

```mermaid
flowchart LR
  A[Capture<br/>hooks log failures, defects, surprises] --> B[Retro<br/>reads the sprint's evidence]
  B --> C[At most 3 lessons + 3 proposals]
  C --> D{You<br/>apply_proposal.py}
  D -->|accept| E[git commit to lessons or .claude/]
  D -->|reject| B
  E --> F[Measure in next retro's metrics]
  F --> B
```

Agents can propose changes to their own prompts, skills, hooks and rules but cannot apply them. Every applied change is a commit, so `git revert` undoes it.

### Evals

Each of the seven agents is checked at three layers ([details](agent-team-harness/evals/README.md)):

| Layer | Checks | Runs | Cost |
|---|---|---|---|
| Contract evals | Tools, write lane, turn budget, handoff format and wiring of every agent file | CI + after each applied proposal | free |
| Grader evals | Each role's grader passes a good sample and fails a bad one | CI | free |
| Live evals | Each agent does a fixed task in a throwaway copy; output graded, lane checked, tests re-run (e.g. the Tester must find a planted bug) | `python3 evals/run_live.py` on your machine | your Claude Code usage |

A harness change that breaks the contract or grader evals is reverted automatically by `apply_proposal.py`.

### Folder layout

```
agent-team-harness/
  .claude/settings.json   sandbox, permissions, hooks; main agent = scrum-master
  .claude/agents/         7 role definitions
  .claude/skills/         onboarding-interview, sprint, retro, propose-improvement, vault-note
  .claude/hooks/          9 Python hooks (standard library only)
  CLAUDE.md               team charter, lanes, human gates, definition of done
  workspace/              the sandbox: all code lives here
  vault/                  second brain
  evals/                  agent evals: contracts, graders, fixtures, live cases and runner
  scripts/                install.sh, doctor.py, apply_proposal.py
  tests/                  hook tests: python3 -m pytest tests -q
```

---

## SDLC and CI/CD pipeline

This repo holds no application code, so the Maven, Docker and CD jobs skip here; the workflows are the template a product repo copies. See [docs/SDLC.md](docs/SDLC.md) for the lifecycle, branching model, environment promotion and one-time repo setup.

| Workflow | Trigger | Purpose |
|---|---|---|
| `ci.yml` | PR, called by CD | Build, test, coverage, Docker build |
| `security.yml` | PR, main, weekly | CodeQL, dependency review, gitleaks, Trivy |
| `pr-title.yml` | PR | Conventional Commit title check |
| `claude.yml` | PR, issues, `@claude` | AI review, triage, assistant. Off by default because it uses paid API credits: add the `ANTHROPIC_API_KEY` secret and set the repo variable `ENABLE_CLAUDE=true` to turn it on |
| `cd.yml` | push to `main` | Build image once, promote dev -> staging -> prod |
| `release.yml` | tag `v*.*.*` | GitHub release and versioned image tag |
| `rollback.yml` | manual | Re-point an environment at a previous image |
| `stale.yml` | daily | Close inactive issues and PRs |
| `labeler.yml` | PR | Auto-label PRs by changed paths |
| `harness.yml` | called by `harness-deploy.yml` | Hook tests, static agent evals and install smoke test |
| `harness-deploy.yml` | harness changes, `harness-v*` tags | Package the harness and publish it to GitHub Releases |
| `startup-org.yml` | org, harness or `tools/` changes | Shared-file drift check, org hook tests, contract evals, install smoke test |
| `harness-deploy.yml` | PR/push touching `agent-team-harness/`, tag `harness-v*.*.*`, manual | Free deploy: test, package a checksummed bundle, publish to GitHub Releases (`harness-latest` from main, `harness-vX.Y.Z` from tags) |
