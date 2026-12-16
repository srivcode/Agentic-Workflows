# Agent startup org

A small company of Claude Code agents that works on one product: any GitHub repo you point it at (`your-org/your-product` below stands for it; the installer fills in your real repo). A **CEO** agent runs the main session, nine **teams** each have a **manager** that delegates to its own specialists, and **you sit at the top**: you only see decisions that need you and one short digest a day.

It is built from the [agent team harness](../agent-team-harness/) (same sandbox, hooks, vault and self-improvement loop) with a management layer added.

```mermaid
flowchart TB
  H((Owner)) <-->|needs-owner issues, daily digest, PR merges| CEO[CEO<br/>main session]
  GH[(GitHub issues<br/>your-product)] -->|triage| CEO
  CEO --> XM[Architecture manager]
  CEO --> IM[Infra manager]
  CEO --> EM[Engineering manager]
  CEO --> AM[Analyst manager]
  CEO --> RM[Research manager]
  CEO --> QM[QA manager]
  CEO --> DM[UI/UX manager]
  CEO --> SM[Security manager]
  CEO --> AU[Audit manager]
  XM --> X1[planning-architect] & X2[review-architect]
  IM --> I1[build-engineer] & I2[platform-engineer]
  EM --> E1[architect] & E2[backend-developer] & E3[frontend-developer]
  AM --> A1[business-analyst] & A2[data-analyst]
  RM --> R1[market-researcher] & R2[tech-researcher]
  QM --> Q1[test-engineer] & Q2[e2e-tester]
  DM --> D1[ux-designer] & D2[ui-designer]
  SM --> S1[appsec-engineer] & S2[supply-chain-analyst]
  AU --> U1[compliance-auditor] & U2[process-auditor]
```

## What you see, and nothing else
| You get | When |
|---|---|
| An issue labelled `needs-owner` with options and a recommendation | A merge, payments or any spend, customer data, secrets or deploys, a product-direction choice, a high or critical security or compliance finding, or a failure the team could not fix in 2 tries |
| A pull request on your-product | Work passed QA, an architecture review, and Security when it touches auth, payments, agent tool permissions or customer data. You merge; agents never do |
| A plan and roadmap in `vault/plans/` | The Architecture team plans any goal bigger than one issue, and once a week |
| A pinned `digest` issue and `vault/digests/YYYY-MM-DD.md` | Once a day the org worked. Five lines: needs you, ready to merge, done, in progress, spend |

The rules live in [vault/charter.md](vault/charter.md), which no agent can edit. It ships as a template with safe default gates; fill in the mission and the `<...>` parts before the first run.

## Install

**Needs:** macOS, Linux or WSL2 · [Claude Code](https://code.claude.com/docs) 2.1.217 or later (nested subagents) · your product's toolchain (the defaults assume a Java 21 product) · Python 3.10+ · git · [GitHub CLI](https://cli.github.com) logged in (`gh auth login`). On Linux/WSL2 also `bubblewrap` and `socat`. Docker is optional (for the Infra team).

```bash
git clone https://github.com/<your-org>/Agentic-Workflows.git
cd Agentic-Workflows/startup-org
./scripts/install.sh ~/agent-orgs/my-product <owner>/<product-repo> <your-github-user>   # copies the org, fills in your repo, clones it into workspace/
cd ~/agent-orgs/my-product
$EDITOR vault/charter.md                          # fill in the mission and the <...> parts
python3 scripts/doctor.py                          # checks Claude Code, JDK, gh login, the product checkout
claude                                             # accept the folder trust prompt
```

Optional: `../tools/add-archway.sh ~/agent-orgs/my-product` adds the ArchWay architecture add-on. The planning architect then writes target architectures as models, the engineering architect keeps the product's model next to its ADRs, and the review architect validates it and maps each structural branch as it really is.

## Use it
1. Open issues on your product repo for what you want (or just tell the CEO).
2. In Claude Code say **"triage and go"**. The CEO labels each issue `team:<id>`, asks the Architecture team for a plan when the work spans more than one issue, makes work items, and starts at most 3 teams.
3. Walk away. Check GitHub for `needs-owner` issues, PRs to merge, and the pinned digest.
4. Answer a decision by commenting on its issue. At the start of the next session the CEO reads your answer, closes the issue and carries on. Unanswered decisions stay on line 1 of the digest; you never get a second issue for the same one.
5. Every so often the CEO runs a retro and proposes lessons or org changes. Review them:
   ```bash
   python3 scripts/apply_proposal.py --list
   python3 scripts/apply_proposal.py 001                 # shows the diff, asks y/n, commits
   python3 scripts/apply_proposal.py --lessons retro-2026-12-20
   ```

## Cost
Runs on your Claude plan through Claude Code, so the org itself costs nothing extra. CI is free. The sandbox has no route to `api.anthropic.com` or the common payment APIs (Mollie, Stripe, Adyen, PayPal), and the hooks refuse commands that set `ANTHROPIC_API_KEY` or a payment provider's secret key, so the product's own agents and payments cannot spend money. Any cost at all becomes a `needs-owner` decision, tracked in `vault/escalations/spend.md` against the 5 EUR budget.

Usage limits are the real constraint: 25 agents can burn through a plan quickly, so only teams with work start, and never more than 3 at once (`limits.max_active_teams` in `org.json`). The Architecture team's plans and reviews are exempt (`limits.exempt_from_limit`), so a review never holds up a PR. Managers and most specialists use `sonnet`; the CEO, the three architects, the AppSec engineer and the compliance auditor use `opus`.

## Change the org
Everything structural is in [org.json](org.json): teams, managers, members, write lanes, limits. Hooks and tests read it. To add a specialist, run `python3 scripts/new_role.py <team> <name> --writes vault/<folder>`, fill in the agent file, and run the tests: the contract checks list every place that still needs the new role. Agents can only propose such changes; you apply them.

If Claude Code on your machine refuses nested subagents, set `"nesting": false` under `limits` in `org.json`. Managers then return a plan and the CEO calls the specialists itself.

## Layout
```
startup-org/
  CLAUDE.md               org chart, gates, definition of done (every agent reads it)
  org.json                teams, managers, specialists, lanes, limits
  .claude/agents/         ceo + 9 managers + 19 specialists
  .claude/skills/         triage, run-org, escalate, digest, retro, propose-improvement
  .claude/hooks/          guard_paths, guard_bash, guard_wip, guard_secrets, handoff_gate, session_start, session_wrap, log_activity, capture_failure
  vault/charter.md        your rules (read-only for agents)
  vault/board/items/      work items (WI-NNN.md)
  vault/escalations/      decisions for you, and the spend log
  vault/digests/          daily digests
  vault/plans/            org plans and the roadmap (Architecture team)
  vault/reviews/          architecture reviews of branches and ADRs
  vault/<team folders>/   specs, decisions, design, research, analysis, qa, security, audit, infra
  workspace/your-product/  the product (its own git repo)
  scripts/                install, doctor, apply_proposal, new_role
  tests/ evals/           hook tests and contract checks (free, run in CI)
```

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
