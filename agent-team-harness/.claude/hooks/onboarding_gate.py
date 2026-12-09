#!/usr/bin/env python3
"""UserPromptSubmit: until the profile exists, remind Claude to finish onboarding first.

It adds context instead of blocking, so the person can still answer the
interview questions.
"""
from _common import PROFILE, add_context, read_event


def main() -> None:
    read_event()
    if not PROFILE.exists():
        add_context(
            "Reminder: onboarding is not finished (vault/profile/user-style.md is missing). "
            "If this message answers an interview question, record it and continue the interview. "
            "Otherwise explain briefly that you will run the short onboarding interview first.",
            "UserPromptSubmit",
        )


if __name__ == "__main__":
    main()
