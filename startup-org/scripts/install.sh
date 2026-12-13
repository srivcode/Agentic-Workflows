#!/usr/bin/env bash
# Install the agent startup org into its own folder, which becomes the org's sandbox,
# and clone the product into workspace/.
#
#   ./scripts/install.sh ~/agent-orgs/fell-and-baste
#
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-$HOME/agent-orgs/fell-and-baste}"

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

# Version the org and its vault locally so retro changes can be reviewed and reverted.
( cd "$TARGET" && git init -q && git add -A && git commit -qm "chore: install agent startup org" ) || true

REPO="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["product"]["repo"])' "$TARGET/org.json")"
if [ "${SKIP_PRODUCT_CLONE:-}" != "1" ]; then
  git clone "https://github.com/$REPO" "$TARGET/workspace/$(basename "$REPO")" || \
    echo "Could not clone $REPO. Run: gh auth login, then clone it into $TARGET/workspace/." >&2
fi

python3 "$TARGET/scripts/doctor.py" "$TARGET" || true

cat <<MSG

Installed in $TARGET

Next:
  cd "$TARGET"
  claude            # accept the folder trust prompt; the CEO starts with triage

MSG
