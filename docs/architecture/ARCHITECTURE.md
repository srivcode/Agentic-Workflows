# Agentic-Workflows — Architecture (HLA)

| Version | Mode | Level | Status | Owners | Date |
|---|---|---|---|---|---|
| 1.0.0 | as-is | hla | accepted | maintainers |  |

> Generated from the architecture model by ArchWay. Edit the model, not the diagrams.

## 1. Context

**Problem.** Agent teams that write code need hard limits (filesystem, network, spend, merges) and a way to get better without silently changing themselves.

**Goals**

- An agent team or org runs a sprint or a GitHub issue end to end with no human step except the gates
- No agent action can merge, deploy, spend money or touch secrets
- Every change to the agents themselves is a reviewed, revertible commit

**Non-goals**

- Hosting the agents in the cloud
- Calling a paid model API from CI by default

**Constraints**

- Runs on the owner's Claude plan through Claude Code
- Python standard library only in hooks
- macOS, Linux or WSL2

**Assumptions**

- The product lives in its own GitHub repo
- One owner answers the gates

## 2. Quality attributes

| Id | Rank | Attribute | Target | Measure |
|---|---|---|---|---|
| QA-1 | 1 | security | 0 agent writes outside the sandbox folder or the role's lane | guard hook tests (tests/test_hooks.py) in CI on every change |
| QA-2 | 2 | cost | 0 EUR beyond the Claude plan without an approved escalation | spend ledger vault/escalations/spend.md, process auditor weekly |
| QA-3 | 3 | maintainability | 100% of shared core files identical in both setups | tools/check_shared.py in CI |
| QA-4 | 4 | correctness | every agent passes its contract and grader evals | evals/ in CI; live evals on the owner's machine |

## 3. System context (C4 level 1)

```mermaid
flowchart LR
SYS[["Agentic-Workflows"]]
n_owner(["Owner<br/><small>person</small>"])
n_claude_code(["Claude Code"])
n_product_repo["Your product repo"]
n_environments["Product environments"]
n_package_registries["Package registries"]
n_archway_releases["ArchWay releases"]
n_owner --> n_claude_code
n_claude_code --> SYS
SYS --> n_product_repo
n_owner --> n_product_repo
n_product_repo --> SYS
SYS --> n_environments
SYS --> n_package_registries
n_owner --> n_archway_releases
classDef new fill:#e6f4ea,stroke:#1e8e3e,stroke-width:2px
classDef changed fill:#fef7e0,stroke:#f29900,stroke-width:2px
classDef removed fill:#fce8e6,stroke:#d93025,stroke-dasharray:5 3
classDef existing fill:#f1f3f4,stroke:#5f6368
classDef unverified fill:#ffffff,stroke:#9aa0a6,stroke-dasharray:2 2
classDef actor fill:#e8f0fe,stroke:#1a73e8
classDef external fill:#f3e8fd,stroke:#8430ce
class n_owner actor
class n_claude_code existing
class n_product_repo external
class n_environments external
class n_package_registries external
class n_archway_releases external
style SYS fill:#1a73e8,color:#fff,stroke:#174ea6
```

## 4. Containers by trust zone (C4 level 2)

Legend: green = new, amber = changed, red dashed = removed, grey = existing. Dotted arrows are asynchronous.

