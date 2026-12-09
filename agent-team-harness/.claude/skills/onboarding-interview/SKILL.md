---
name: onboarding-interview
description: First-run interview that learns how the person who installed this harness works (stack, code style, autonomy, communication) and writes vault/profile/user-style.md. Use on first run, when the profile is missing, or when the person says "interview me again" or "update my style".
---
# Onboarding interview

Goal: a profile every role can follow, so the team's output looks like this person made it.
Ask **2 or 3 questions per message**, in plain words, and offer a default for each so the person can just say "default". Keep the whole interview under 10 minutes. Never ask for passwords, tokens or personal details beyond a first name.

## Rounds
1. **You and the work**
   - What should the team call you, and what is your role (developer, lead, student...)?
   - What kind of work will this team do first (a new service, an existing codebase, scripts, learning projects)?
2. **Stack**
   - Main language(s) and versions (e.g. Java 21, Python 3.12)? Frameworks (Spring Boot, FastAPI...)?
   - Build and test tools (Maven, Gradle, pytest, JUnit 5, Mockito, Testcontainers)?
   - Is there a user interface? If yes: frontend framework (React, Angular, Vue, Thymeleaf, none yet), TypeScript or JavaScript, CSS approach (Tailwind, CSS modules, a component library), UI test tools (Vitest/Jest, Testing Library, Playwright)?
   - Any design system or brand to follow (colours, fonts, existing screens), and the accessibility target (default: WCAG 2.2 AA)?
3. **Code style**
   - Naming, formatting and line length? Any style guide (Google Java Style, PEP 8, your team's)?
   - Comments and docs: minimal, Javadoc/docstrings on public API, or explain-everything (useful while learning)?
   - Tests: test-first, test-after, coverage target?
4. **Process**
   - Branch and commit conventions (default: `feat/STORY-NNN-name`, Conventional Commits, squash merge)?
   - Definition of done (default: all acceptance criteria tested, build green, no new warnings, docs updated)?
   - Sprint length in stories or days (default: 3 to 5 stories)?
5. **Autonomy and guardrails**
   - What may the team do without asking? (default: anything inside workspace/ except push, merge, new dependencies, deleting files it did not create)
   - Anything the team must never do or touch?
6. **Communication**
   - Short and direct, or detailed with reasoning? Bullet points or prose?
   - How should the Scrum Master report: after each story, end of sprint only, or only when blocked?
   - Should explanations teach (e.g. "explain the Python idiom you used, compared with Java")?

## Write the profile
Write `vault/profile/user-style.md` using `vault/profile/user-style.example.md` as the shape: front matter (`name`, `updated`), then one section per round, written as rules the agents can follow ("Use JUnit 5 with AssertJ", not "likes AssertJ").
Then:
- show the person a 5-line summary and ask "Anything to change?"
- append `- <date> onboarding completed` to `vault/learnings/inbox.md`
- tell them how to start: "Give me your first goal, and I'll turn it into a backlog."

## Re-interview
If a profile exists, show its summary first and ask only about what they want to change. Keep everything else.
