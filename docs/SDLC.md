# SDLC & CI/CD workflow

> **Where this applies.** Agentic-Workflows itself holds no application code (only the agent harness and the startup org), so here the build, image and deploy jobs detect no `pom.xml` or `Dockerfile` and skip. The pipeline is a template: copy `.github/` into a product repo such as fell-and-baste to use it there.

Trunk-based development for a Java 21 (Maven) service, with GitHub Actions
doing build, security, release and environment promotion, and Claude assisting at review and triage.

## Lifecycle

```mermaid
flowchart LR
  A[Issue<br/>template + AC] --> B[Claude triage<br/>labels, questions]
  B --> C[Branch<br/>feat/123-short-name]
  C --> D[PR to main<br/>Conventional title]
  D --> E[CI + Security + Claude review]
  E -->|approved + green| F[Squash merge]
  F --> G[CD: build image once]
  G --> H[dev] --> I[staging] --> J{{Approval}} --> K[prod]
  K --> L[Tag vX.Y.Z -> GitHub release]
```

## Phases

| Phase | What happens | Automation |
|---|---|---|
| Plan | Issue from `feature.yml` / `bug.yml` with acceptance criteria | Claude triage labels and asks for missing AC (`claude.yml`) |
| Code | Short-lived branch `type/issue-slug` from `main` | `@claude` mentions for help in issues/PRs |
| Build/Test | `mvn verify` (unit + integration + JaCoCo), Docker build | `ci.yml` |
| Review | 1 human approval, CODEOWNERS, Claude review | `claude.yml`, `pr-title.yml` |
| Security | CodeQL, dependency review, gitleaks, Trivy | `security.yml` (PR + weekly) |
| Release | Merge to `main` builds one image; same digest promoted | `cd.yml` |
| Version | Push tag `vX.Y.Z` for notes and versioned image tag | `release.yml` |
| Maintain | Weekly dependency PRs | `dependabot.yml` |

## Branching and versioning
- `main` is always releasable and protected. No long-lived branches.
- Branch names: `feat/…`, `fix/…`, `chore/…`. Squash-merge; the PR title becomes the commit (Conventional Commits).
- SemVer tags: `feat` -> minor, `fix` -> patch, `!`/`BREAKING CHANGE` -> major. Tags with a suffix (`v1.2.0-rc.1`) are pre-releases.

## Environments and promotion
Images go to `ghcr.io/<owner>/<repo>`. Every merge to `main` pushes `sha-<commit>`, then the **same digest** is re-tagged
`dev` -> `staging` -> `prod`. Nothing is rebuilt between environments. Rollback = re-tag an older `sha-*` as `prod`.
The deploy steps are placeholders (`TODO` in `cd.yml`) until a real target (e.g. AWS ECS) is chosen.

## One-time setup (repo settings)
1. **Secrets (optional, costs API credits):** add `ANTHROPIC_API_KEY`, install the Claude GitHub App, then set the repo variable `ENABLE_CLAUDE=true`. Without it the Claude jobs are skipped and the rest of the pipeline stays free.
2. **Environments:** create `dev`, `staging`, `prod`. On `prod` add required reviewers (and optionally restrict to `main`).
3. **Branch protection / ruleset on `main`:** require PR, 1 approval, code-owner review, status checks `CI gate (required check)`,
   `Conventional Commit title`, `CodeQL (Java)`, `Dependency review`; block force pushes; linear history.
4. **Code security:** enable secret scanning + push protection, Dependabot alerts.
5. **Labels:** `feature`, `bug`, `security`, `chore`, `dependencies`, `ci`, `skip-changelog`.
6. **Packages:** after the first push, allow Actions access to the GHCR package.

## Prerequisites in the codebase
- `pom.xml` with JUnit and JaCoCo (CI skips build jobs until it exists).
- `Dockerfile` at the root (image jobs skip until it exists).

## Action pinning
All third-party actions are pinned to full commit SHAs with the version in a trailing comment. Dependabot
(`github-actions` ecosystem) opens weekly PRs that bump the SHA and the comment together.
Additional workflows: `rollback.yml` (manual re-tag of an environment), `stale.yml`, `labeler.yml` (+ `.github/labeler.yml`).

## Optional: GitHub Advanced Security features
This repo is private, so these jobs are off until the matching repo variable is set to `true` (Settings > Secrets and variables > Actions > Variables):
- `ENABLE_DEPENDENCY_REVIEW`: dependency-review on PRs (needs Dependency graph + Advanced Security).
- `ENABLE_CODE_SCANNING`: CodeQL and Trivy SARIF upload to the Security tab (needs Advanced Security).
Without them, Trivy still runs and prints findings in the job log, and gitleaks runs regardless.