```mermaid
flowchart LR
subgraph n_zone_internet["Public internet · trust 0"]
  n_archway_releases["ArchWay releases<br/><small>GitHub Releases of the ArchWay repo: archway.skill, SHA256SUMS, provenance attestation</small>"]
  n_environments["Product environments<br/><small>dev, staging, prod (your hosting)</small>"]
  n_package_registries["Package registries<br/><small>Maven Central, PyPI, npm (the only network the sandbox allows)</small>"]
end
subgraph n_zone_github["GitHub · trust 1"]
  n_harness_ci["Harness and org CI<br/><small>GitHub Actions: hook tests, contract and grader evals, shared-file drift check, install smoke tests</small>"]
  n_product_repo["Your product repo<br/><small>GitHub repository: issues in, pull requests out</small>"]
  n_registry[("Container registry<br/><small>GHCR</small>")]
  n_sdlc_pipeline["CI/CD pipeline (template)<br/><small>GitHub Actions: ci, security (CodeQL, gitleaks, Trivy), release, cd, rollback</small>"]
end
subgraph n_zone_sandbox["Agent sandbox folder (OS sandbox + guard hooks) · trust 2"]
  n_archway>"ArchWay add-on (optional)<br/><small>ArchWay skill, unpacked read-only in tools/archway/ by tools/add-archway.sh</small>"]
  n_github_cli>"GitHub CLI (CEO only)<br/><small>gh issue / pr / label / search; merge, secrets, releases and raw API are blocked</small>"]
  n_guard_hooks[["Guard-rail core<br/><small>OS sandbox + Python hooks: guard_paths, guard_bash, guard_secrets, handoff_gate, guard_wip</small>"]]
  n_harness{{"Agent team harness<br/><small>7 Claude Code subagents: Scrum Master, Analyst, Architect, UI/UX, Backend, Frontend, Tester</small>"}}
  n_product_checkout["Product checkout<br/><small>Your product's git clone in workspace/ (its own repo)</small>"]
  n_startup_org{{"Agent startup org<br/><small>CEO + 9 manager subagents, each with 2-3 specialists (26 agents)</small>"}}
  n_vault[("Vault (second brain)<br/><small>Obsidian-compatible Markdown, versioned with git in the installed folder</small>")]
  n_workspace_tools>"Build and git tools<br/><small>git, Maven/Gradle, pytest, Playwright inside the sandbox</small>"]
end
subgraph n_zone_workstation["Owner's computer · trust 3"]
  n_claude_code(["Claude Code<br/><small>Claude Code CLI on the owner's Claude plan (no API key)</small>"])
  n_owner(["Owner<br/><small>person</small>"])
end
n_owner -->|"F-01 terminal"| n_claude_code
n_claude_code -->|"F-02 subagent calls"| n_harness
n_claude_code -->|"F-03 subagent calls"| n_startup_org
n_startup_org -->|"F-04 PreToolUse / SubagentStop hooks"| n_guard_hooks
n_harness -->|"F-05 PreToolUse / SubagentStop hooks"| n_guard_hooks
n_guard_hooks -->|"F-06 file I/O"| n_vault
n_guard_hooks -->|"F-07 sandboxed shell"| n_workspace_tools
n_workspace_tools -->|"F-08 git / build"| n_product_checkout
n_guard_hooks -->|"F-09 sandboxed shell"| n_archway
n_guard_hooks -->|"F-10 sandboxed shell"| n_github_cli
n_github_cli -->|"F-11 HTTPS"| n_product_repo
n_product_checkout -->|"F-12 git over HTTPS"| n_product_repo
n_owner -->|"F-13 HTTPS"| n_product_repo
n_product_repo -->|"F-14 GitHub events"| n_sdlc_pipeline
n_sdlc_pipeline -->|"F-15 HTTPS"| n_registry
n_sdlc_pipeline -->|"F-16 HTTPS"| n_environments
n_workspace_tools -->|"F-17 HTTPS"| n_package_registries
n_owner -->|"F-18 HTTPS"| n_archway_releases
n_harness_ci -->|"F-20 tests + evals on every change"| n_harness
n_harness_ci -->|"F-21 tests + evals on every change"| n_startup_org
n_claude_code -->|"F-19 @imports in CLAUDE.md"| n_vault
classDef new fill:#e6f4ea,stroke:#1e8e3e,stroke-width:2px
classDef changed fill:#fef7e0,stroke:#f29900,stroke-width:2px
classDef removed fill:#fce8e6,stroke:#d93025,stroke-dasharray:5 3
classDef existing fill:#f1f3f4,stroke:#5f6368
classDef unverified fill:#ffffff,stroke:#9aa0a6,stroke-dasharray:2 2
classDef actor fill:#e8f0fe,stroke:#1a73e8
classDef external fill:#f3e8fd,stroke:#8430ce
class n_harness_ci existing
class n_workspace_tools existing
class n_environments external
class n_startup_org existing
class n_sdlc_pipeline existing
class n_owner actor
class n_package_registries external
class n_registry existing
class n_archway_releases external
class n_vault existing
class n_product_repo external
class n_github_cli existing
class n_archway existing
class n_guard_hooks existing
class n_product_checkout existing
class n_harness existing
class n_claude_code existing
```

