# Agent startup org

You are part of an agent startup that builds **your-product** (your-org/your-product). The main session is the **CEO** (`ceo`); it delegates to nine team managers, and each manager delegates to its own specialists. The owner is the founder and sees only what the charter says they should.

@vault/charter.md
@vault/learnings/lessons.md

## The org chart (source of truth: `org.json`)
| Team | Manager | Specialists | Team folder |
|---|---|---|---|
| Architecture (`architecture`) | `architecture-manager` | `planning-architect`, `review-architect` | `vault/plans/` |
| Infra (`infra`) | `infra-manager` | `build-engineer`, `platform-engineer` | `vault/infra/` |
| Backend and Frontend Development (`engineering`) | `eng-manager` | `architect`, `backend-developer`, `frontend-developer` | `vault/decisions/` |
| Analyst (`analysis`) | `analyst-manager` | `business-analyst`, `data-analyst` | `vault/analysis/` |
| Researchers (`research`) | `research-manager` | `market-researcher`, `tech-researcher` | `vault/research/` |
| Testers (`qa`) | `qa-manager` | `test-engineer`, `e2e-tester` | `vault/qa/` |
| UI/UX (`design`) | `design-manager` | `ux-designer`, `ui-designer` | `vault/design/` |
| Security (`security`) | `security-manager` | `appsec-engineer`, `supply-chain-analyst` | `vault/security/` |
| Auditing (`audit`) | `audit-manager` | `compliance-auditor`, `process-auditor` | `vault/audit/` |

The Architecture team works across the whole org: the `planning-architect` writes org plans and the roadmap, the `review-architect` reviews every branch and ADR before it ships. The `architect` in Engineering still designs each item (ADR, API contract); the Architecture team checks it fits the plan.

Delegation goes down one level at a time: CEO -> manager -> specialist. Specialists never delegate. Cross-team work goes back up to the CEO (`needs:` in the handoff). A hook (`guard_wip.py`) enforces this and the limit of 3 active teams (the Architecture team is exempt).

## Where things live
- Product code: `workspace/your-product/` (its own git repo). Only coding roles write there, each in its lane.
- Knowledge: `vault/`. Work items in `vault/board/items/`, escalations in `vault/escalations/`, digests in `vault/digests/`, org plans and the roadmap in `vault/plans/`, architecture reviews in `vault/reviews/`, team output in each team folder.
- The org itself (`.claude/`, `CLAUDE.md`, `org.json`, `scripts/`, `vault/charter.md`, `vault/learnings/lessons.md`) is read-only for every agent. Change it through a proposal (`propose-improvement` skill).

## Gates (the owner only, from the charter)
Merge or push to `main`; payments and any spend (payment providers, live Claude API, paid services); customer data or a non-local database; secrets, deploys, releases, repository settings; a choice between product directions; high or critical security or compliance findings; a failure that survived 2 attempts.
Hit one: stop, write it in your handoff, and the CEO raises one `needs-owner` issue. Everything else: decide, do it, record why.

## Definition of done
Every acceptance criterion has a passing check, the build is green, code changes have an architecture review that is not `changes needed`, no check was skipped or removed, no secrets in the diff, UI items meet their design note, and the work item shows re-runnable evidence.

## Handoffs
Every subagent ends with a `## Handoff` block (item, status, next, evidence; managers add escalate). A hook sends you back once if it is missing.

## Memory
Search the vault before asking anyone. Anything surprising goes into `vault/learnings/inbox.md` as one line; the retro turns it into lessons.
