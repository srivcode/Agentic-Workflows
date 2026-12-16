#!/usr/bin/env python3
"""PreToolUse guard for Bash: sandbox walls plus the org's gates.

Gates that only the owner opens (see CLAUDE.md and vault/charter.md):
- merging, or pushing to the default branch,
- anything that can spend money or move money: live Claude API calls, payment providers,
- secrets, releases, deploys and repository settings,
- databases other than a local one (customer data).
The agent is told to raise an escalation instead. Branches, commits, pushes of
feature branches, issues and pull requests are allowed.
"""
import re
import shlex

from _common import PROJECT_DIR, deny, load_org, read_event, resolve

ESCALATE = " This needs the owner: write an escalation in vault/escalations/ (the CEO raises it) instead."

BLOCKED = [
    (r"\bsudo\b|\bsu\s", "Privilege escalation is never allowed."),
    (r"\brm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)+(/|~|\$HOME|\.\.)", "Recursive delete outside the project is blocked."),
    (r"\b(curl|wget|nc|ncat|telnet|ssh|scp|rsync)\b", "Raw network tools are blocked. Researchers use WebFetch; everyone else asks their manager."),
    (r"\|\s*(ba|z)?sh\b|\beval\b|base64\s+(-d|--decode).*\|", "Piping text into a shell is blocked."),
    (r"\bgit\s+push\b.*(--force|-f\b|--delete|\s:\S)|\bgit\s+reset\s+--hard|\bgit\s+clean\s+-[a-z]*f", "History-rewriting or destructive git is blocked."),
    (r"\bgit\s+config\s+--global", "Global git config is outside the sandbox."),
    (r"\b(printenv|env)\s*($|\|)|\bset\s*$", "Dumping environment variables can leak secrets."),
    (r"(>|\btee\b|\bsed\s+-i|\bmv\b|\bcp\b|\brm\b).*(\.claude/|CLAUDE\.md|scripts/|tools/archway|lessons\.md|org\.json|charter\.md)",
     "The org's own files are read-only for agents. Write a proposal in vault/proposals/."),
    (r"\bchmod\s+(-R\s+)?777", "World-writable permissions are blocked."),
    (r"\b(docker|podman)\b.*(--privileged|-v\s*/:)", "Privileged containers are blocked."),
]

GATES = [
    # merge gate
    (r"\bgh\s+pr\s+(merge|review\s+.*--approve)", "Merging or approving a pull request is the owner's call."),
    (r"\bgit\s+push\b.*(\s|:)(main|master)(\s|$)", "Pushing to the default branch is the owner's call. Push a feature branch and open a PR."),
    (r"\bgit\s+push(\s+-u)?(\s+origin)?\s*($|&&|;|\|)", "Name the feature branch explicitly: git push -u origin feat/WI-NNN-short-name."),
    # spend and payments gate
    (r"\b(ANTHROPIC_API_KEY|CLAUDE_API_KEY)\s*=|api\.anthropic\.com", "Live Claude API calls cost money."),
    # payment providers: their secret keys and APIs (add yours if it is not listed)
    (r"\b(MOLLIE|STRIPE|ADYEN|PAYPAL|BRAINTREE|SQUARE|RAZORPAY|CHECKOUT)_(API_|SECRET_|PRIVATE_)?(KEY|TOKEN|SECRET)\s*=|"
     r"\bPAYMENTS\s*=\s*(mollie|stripe|adyen|paypal)|"
     r"api\.(mollie|stripe|adyen|paypal|braintreegateway|squareup|razorpay|checkout)\.com",
     "Real payments are the owner's call."),
    # secrets, releases, deploys, settings
    (r"\bgh\s+(secret|variable|release|repo|auth|ssh-key|gpg-key|codespace|workflow\s+(run|enable|disable)|run\s+(rerun|cancel))\b",
     "Secrets, releases, workflows and repository settings are the owner's call."),
    (r"\bgh\s+api\b", "Raw GitHub API calls are blocked; use gh issue / gh pr / gh label."),
    (r"\b(docker|podman)\s+(push|login)\b|\b(kubectl|helm|terraform\s+apply|flyctl|fly\s+deploy|vercel|heroku|aws|gcloud|az)\b",
     "Deploys and cloud accounts are the owner's call."),
    (r"DATABASE_URL\s*=\s*(?!\S*(localhost|127\.0\.0\.1|//db[:/]))", "Only a local database may be used; real customer data is the owner's call."),
]

GH_ALLOWED = r"\bgh\s+(issue|pr|label|search|browse\s+--no-browser)\b"


def main() -> None:
    event = read_event()
    raw = (event.get("tool_input") or {}).get("command", "")
    # `git -C dir push` and `git -c k=v push` must not slip past the push rules.
    cmd = re.sub(r"\bgit\s+((-C|-c)\s+\S+\s+)+", "git ", raw)
    org = load_org()
    role = event.get("agent_type") or org["ceo"]["agent"]
    for pattern, reason in BLOCKED:
        if re.search(pattern, cmd):
            deny(f"Blocked by guard_bash: {reason}")
    for pattern, reason in GATES:
        if re.search(pattern, cmd, re.I):
            deny(f"Blocked by guard_bash: {reason}{ESCALATE}")
    if re.search(r"\bgh\b", cmd):
        if role != org["ceo"]["agent"]:
            deny("Blocked by guard_bash: only the CEO talks to GitHub (issues, PRs, labels). Put it in your handoff.")
        if not re.search(GH_ALLOWED, cmd):
            deny("Blocked by guard_bash: the CEO may use gh issue, gh pr, gh label and gh search only.")
        repo = re.search(r"(?:--repo|-R)[\s=]+(\S+)", cmd)
        if repo and repo.group(1).strip("'\"") != org["product"]["repo"]:
            deny(f"Blocked by guard_bash: the org works only on {org['product']['repo']}.")
    try:
        tokens = shlex.split(raw, posix=True)
    except ValueError:
        tokens = raw.split()
    ok_prefixes = ("/tmp", "/dev/null", "/dev/stdout", "/dev/stderr", "/usr", "/bin", "/opt", "/etc/alternatives")
    for tok in tokens:
        for part in re.split(r"[=:]", tok):
            if part.startswith(("~", "$HOME", "/", "..")):
                if part.startswith(ok_prefixes) or part.startswith("//"):  # "//" is the host part of a URL
                    continue
                path = resolve(part.replace("$HOME", "~"), event.get("cwd"))
                try:
                    path.relative_to(PROJECT_DIR)
                except ValueError:
                    deny(f"Blocked by guard_bash: '{part}' points outside the org folder. Work inside workspace/.")


if __name__ == "__main__":
    main()