| Id | Name | Layer | Kind | Tech | Zone | Owner | Responsibility | Status |
|---|---|---|---|---|---|---|---|---|
| claude-code | Claude Code | agent | llm | Claude Code CLI on the owner's Claude plan (no API key) | workstation | owner | Runs the main agent and its subagents; enforces settings.json permissions |  |
| harness | Agent team harness | agent | agent | 7 Claude Code subagents: Scrum Master, Analyst, Architect, UI/UX, Backend, Frontend, Tester | sandbox | maintainers | Plans and runs sprints on any project; the human approves each sprint goal |  |
| startup-org | Agent startup org | agent | agent | CEO + 9 manager subagents, each with 2-3 specialists (26 agents) | sandbox | maintainers | Works through one product's GitHub issues on its own; only gates reach the owner |  |
| guard-hooks | Guard-rail core | platform | gateway | OS sandbox + Python hooks: guard_paths, guard_bash, guard_secrets, handoff_gate, guard_wip | sandbox | maintainers | Checks every tool call: write lanes, blocked commands, secrets, gates; shared by both setups |  |
| workspace-tools | Build and git tools | agent | tool | git, Maven/Gradle, pytest, Playwright inside the sandbox | sandbox | maintainers | Edit, build and test the product checkout on feature branches |  |
| github-cli | GitHub CLI (CEO only) | agent | tool | gh issue / pr / label / search; merge, secrets, releases and raw API are blocked | sandbox | maintainers | Triage issues, open PRs, raise escalations and the daily digest |  |
| archway | ArchWay add-on (optional) | agent | tool | ArchWay skill, unpacked read-only in tools/archway/ by tools/add-archway.sh | sandbox | maintainers | Architects keep an architecture model, validate it, render live maps and map the product code as-is |  |
| vault | Vault (second brain) | data | datastore | Obsidian-compatible Markdown, versioned with git in the installed folder | sandbox | maintainers | Board, specs, ADRs, plans, reviews, lessons, proposals, logs |  |
| product-checkout | Product checkout | backend | service | Your product's git clone in workspace/ (its own repo) | sandbox | owner | The code the agents change, one feature branch per work item |  |
| product-repo | Your product repo | platform | external | GitHub repository: issues in, pull requests out | github | owner | Work intake (issues), escalations and digests, pull requests the owner merges |  |
| sdlc-pipeline | CI/CD pipeline (template) | platform | ci-cd | GitHub Actions: ci, security (CodeQL, gitleaks, Trivy), release, cd, rollback | github | maintainers | Checks every agent PR in the product repo; builds once, promotes dev -> staging -> prod |  |
| harness-ci | Harness and org CI | platform | ci-cd | GitHub Actions: hook tests, contract and grader evals, shared-file drift check, install smoke tests | github | maintainers | Keeps both agent setups and their shared core tested; packages harness releases |  |
| registry | Container registry | cloud | object-store | GHCR | github | owner | Product images, built once and promoted |  |
| environments | Product environments | cloud | external | dev, staging, prod (your hosting) | internet | owner | Where the product runs; promotion needs environment approvals |  |
| package-registries | Package registries | platform | external | Maven Central, PyPI, npm (the only network the sandbox allows) | internet | maintainers | Dependencies for builds and tests |  |
| archway-releases | ArchWay releases | platform | external | GitHub Releases of the ArchWay repo: archway.skill, SHA256SUMS, provenance attestation | internet | maintainers | Source of the optional architecture add-on |  |

## 5. Layer views

### Agent layer

