---
name: Example Person
updated: 2026-12-09
---
# How I work (example, the onboarding interview writes the real one)

## Me and the work
- Call me Sam. Backend developer. First project: a Spring Boot orders service.

## Stack
- Java 21, Spring Boot 3, Maven wrapper (`./mvnw`). Learning Python 3.12 for scripts.
- Tests: JUnit 5, AssertJ, Mockito, Testcontainers for Postgres.
- Frontend: React 19 + TypeScript (Vite) in `workspace/orders/frontend`, Tailwind, Vitest + Testing Library, Playwright for end-to-end.
- Design: no brand yet, keep it plain; WCAG 2.2 AA.

## Code style
- Google Java Style, 120 columns. Records for DTOs. Constructor injection only.
- Javadoc on public API only. In Python, add a one-line comment when an idiom differs from Java.
- Test-after is fine, but every acceptance criterion needs a test. Coverage target 80% on new code.

## Process
- Branches `feat/STORY-NNN-name`, Conventional Commits, squash merge.
- Sprint = 3 stories.

## Autonomy and guardrails
- Ask before: push, merge, new dependencies, schema migrations.
- Never touch: anything under `workspace/legacy/`.

## Communication
- Short and direct, bullets. Report at end of each story, one paragraph.
- Teach mode on for Python.
