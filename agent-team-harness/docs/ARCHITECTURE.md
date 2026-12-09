# Architecture: autonomous agent team harness

A Claude Code harness for a seven-role Scrum team that works on its own inside one folder, learns from every sprint, and adapts to whoever installs it.

## 1. The team

```mermaid
flowchart LR
  H((Human)) <-->|goal, gates, demo| SM[PO / Scrum Master<br/>main thread]
  SM -->|story| FA[Functional Analyst]
  FA -->|spec + AC| AR[Architect]
  FA -->|small change| DEV
  AR -->|ADR + API contract| UX[UI/UX Designer]
  AR -->|backend design| DEV[Backend Developer]
  UX -->|flows, screens, states, a11y| FE[Frontend Developer]
  DEV -->|branch + green build| QA[Tester]
  FE -->|branch + green build| QA
  QA -->|defects, max 3 rounds| DEV
  QA -->|UI defects| FE
  QA -->|test report| SM
```

| Role | Model | Tools | Writes | Output |
|---|---|---|---|---|
| PO / Scrum Master | opus | Agent (only the 4 roles), file tools, Bash, Skill | `vault/` | backlog, sprint, story status, retro |
| Functional Analyst | sonnet | Read, Write, Edit, Glob, Grep | `vault/specs/`, stories | spec with Given/When/Then criteria |
| Architect | opus | file tools, WebFetch | `vault/decisions/`, spec design section | ADRs, interfaces, risks |
| UI/UX Designer | opus | file tools, WebFetch | `vault/design/`, UI criteria in specs | user flow, wireframes, component states, microcopy, tokens, WCAG criteria |
| Backend Developer (`developer`) | sonnet | file tools, Bash | `workspace/` | branch, code, unit tests |
| Frontend Developer | sonnet | file tools, Bash | frontend folders in `workspace/` | components, pages, styles, component tests |
| Tester | sonnet | file tools, Bash | test folders, stories | test report incl. end-to-end and accessibility scan, defects |