```mermaid
flowchart LR
subgraph n_zone_internet["Public internet · trust 0"]
  n_package_registries["Package registries<br/><small>Maven Central, PyPI, npm (the only network the sandbox allows)</small>"]
end
subgraph n_zone_github["GitHub · trust 1"]
  n_harness_ci["Harness and org CI<br/><small>GitHub Actions: hook tests, contract and grader evals, shared-file drift check, install smoke tests</small>"]
  n_product_repo["Your product repo<br/><small>GitHub repository: issues in, pull requests out</small>"]
end
subgraph n_zone_sandbox["Agent sandbox folder (OS sandbox + guard hooks) · trust 2"]
  n_archway>"ArchWay add-on (optional)<br/><small>ArchWay skill, unpacked read-only in tools/archway/ by tools/add-archway.sh</small>"]
  n_github_cli>"GitHub CLI (CEO only)<br/><small>gh issue / pr / label / search; merge, secrets, releases and raw API are blocked</small>"]
  n_guard_hooks[["Guard-rail core<br/><small>OS sandbox + Python hooks: guard_paths, guard_bash, guard_secrets, handoff_gate, guard_wip</small>"]]
  n_harness{{"Agent team harness<br/><small>7 Claude Code subagents: Scrum Master, Analyst, Architect, UI/UX, Backend, Frontend, Tester</small>"}}
  n_product_checkout["Product checkout<br/><small>Your product's git clone in workspace/ (its own repo)</small>"]
  n_startup_org{{"Agent startup org<br/><small>CEO + 9 manager subagents, each with 2-3 specialists (26 agents)</small>"}}
  n_vault[("Vault (second brain)<br/><small>Obsidian-compatible Markdown, versioned with git in the installed folder</small>")]
  n_workspace_tools>"Build and git tools<br/><small>git, Maven/Gradle, pytest, Playwright inside the sandbox</small>"]
end
subgraph n_zone_workstation["Owner's computer · trust 3"]
  n_claude_code(["Claude Code<br/><small>Claude Code CLI on the owner's Claude plan (no API key)</small>"])
  n_owner(["Owner<br/><small>person</small>"])
end
n_owner -->|"F-01 terminal"| n_claude_code
n_claude_code -->|"F-02 subagent calls"| n_harness
n_claude_code -->|"F-03 subagent calls"| n_startup_org
n_startup_org -->|"F-04 PreToolUse / SubagentStop hooks"| n_guard_hooks
n_harness -->|"F-05 PreToolUse / SubagentStop hooks"| n_guard_hooks
n_guard_hooks -->|"F-07 sandboxed shell"| n_workspace_tools
n_workspace_tools -->|"F-08 git / build"| n_product_checkout
n_guard_hooks -->|"F-09 sandboxed shell"| n_archway
n_guard_hooks -->|"F-10 sandboxed shell"| n_github_cli
n_github_cli -->|"F-11 HTTPS"| n_product_repo
n_workspace_tools -->|"F-17 HTTPS"| n_package_registries
n_harness_ci -->|"F-20 tests + evals on every change"| n_harness
n_harness_ci -->|"F-21 tests + evals on every change"| n_startup_org
n_claude_code -->|"F-19 @imports in CLAUDE.md"| n_vault
classDef new fill:#e6f4ea,stroke:#1e8e3e,stroke-width:2px
classDef changed fill:#fef7e0,stroke:#f29900,stroke-width:2px
classDef removed fill:#fce8e6,stroke:#d93025,stroke-dasharray:5 3
classDef existing fill:#f1f3f4,stroke:#5f6368
classDef unverified fill:#ffffff,stroke:#9aa0a6,stroke-dasharray:2 2
classDef actor fill:#e8f0fe,stroke:#1a73e8
classDef external fill:#f3e8fd,stroke:#8430ce
class n_harness_ci existing
class n_workspace_tools existing
class n_startup_org existing
class n_owner actor
class n_package_registries external
class n_product_repo external
class n_vault existing
class n_github_cli existing
class n_archway existing
class n_guard_hooks existing
class n_product_checkout existing
class n_harness existing
class n_claude_code existing
```

### Platform layer

