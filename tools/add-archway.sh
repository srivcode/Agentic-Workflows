#!/usr/bin/env bash
# Optional: add the ArchWay architecture skill to an installed agent team or startup org.
#
#   ./tools/add-archway.sh <installed-folder> [version]
#   ./tools/add-archway.sh ~/agent-orgs/my-product            # latest release
#   ./tools/add-archway.sh ~/agent-teams/my-team 1.1.1
#
# Downloads a released archway.skill, checks it against the release's SHA256SUMS (and its
# build provenance when `gh attestation` is available), and unpacks it into
# <folder>/tools/archway/. Agents can read and run it there but cannot change it.
# The architects then keep the architecture as a model (vault/.../model.yaml), validate it,
# render a live map, and map the product's code as-is. Nothing here calls a paid API.
set -euo pipefail

TARGET="${1:?usage: add-archway.sh <installed-folder> [version]}"
VERSION="${2:-latest}"
ARCHWAY_REPO="${ARCHWAY_REPO:-srivcode/archway}"   # where ArchWay is published; override for a fork or mirror

[ -f "$TARGET/.claude/settings.json" ] || { echo "$TARGET is not an installed agent team or org." >&2; exit 1; }
command -v gh >/dev/null || { echo "Needs the GitHub CLI (gh)." >&2; exit 1; }

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
if [ "$VERSION" = "latest" ]; then
  gh release download -R "$ARCHWAY_REPO" -p archway.skill -p SHA256SUMS -D "$TMP"
else
  gh release download "v${VERSION#v}" -R "$ARCHWAY_REPO" -p archway.skill -p SHA256SUMS -D "$TMP"
fi
( cd "$TMP" && grep ' archway.skill$' SHA256SUMS | sha256sum -c - )
if gh attestation --help >/dev/null 2>&1; then
  gh attestation verify "$TMP/archway.skill" -R "$ARCHWAY_REPO" >/dev/null && echo "Provenance verified."
fi

python3 - "$TMP/archway.skill" "$TARGET/tools" <<'PY'
import pathlib, shutil, sys, zipfile
src, tools = sys.argv[1], pathlib.Path(sys.argv[2])
dest = tools / "archway"
with zipfile.ZipFile(src) as z:
    for n in z.namelist():  # refuse absolute paths and ../ in the archive
        p = pathlib.PurePosixPath(n)
        if p.is_absolute() or ".." in p.parts or p.parts[0] != "archway":
            sys.exit(f"unexpected path in archive: {n}")
    if dest.exists():
        shutil.rmtree(dest)
    tools.mkdir(parents=True, exist_ok=True)
    z.extractall(tools)
for p in dest.rglob("*"):
    p.chmod(0o555 if p.is_dir() or p.suffix == ".py" else 0o444)
dest.chmod(0o555)
print(f"ArchWay unpacked in {dest}")
PY

python3 -c "import yaml" 2>/dev/null || {
  echo "ArchWay's scripts need PyYAML. Install it with: python3 -m pip install --user pyyaml"; }

( cd "$TARGET" && git add tools/archway && git commit -qm "chore: add ArchWay $VERSION" ) 2>/dev/null || true
echo "Done. The architects use it from the next session."
