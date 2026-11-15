# Agentic-Workflows

CI/CD pipeline and SDLC workflow for Java 21 / Spring Boot (Maven) services, built on GitHub Actions with Claude in the review and triage loop.

See [docs/SDLC.md](docs/SDLC.md) for the lifecycle, branching model, environment promotion and one-time repo setup.

| Workflow | Trigger | Purpose |
|---|---|---|
| `ci.yml` | PR, called by CD | Build, test, coverage, Docker build |
| `security.yml` | PR, main, weekly | CodeQL, dependency review, gitleaks, Trivy |
| `pr-title.yml` | PR | Conventional Commit title check |
| `claude.yml` | PR, issues, `@claude` | AI review, triage, assistant |
| `cd.yml` | push to `main` | Build image once, promote dev -> staging -> prod |
| `release.yml` | tag `v*.*.*` | GitHub release and versioned image tag |
| `rollback.yml` | manual | Re-point an environment at a previous image |
| `stale.yml` | daily | Close inactive issues and PRs |
| `labeler.yml` | PR | Auto-label PRs by changed paths |