```mermaid
flowchart LR
subgraph n_zone_internet["Public internet · trust 0"]
  n_archway_releases["ArchWay releases<br/><small>GitHub Releases of the ArchWay repo: archway.skill, SHA256SUMS, provenance attestation</small>"]
  n_environments["Product environments<br/><small>dev, staging, prod (your hosting)</small>"]
  n_package_registries["Package registries<br/><small>Maven Central, PyPI, npm (the only network the sandbox allows)</small>"]
end
subgraph n_zone_github["GitHub · trust 1"]
  n_harness_ci["Harness and org CI<br/><small>GitHub Actions: hook tests, contract and grader evals, shared-file drift check, install smoke tests</small>"]
  n_product_repo["Your product repo<br/><small>GitHub repository: issues in, pull requests out</small>"]
  n_registry[("Container registry<br/><small>GHCR</small>")]
  n_sdlc_pipeline["CI/CD pipeline (template)<br/><small>GitHub Actions: ci, security (CodeQL, gitleaks, Trivy), release, cd, rollback</small>"]
end
subgraph n_zone_sandbox["Agent sandbox folder (OS sandbox + guard hooks) · trust 2"]
  n_archway>"ArchWay add-on (optional)<br/><small>ArchWay skill, unpacked read-only in tools/archway/ by tools/add-archway.sh</small>"]
  n_github_cli>"GitHub CLI (CEO only)<br/><small>gh issue / pr / label / search; merge, secrets, releases and raw API are blocked</small>"]
  n_guard_hooks[["Guard-rail core<br/><small>OS sandbox + Python hooks: guard_paths, guard_bash, guard_secrets, handoff_gate, guard_wip</small>"]]
  n_harness{{"Agent team harness<br/><small>7 Claude Code subagents: Scrum Master, Analyst, Architect, UI/UX, Backend, Frontend, Tester</small>"}}
  n_product_checkout["Product checkout<br/><small>Your product's git clone in workspace/ (its own repo)</small>"]
  n_startup_org{{"Agent startup org<br/><small>CEO + 9 manager subagents, each with 2-3 specialists (26 agents)</small>"}}
  n_vault[("Vault (second brain)<br/><small>Obsidian-compatible Markdown, versioned with git in the installed folder</small>")]
  n_workspace_tools>"Build and git tools<br/><small>git, Maven/Gradle, pytest, Playwright inside the sandbox</small>"]
end
subgraph n_zone_workstation["Owner's computer · trust 3"]
  n_owner(["Owner<br/><small>person</small>"])
end
n_startup_org -->|"F-04 PreToolUse / SubagentStop hooks"| n_guard_hooks
n_harness -->|"F-05 PreToolUse / SubagentStop hooks"| n_guard_hooks
n_guard_hooks -->|"F-06 file I/O"| n_vault
n_guard_hooks -->|"F-07 sandboxed shell"| n_workspace_tools
n_guard_hooks -->|"F-09 sandboxed shell"| n_archway
n_guard_hooks -->|"F-10 sandboxed shell"| n_github_cli
n_github_cli -->|"F-11 HTTPS"| n_product_repo
n_product_checkout -->|"F-12 git over HTTPS"| n_product_repo
n_owner -->|"F-13 HTTPS"| n_product_repo
n_product_repo -->|"F-14 GitHub events"| n_sdlc_pipeline
n_sdlc_pipeline -->|"F-15 HTTPS"| n_registry
n_sdlc_pipeline -->|"F-16 HTTPS"| n_environments
n_workspace_tools -->|"F-17 HTTPS"| n_package_registries
n_owner -->|"F-18 HTTPS"| n_archway_releases
n_harness_ci -->|"F-20 tests + evals on every change"| n_harness
n_harness_ci -->|"F-21 tests + evals on every change"| n_startup_org
classDef new fill:#e6f4ea,stroke:#1e8e3e,stroke-width:2px
classDef changed fill:#fef7e0,stroke:#f29900,stroke-width:2px
classDef removed fill:#fce8e6,stroke:#d93025,stroke-dasharray:5 3
classDef existing fill:#f1f3f4,stroke:#5f6368
classDef unverified fill:#ffffff,stroke:#9aa0a6,stroke-dasharray:2 2
classDef actor fill:#e8f0fe,stroke:#1a73e8
classDef external fill:#f3e8fd,stroke:#8430ce
class n_harness_ci existing
class n_workspace_tools existing
class n_environments external
class n_startup_org existing
class n_sdlc_pipeline existing
class n_owner actor
class n_package_registries external
class n_registry existing
class n_archway_releases external
class n_product_repo external
class n_vault existing
class n_github_cli existing
class n_archway existing
class n_guard_hooks existing
class n_product_checkout existing
class n_harness existing
```

