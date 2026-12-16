# Architecture: agent startup org

## 1. Hierarchy
Three levels, one direction:

| Level | Agent | Can call | Writes | Talks to |
|---|---|---|---|---|
| Founder | The owner | | GitHub issues, PR merges, `org.json`, charter, lessons | the CEO |
| CEO | `ceo` (main session, opus) | the 9 managers | `vault/board`, `vault/escalations`, `vault/digests`, `vault/retros`, `vault/proposals` | the owner and GitHub |
| Manager | `<team>-manager` (sonnet) | its own specialists | `vault/board`, its team folder, `vault/escalations` | the CEO |
| Specialist | 19 roles | nobody | its lane from `org.json` | its manager |

Claude Code runs the managers as subagents and lets them start their own subagents because `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=2` is set in `.claude/settings.json` (nested subagents are off by default since Claude Code 2.1.217). Each manager's `tools: Agent(...)` list names only its team, and `guard_wip.py` checks the same thing on every Agent call.

## 2. A work item's path

```mermaid
sequenceDiagram
  participant H as the owner
  participant G as GitHub
  participant C as CEO
  participant M as Manager
  participant S as Specialist
  H->>G: open issue
  C->>G: triage: label team:x, comment WI-NNN
  C->>M: WI-NNN, what done means
  M->>S: step with files to read
  S-->>M: ## Handoff (item, status, next, evidence)
  M-->>C: ## Handoff (+ escalate, needs)
  alt needs another team
    C->>C: new linked item, route to next manager
  else escalate
    C->>G: issue labelled needs-owner
    H->>G: comment with decision
  else done and QA passed
    C->>G: push branch, open PR
    H->>G: merge
  end
  C->>G: daily digest issue (pinned)
```

Typical feature: Analyst (spec) -> UI/UX (if it has a UI) -> Engineering -> QA -> Security (if auth, payments, agent tool permissions or customer data) -> Architecture (review). Infra, Research and Audit items usually stand alone.

The **Architecture team** sits across all of this. Its `planning-architect` turns any goal bigger than one issue into a plan in `vault/plans/` (target architecture, phases, proposed work items per team, order and dependencies) and keeps `vault/plans/roadmap.md`; the CEO creates items from it. Its `review-architect` reviews every branch and ADR before the CEO opens a pull request (`vault/reviews/WI-NNN.md`, verdict `approve`, `approve with notes` or `changes needed`). Engineering's own `architect` keeps designing each item; the Architecture team checks it fits the plan.

## 3. Gates
Encoded three times, so one miss is not enough:
1. **Charter and prompts**: `vault/charter.md`, `CLAUDE.md` and every agent's rules list what waits for the owner.
2. **Permissions** (`settings.json`): deny `gh pr merge`, `gh secret`, `gh release`, `gh repo`, `gh api`, `docker push`, pushes to `main`, edits to `org.json` and the charter; deny network to `api.anthropic.com` and `api.mollie.com`.
3. **Hooks**: `guard_bash.py` refuses merges, pushes to the default branch (also through `git -C`), setting API or payment keys, non-local databases, deploy and cloud tools, and any `gh` use by a role other than the CEO. `guard_paths.py` keeps each role in its write lane from `org.json`.

The OS sandbox (bubblewrap or Seatbelt) is under all of this, as in the harness: writes only inside the org folder, network only to package registries, GitHub and Docker Hub.

## 4. Limits that keep it cheap
- At most 3 active teams (`guard_wip.py` counts items with `status: in-progress` per team). The Architecture team is exempt: its plans and reviews are short and gate every PR.
- `maxTurns` on every subagent (30 to 60).
- A failure gets 2 attempts, then it is an escalation, not a loop.
- Opus only where judgement matters (CEO, the three architects, AppSec, compliance).

## 5. Memory and learning
The vault is shared memory. `log_activity.py` writes one line per tool call to `vault/logs/`, `capture_failure.py` puts failures in the learning inbox, the process auditor checks the org kept its rules, and the CEO's `retro` skill turns all of it into at most 3 lessons and 3 proposals. The owner applies them with `scripts/apply_proposal.py`, which reruns the contract checks and reverts a change that breaks them.

## 6. Tests
- `tests/test_hooks.py`: every lane, gate, the 3-team limit, delegation rules, the handoff gate, the digest reminder.
- `evals/test_org_contracts.py`: agent files match `org.json` (one file per role, delegation lists, tools, handoff targets), settings wire every hook and keep the sandbox strict, the charter keeps the owner's gates.
Both are free and run in CI (`.github/workflows/startup-org.yml`). Live behaviour is checked on the owner's machine, by running the first issues.

## 7. Known limits
- Nested subagents depend on the Claude Code version on the machine (and Anthropic can change the default). `scripts/doctor.py` checks the version; `limits.nesting: false` in `org.json` is the fallback.
- Hooks are a second wall, not the first; the OS sandbox and permissions do the real holding.
- `gh` reads its login from `~/.config/gh` or the system keychain; if it fails inside the sandbox, see the Claude Code sandbox docs on `excludedCommands`.
