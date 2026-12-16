# Agentic-Workflows

A reference repository for giving a software project **agentic capabilities** with Claude Code: agent teams that plan, design, build, test and review on their own, inside hard limits, with a CI/CD pipeline that checks everything they produce. Fork it or use it as a template, fill in your own repo and rules, and you have a working setup.

It contains four pieces that work together:

1. **[Agent team harness](agent-team-harness/)**: a seven-role Scrum team (Scrum Master, Analyst, Architect, UI/UX, Backend, Frontend, Tester) that works sprint by sprint **inside a sandbox folder** on your machine. It keeps a second-brain vault, interviews each new user to learn their style, and proposes improvements to itself after every sprint (you approve each one).
2. **[Agent startup org](startup-org/)**: the same core grown into a standing org for one product. A CEO agent and nine teams (Architecture, Infra, Engineering, Analyst, Research, QA, UI/UX, Security, Auditing), each with a manager and its own specialists, work through your product's GitHub issues. You see only `needs-owner` decisions, pull requests to merge and a daily digest.
3. **[SDLC and CI/CD pipeline](docs/SDLC.md)**: GitHub Actions for build, tests, security scans, release and dev → staging → prod promotion. Copy it into your product repo; it checks every pull request the agents open there.
4. **Optional [ArchWay](https://github.com/srivcode/archway) add-on**: an architecture skill the architect agents use, when installed, to keep a validated architecture model, render live maps and map the product's code as it really is (`tools/add-archway.sh`).

None of it calls a paid API: the agents run on your Claude plan through Claude Code, and the Claude jobs in CI stay off unless you turn them on.

## Architecture

How the pieces fit together and connect to your product repo, GitHub and ArchWay. The diagram below is a public view: it shows components and connections only, with no product data, credentials or threat details.

![Live architecture map of Agentic-Workflows](docs/images/architecture-map.png)

```mermaid
flowchart LR
  Owner((Owner))
  subgraph PC[Your computer]
    CC([Claude Code<br/>on your Claude plan])
    subgraph SB[Agent sandbox folder: OS sandbox + guard hooks]
      H{{Agent team harness<br/>7 roles, sprint by sprint}}
      O{{Agent startup org<br/>CEO + 9 teams}}
      G[[Guard-rail core<br/>lanes, gates, secrets]]
      V[(Vault<br/>specs, ADRs, plans, lessons)]
      T>Build and git tools]
      A>ArchWay add-on<br/>optional, read-only]
      GH>GitHub CLI<br/>CEO only]
      W[Product checkout<br/>workspace/]
    end
  end
  subgraph GHB[GitHub]
    PR[(Your product repo<br/>issues in, PRs out)]
    CI[CI/CD pipeline<br/>template from this repo]
    REG[(Container registry)]
    HCI[Harness and org CI<br/>tests + evals]
  end
  subgraph NET[Internet]
    ENV[dev → staging → prod]
    PKG[Package registries]
    AWR[ArchWay releases]
  end
  Owner -->|goals, gates, approvals| CC
  CC --> H & O
  CC -.->|loads charter, profile, lessons| V
  H & O -->|every tool call| G
  G --> V & T & A & GH
  T --> W
  T --> PKG
  W -->|feature branches only| PR
  GH -->|triage, PRs, escalations, digest| PR
  Owner -->|answers, reviews, merges| PR
  PR -->|every PR and push| CI
  CI --> REG
  CI -->|approved promotion| ENV
  Owner -.->|tools/add-archway.sh, verified| AWR
  HCI -.->|tests every change| H & O
```

| What connects | How | Limits |
|---|---|---|
| You → the agents | Claude Code in the installed folder | You approve sprint goals (harness) or only the gates (org) |
| Agents → your product | A git clone in `workspace/`, one feature branch per work item | No push to `main`, no force push, no merge |
| Startup org → GitHub | `gh issue / pr / label / search` on your product repo only | No merges, secrets, releases, settings or raw API |
| Product repo → CI/CD | The workflows in `.github/`, copied into the product repo | Required checks before you merge; environment approvals before prod |
| Architects → ArchWay | `tools/archway/` in the installed folder, if you add it | Read-only for agents; release checksum and provenance verified |

Full view: [interactive live map](docs/architecture/architecture.html) (download and open it in a browser: drill down, play the journeys, simulate a failure) · [architecture document](docs/architecture/ARCHITECTURE.md) · [model](docs/architecture/model.yaml). The map is generated with ArchWay from the model. Every component cites the files it lives in, so the drift check tells you when the repo and the diagram no longer agree. After changing the structure, with ArchWay's scripts at hand (`<archway>` = its `scripts/` folder):

```bash
python3 <archway>/validate_model.py docs/architecture/model.yaml --repo .                       # gate + drift
python3 <archway>/render.py docs/architecture/model.yaml --public --out docs/architecture         # public map + doc
```

| Part | Use it when | You see | Runs on |
|---|---|---|---|
| [agent-team-harness](agent-team-harness/) | You want a team to build something with you sprint by sprint | Sprint goal, demo, retro | Your Claude Code, locally |
| [startup-org](startup-org/) | You want a standing org to work through one product's GitHub issues on its own | `needs-owner` decisions, PRs to merge, a daily digest | Your Claude Code, locally |
| [SDLC pipeline](docs/SDLC.md) | A product repo needs build, security, release and promotion | GitHub checks | GitHub Actions (free on public repos) |

Both agent setups share one core: the OS sandbox, the guard hooks, the vault and the propose-then-approve self-improvement loop. Each installs into its own folder, so the shared files are copied, not imported; `tools/check_shared.py` fails CI if a copy drifts. Architecture review and the list of known gaps: [docs/ARCHITECTURE-REVIEW.md](docs/ARCHITECTURE-REVIEW.md).

## Make it yours

This repo ships with placeholders instead of anyone's names. After you fork it or create a repo from it:

| Placeholder | Where | Replace with |
|---|---|---|
| `<your-org>` | install commands in the READMEs | the GitHub owner of your copy |
| `your-org/your-product`, `your-github-user` | `startup-org/` (org.json, charter, skills, prompts) | nothing by hand: `startup-org/scripts/install.sh <folder> <owner/repo> <user>` fills them into the installed copy |
| `<...>` parts of `startup-org/vault/charter.md` | the org's rules | your mission, jurisdictions and working style (after install) |
| `.github/CODEOWNERS` | code review routing | your user or team, then uncomment |
| `LICENSE` | copyright line | your name or organisation, if you want it there |

Then turn on what you need in your repo settings: Actions, the `ENABLE_CLAUDE` variable for the optional Claude review jobs, and branch protection for `main`.

---

## Install the agent team

**Requirements:** macOS, Linux, or Windows with WSL2 · [Claude Code](https://code.claude.com/docs) · Python 3.10+ · git.
On Linux/WSL2 also `bubblewrap` and `socat` (`sudo apt install bubblewrap socat`) so the OS sandbox can run.

```bash
git clone https://github.com/<your-org>/Agentic-Workflows.git
cd Agentic-Workflows/agent-team-harness
./scripts/install.sh ~/agent-teams/my-team   # copies the harness into its own sandbox folder
cd ~/agent-teams/my-team
python3 scripts/doctor.py                     # checks Claude Code, Python, git and the sandbox
claude                                        # accept the folder trust prompt
```

Or install a packaged release instead of cloning (`harness-latest` tracks main; use a `harness-vX.Y.Z` tag for a stable version):

```bash
gh release download harness-latest -R <your-org>/Agentic-Workflows -p '*.tar.gz*'
sha256sum -c agent-team-harness-*.tar.gz.sha256
tar -xzf agent-team-harness-*.tar.gz
./agent-team-harness-*/scripts/install.sh ~/agent-teams/my-team
```

On first start the **onboarding interview** runs (about 10 minutes, once): who you are, your stack (backend and frontend), code style, process, how much autonomy the team gets, and how it should talk to you. Your answers go to `vault/profile/user-style.md`, which is never committed, so everyone who installs the harness gets their own.

Optional: give the Architect the ArchWay add-on (verified download, unpacked read-only into the team folder):

```bash
./tools/add-archway.sh ~/agent-teams/my-team        # from your clone of this repo; works for a startup-org folder too
```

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
| `startup-org.yml` | org, harness or `tools/` changes | Shared-file drift check, org hook tests, contract evals, install smoke test |
| `harness-deploy.yml` | PR/push touching `agent-team-harness/`, tag `harness-v*.*.*`, manual | Free deploy: test, package a checksummed bundle, publish to GitHub Releases (`harness-latest` from main, `harness-vX.Y.Z` from tags) |