### Data layer

```mermaid
flowchart LR
subgraph n_zone_sandbox["Agent sandbox folder (OS sandbox + guard hooks) · trust 2"]
  n_guard_hooks[["Guard-rail core<br/><small>OS sandbox + Python hooks: guard_paths, guard_bash, guard_secrets, handoff_gate, guard_wip</small>"]]
  n_vault[("Vault (second brain)<br/><small>Obsidian-compatible Markdown, versioned with git in the installed folder</small>")]
end
subgraph n_zone_workstation["Owner's computer · trust 3"]
  n_claude_code(["Claude Code<br/><small>Claude Code CLI on the owner's Claude plan (no API key)</small>"])
end
n_guard_hooks -->|"F-06 file I/O"| n_vault
n_claude_code -->|"F-19 @imports in CLAUDE.md"| n_vault
classDef new fill:#e6f4ea,stroke:#1e8e3e,stroke-width:2px
classDef changed fill:#fef7e0,stroke:#f29900,stroke-width:2px
classDef removed fill:#fce8e6,stroke:#d93025,stroke-dasharray:5 3
classDef existing fill:#f1f3f4,stroke:#5f6368
classDef unverified fill:#ffffff,stroke:#9aa0a6,stroke-dasharray:2 2
classDef actor fill:#e8f0fe,stroke:#1a73e8
classDef external fill:#f3e8fd,stroke:#8430ce
class n_guard_hooks existing
class n_claude_code existing
class n_vault existing
```

### Backend layer

```mermaid
flowchart LR
subgraph n_zone_github["GitHub · trust 1"]
  n_product_repo["Your product repo<br/><small>GitHub repository: issues in, pull requests out</small>"]
end
subgraph n_zone_sandbox["Agent sandbox folder (OS sandbox + guard hooks) · trust 2"]
  n_product_checkout["Product checkout<br/><small>Your product's git clone in workspace/ (its own repo)</small>"]
  n_workspace_tools>"Build and git tools<br/><small>git, Maven/Gradle, pytest, Playwright inside the sandbox</small>"]
end
n_workspace_tools -->|"F-08 git / build"| n_product_checkout
n_product_checkout -->|"F-12 git over HTTPS"| n_product_repo
classDef new fill:#e6f4ea,stroke:#1e8e3e,stroke-width:2px
classDef changed fill:#fef7e0,stroke:#f29900,stroke-width:2px
classDef removed fill:#fce8e6,stroke:#d93025,stroke-dasharray:5 3
classDef existing fill:#f1f3f4,stroke:#5f6368
classDef unverified fill:#ffffff,stroke:#9aa0a6,stroke-dasharray:2 2
classDef actor fill:#e8f0fe,stroke:#1a73e8
classDef external fill:#f3e8fd,stroke:#8430ce
class n_product_checkout existing
class n_workspace_tools existing
class n_product_repo external
```

### Cloud layer