- The Scrum Master is the main session (`"agent": "scrum-master"` in settings), so it is the only role that talks to the human.
- Subagents cannot spawn more subagents (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`), so all flow goes through the Scrum Master and is visible on the board.
- The Architect's **API contract** lets the backend and frontend developers work in parallel; the tester starts when both have handed off.
- Work moves through **story files** (`vault/board/items/STORY-NNN.md`), not chat. Each role ends with a `## Handoff` block (story, status, next, evidence) that a hook enforces.

## 2. Autonomy and human gates

The human approves the sprint goal; after that the team runs without asking, except at six gates (CLAUDE.md): push/merge, new dependency, applying a harness change or lesson, irreversible deletes, and real questions about intent. Blocked questions are batched so the human is asked once.

## 3. The sandbox (four walls)

```mermaid
flowchart TB
  subgraph Machine[Your computer]
    subgraph Team[harness folder = the only world the agents see]
      W[workspace/<br/>code, read+write]
      V[vault/<br/>knowledge, read+write by lane]
      C[.claude/ CLAUDE.md scripts/<br/>read-only]
    end
    HOME[~ , other projects, credentials]:::off
  end
  classDef off fill:#eee,stroke:#bbb,color:#999
```

| Wall | Mechanism | Stops |
|---|---|---|
| 1. OS sandbox | `sandbox.enabled`, `failIfUnavailable`, `allowUnsandboxedCommands: false`; Seatbelt on macOS, bubblewrap on Linux/WSL2 | Bash reading `~`, writing outside the folder or to the harness, network except package registries |
| 2. Permissions | `blockReads/WritesOutsideWorkingDirectories`, deny rules for `.claude/**`, `CLAUDE.md`, `.env`, keys, `sudo`, `curl`, force-push; `disableBypassPermissionsMode` | File tools leaving the folder; dangerous commands; switching the guards off |
| 3. Hooks | `guard_paths`, `guard_bash`, `guard_secrets` | Role writing outside its lane (e.g. the frontend developer may only write `frontend/`, `web/`, `ui/`, `client/`, `webapp/`, `static/`, `templates/`), symlink escapes, `../` paths, secrets in files, harness edits via shell |
| 4. Process | WIP limit 2, max 3 dev/test bounces, `maxTurns` per role, human gates | Runaway loops and silent scope creep |

Install puts the harness in its **own folder** (`scripts/install.sh ~/agent-teams/my-team`), so the working directory, and therefore the sandbox, is that folder and nothing else. Native Windows cannot sandbox Bash, so the installer requires WSL2.

## 4. Hooks

| Event | Hook | Purpose |
|---|---|---|
| SessionStart | `session_start.py` | First-run detection (starts the interview); status brief: board, inbox size, open proposals |
| UserPromptSubmit | `onboarding_gate.py` | Keeps steering back to the interview until the profile exists |
| PreToolUse (file tools) | `guard_paths.py` | Sandbox + per-role write lanes |
| PreToolUse (Bash) | `guard_bash.py` | Escapes, destructive git, network tools, env dumps, harness writes |
| PreToolUse (Write/Edit) | `guard_secrets.py` | Keys and tokens never reach disk |
| PostToolUse | `log_activity.py` | One JSONL line per tool call in `vault/logs/` |
| PostToolUseFailure | `capture_failure.py` | Failed calls go to the learning inbox |
| SubagentStop | `handoff_gate.py` | No handoff block, no stop (sent back once) |
| Stop | `session_wrap.py` | A completed sprint without a retro gets one |

All hooks are standard-library Python, tested in `tests/test_hooks.py`.

## 5. The vault (second brain)

Obsidian-compatible Markdown in `vault/`: board, specs, ADRs, UI designs and design tokens, knowledge notes, learnings, proposals, retros, metrics, logs. `CLAUDE.md` imports the profile and the curated lessons, so every role and every session starts with them. The `vault-note` skill keeps notes atomic and linked.

## 6. Self-improvement loop

```mermaid
flowchart LR
  A[Capture<br/>hooks + roles write inbox, logs, defects] --> B[Reflect<br/>retro skill reads sprint evidence]
  B --> C[Distil<br/>max 3 lessons, max 3 proposals]
  C --> D{Human<br/>apply_proposal.py}
  D -->|accept| E[Apply<br/>git commit to lessons.md or .claude/]
  D -->|reject| B
  E --> F[Measure<br/>metrics row next retro]
  F --> B
```

- Agents can **propose** changes to their own prompts, skills, hooks and rules but cannot **apply** them: `.claude/` and `lessons.md` are read-only to every wall above. `scripts/apply_proposal.py` shows the diff, flags anything touching the sandbox or permissions, and commits on yes, so `git revert` undoes any change.
- Every lesson names its evidence; the next retro compares metrics and drops lessons that did not help.

## 7. Onboarding interview

The profile `vault/profile/user-style.md` is git-ignored, so **every person who installs the harness is interviewed** on first start. Six short rounds (about 10 minutes): who you are, stack (including frontend framework, design system and accessibility target), code style, process, autonomy, communication. The answers become rules all roles follow ("Use JUnit 5 with AssertJ", "explain Python idioms compared with Java"). Say "interview me again" to update it.

## 8. Evals

Every agent is checked at three layers (details in [evals/README.md](../evals/README.md)):

1. **Contract evals** (free, CI): each agent file's tools, lane, turn budget, handoff template and wiring.
2. **Grader evals** (free, CI): a rule-based grader per role must pass a good sample output and fail a bad one.
3. **Live evals** (local, your Claude Code): each agent does a fixed task in a throwaway copy of the harness. The run is graded, its write lane checked and its tests re-run, e.g. the Tester must find a planted bug without fixing it.

Live results land in `vault/metrics/evals.jsonl` for the retro. `apply_proposal.py` reverts any harness change that breaks layers 1 and 2.

## 9. Choices and limits

- **Model split**: opus for the Scrum Master, Architect and UI/UX Designer (judgement), sonnet for the high-volume roles. Change `model:` per agent.
- **Hooks are a second wall, not the first.** A Bash pattern can be dodged; the OS sandbox is what really holds. Keep `failIfUnavailable: true`.
- **Project settings need folder trust.** Claude Code ignores the allow list, `defaultMode` and parts of the sandbox config until you accept the trust prompt for the folder.
- Build caches (`~/.m2`, `~/.gradle`, `~/.cache/pip`, `~/.npm`) and JDK/Python installs (`~/.sdkman`, `~/.jdks`, `~/.pyenv`) are the only home folders the sandbox opens, so Maven and Gradle work. On Linux, create a cache folder before the first run or the rule has no effect.
- Running in Anthropic's cloud containers skips the OS sandbox (the container is the boundary); locally it is enforced.
