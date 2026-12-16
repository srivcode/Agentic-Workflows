#!/usr/bin/env bash
# Install the agent startup org into its own folder, which becomes the org's sandbox,
# point it at your product repo, and clone the product into workspace/.
#
#   ./scripts/install.sh <target-folder> <owner/product-repo> [your-github-user]
#   ./scripts/install.sh ~/agent-orgs/shop acme/shop alice
#
# The template ships with placeholders (your-org/your-product, your-github-user);
# the installed copy gets your values everywhere: org.json, CLAUDE.md, the charter,
# the skills and the agent prompts.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:?usage: install.sh <target-folder> <owner/product-repo> [your-github-user]}"
PRODUCT_REPO="${2:-${PRODUCT_REPO:-}}"
OWNER_USER="${3:-${OWNER_GITHUB:-}}"

if ! [[ "$PRODUCT_REPO" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || [ "$PRODUCT_REPO" = "your-org/your-product" ]; then
  echo "Give your product repo as owner/name, e.g.: ./scripts/install.sh ~/agent-orgs/shop acme/shop" >&2; exit 1
fi
PRODUCT_NAME="${PRODUCT_REPO#*/}"
OWNER_USER="${OWNER_USER:-${PRODUCT_REPO%%/*}}"
if ! [[ "$OWNER_USER" =~ ^[A-Za-z0-9-]+$ ]]; then
  echo "GitHub user '$OWNER_USER' is not a valid login." >&2; exit 1
fi

case "$(uname -s)" in
  Darwin|Linux) ;;
  MINGW*|MSYS*|CYGWIN*)
    echo "Native Windows cannot sandbox Bash. Install WSL2 and run this script inside it." >&2; exit 1 ;;
esac

if [ -e "$TARGET" ] && [ -n "$(ls -A "$TARGET" 2>/dev/null)" ]; then
  echo "Target $TARGET exists and is not empty. Pick a new folder." >&2; exit 1
fi

mkdir -p "$TARGET"
tar -C "$SRC" --exclude='./vault/logs' --exclude='./workspace/*' --exclude='./tests' \
  --exclude='__pycache__' --exclude='.pytest_cache' -cf - . | tar -C "$TARGET" -xf -
mkdir -p "$TARGET/workspace" "$TARGET/vault/logs"
# On Linux/WSL2 the sandbox only opens these caches if they already exist.
mkdir -p "$HOME/.m2" "$HOME/.cache/pip" "$HOME/.cache/ms-playwright" 2>/dev/null || true

# Fill in the placeholders in the installed copy only (never in the template).
python3 - "$TARGET" "$PRODUCT_REPO" "$PRODUCT_NAME" "$OWNER_USER" <<'PY'
import pathlib, sys
target, repo, name, user = pathlib.Path(sys.argv[1]), *sys.argv[2:5]
for p in target.rglob("*"):
    if p.is_file() and p.suffix in (".md", ".json", ".py", ".txt") and ".git" not in p.parts:
        s = p.read_text(encoding="utf-8")
        t = (s.replace("your-org/your-product", repo).replace("your-product", name)
              .replace("your-github-user", user))
        if t != s:
            p.write_text(t, encoding="utf-8")
PY

# Version the org and its vault locally so retro changes can be reviewed and reverted.
( cd "$TARGET" && git init -q && git add -A && git commit -qm "chore: install agent startup org" ) || true

REPO="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["product"]["repo"])' "$TARGET/org.json")"
if [ "${SKIP_PRODUCT_CLONE:-}" != "1" ]; then
  git clone "https://github.com/$REPO" "$TARGET/workspace/$PRODUCT_NAME" || \
    echo "Could not clone $REPO. Run: gh auth login, then clone it into $TARGET/workspace/." >&2
fi

python3 "$TARGET/scripts/doctor.py" "$TARGET" || true

cat <<MSG

Installed in $TARGET

Next:
  cd "$TARGET"
  # fill in the <...> parts of vault/charter.md (mission, jurisdictions, about you)
  claude            # accept the folder trust prompt; the CEO starts with triage

MSG