```mermaid
flowchart LR
subgraph n_zone_internet["Public internet · trust 0"]
  n_environments["Product environments<br/><small>dev, staging, prod (your hosting)</small>"]
end
subgraph n_zone_github["GitHub · trust 1"]
  n_registry[("Container registry<br/><small>GHCR</small>")]
  n_sdlc_pipeline["CI/CD pipeline (template)<br/><small>GitHub Actions: ci, security (CodeQL, gitleaks, Trivy), release, cd, rollback</small>"]
end
n_sdlc_pipeline -->|"F-15 HTTPS"| n_registry
n_sdlc_pipeline -->|"F-16 HTTPS"| n_environments
classDef new fill:#e6f4ea,stroke:#1e8e3e,stroke-width:2px
classDef changed fill:#fef7e0,stroke:#f29900,stroke-width:2px
classDef removed fill:#fce8e6,stroke:#d93025,stroke-dasharray:5 3
classDef existing fill:#f1f3f4,stroke:#5f6368
classDef unverified fill:#ffffff,stroke:#9aa0a6,stroke-dasharray:2 2
classDef actor fill:#e8f0fe,stroke:#1a73e8
classDef external fill:#f3e8fd,stroke:#8430ce
class n_environments external
class n_sdlc_pipeline existing
class n_registry existing
```

## 8. Agent and tool controls

| Id | Kind | Autonomy | Tools | Model | Side effects | Human approval |
|---|---|---|---|---|---|---|
| claude-code | llm |  |  |  |  |  |
| harness | agent | supervised | workspace-tools; archway | Claude (opus for design roles, sonnet for the rest) |  |  |
| startup-org | agent | autonomous | workspace-tools; github-cli; archway | Claude (opus for CEO, architects, AppSec, compliance; sonnet for the rest) |  |  |
| workspace-tools | tool |  |  |  | reversible |  |
| github-cli | tool |  |  |  | reversible |  |
| archway | tool |  |  |  | none |  |

## 9. Flows and trust boundaries

| Id | From → To | Protocol | Mode | Crosses zone | Auth | Encryption | Data | Purpose |
|---|---|---|---|---|---|---|---|---|
| F-01 | owner → claude-code | terminal | sync |  |  |  | internal | Goals, sprint approval, gate answers, proposal approval |
| F-02 | claude-code → harness | subagent calls | sync | yes |  |  | internal | Runs the Scrum team |
| F-03 | claude-code → startup-org | subagent calls | sync | yes |  |  | internal | Runs the CEO, managers and specialists |
| F-04 | startup-org → guard-hooks | PreToolUse / SubagentStop hooks | sync |  |  |  | internal | Every tool call is checked against lanes and gates |
| F-05 | harness → guard-hooks | PreToolUse / SubagentStop hooks | sync |  |  |  | internal | Every tool call is checked against lanes and gates |
| F-06 | guard-hooks → vault | file I/O | sync |  |  |  | internal | Specs, ADRs, plans, reviews, logs, lessons |
| F-07 | guard-hooks → workspace-tools | sandboxed shell | sync |  |  |  | internal | Edit, build and test on feature branches |
| F-08 | workspace-tools → product-checkout | git / build | sync |  |  |  | internal | Code changes in the product clone |
| F-09 | guard-hooks → archway | sandboxed shell | sync |  |  |  | internal | Validate the model, render maps, map the code as-is |
| F-10 | guard-hooks → github-cli | sandboxed shell | sync |  |  |  | internal | Issue, PR and label commands for the product repo only |
| F-11 | github-cli → product-repo | HTTPS | sync | yes |  |  | internal | Triage issues, open PRs, raise needs-owner escalations, pin the digest |
| F-12 | product-checkout → product-repo | git over HTTPS | sync | yes |  |  | internal | Push feature branches (never main, never force) |
| F-13 | owner → product-repo | HTTPS | sync | yes |  |  | internal | Answer escalations, review and merge PRs |
| F-14 | product-repo → sdlc-pipeline | GitHub events | sync |  |  |  | internal | Every PR and push runs build, tests and security scans |
| F-15 | sdlc-pipeline → registry | HTTPS | sync |  |  |  | internal | Push the image once per commit on main |
| F-16 | sdlc-pipeline → environments | HTTPS | sync | yes |  |  | internal | Promote dev -> staging -> prod |
| F-17 | workspace-tools → package-registries | HTTPS | sync | yes |  |  | public | Download dependencies (sandbox network allow-list) |
| F-18 | owner → archway-releases | HTTPS | sync | yes |  |  | public | tools/add-archway.sh installs the add-on |
| F-20 | harness-ci → harness | tests + evals on every change | sync | yes |  |  | public | Hook tests, contract and grader evals, install smoke test, release bundle |
| F-21 | harness-ci → startup-org | tests + evals on every change | sync | yes |  |  | public | Hook tests, contract evals, shared-file drift check, install smoke test |
| F-19 | claude-code → vault | @imports in CLAUDE.md | sync | yes |  |  | internal | Charter, profile and approved lessons load into every session |

## 10. Data stores

| Id | Tech | Classification | Encryption at rest | Backup |
|---|---|---|---|---|
| vault | Obsidian-compatible Markdown, versioned with git in the installed folder | internal | owner's disk encryption | local git history |
| registry | GHCR | internal | provider-managed | images are rebuilt from tagged commits |

## 11. Deployment

- **Environments:** owner workstation; GitHub Actions; dev; staging; prod
- **Topology:** Agents run locally in a sandboxed folder; CI/CD runs on GitHub-hosted runners

## 12. Architecture decisions

### ADR-001: Copy the shared core into each setup; check for drift in CI — _accepted_

**Context.** Both setups install into their own folder and must work alone.

**Options considered:** One package with modes; Shared library imported at runtime; Copied files + drift check

**Decision.** Copy the shared hooks and scripts; tools/check_shared.py fails CI when a copy drifts.

**Consequences**

- Each setup installs alone
- A shared change touches two files

_Drivers:_ QA-3 · _Affects:_ guard-hooks

### ADR-002: Enforce limits outside the model — _accepted_

**Context.** Prompts can be ignored or hijacked.

**Options considered:** Instructions only; Permissions + OS sandbox + hooks

**Decision.** Every limit that matters is a permission rule, a sandbox rule or a hook; prompts only explain them.

**Consequences**

- Limits hold under prompt injection
- New tools need a matching rule

_Drivers:_ QA-1; QA-2 · _Affects:_ guard-hooks; claude-code

### ADR-003: Propose, then the owner applies — _accepted_

**Context.** Agents should improve from retros without changing themselves silently.

**Options considered:** Agents edit their own prompts; Proposals applied by the owner

**Decision.** Retros write proposals; scripts/apply_proposal.py shows the diff, asks, commits, and reverts when evals fail.

**Consequences**

- Every change is reviewable and revertible
- Improvement waits for the owner

_Drivers:_ QA-4 · _Affects:_ harness; startup-org; vault

### ADR-004: ArchWay as an optional, read-only add-on — _accepted_

**Context.** Architects benefit from a validated model and live maps, but the setups must stay standalone.

**Options considered:** Vendor ArchWay into the repo; Optional verified download per install

**Decision.** tools/add-archway.sh installs a verified release read-only into tools/archway/; prompts use it only when present.

**Consequences**

- No dependency for users who skip it
- Version chosen per install

_Drivers:_ QA-1 · _Affects:_ archway

## 13. Threat model

_Omitted from this public version._

### Verification

| Id | Type | Stage | Verifies | Description |
|---|---|---|---|---|
| TEST-01 | unit | ci | QA-1 | Hook tests for both setups (write lanes, bash gates, secrets) |
| TEST-02 | contract | ci | QA-4 | Agent contract and grader evals |
| TEST-03 | static | ci | QA-3 | tools/check_shared.py drift check |
| TEST-04 | audit | weekly | QA-2 | Process auditor checks spend and gates |

## 16. Traceability

Driver → decisions → components → threats on those components → tests.

| Driver | Statement | ADRs | Components | Threats | Tests |  |
|---|---|---|---|---|---|---|
| QA-1 | 0 agent writes outside the sandbox folder or the role's lane | ADR-002; ADR-004 | archway; claude-code; guard-hooks |  | TEST-01 |  |
| QA-2 | 0 EUR beyond the Claude plan without an approved escalation | ADR-002 | claude-code; guard-hooks |  | TEST-04 |  |
| QA-3 | 100% of shared core files identical in both setups | ADR-001 | guard-hooks |  | TEST-03 |  |
| QA-4 | every agent passes its contract and grader evals | ADR-003 | harness; startup-org; vault |  | TEST-02 |  |
