"""Load a folder of agent output (a fixture or a live run) into a grader bundle."""
from pathlib import Path


def load_bundle(folder: Path, final_message: str | None = None) -> dict:
    bundle = {}
    for p in sorted(Path(folder).rglob("*")):
        if p.is_file() and p.name != "final.md" and "__pycache__" not in p.parts:
            bundle[p.relative_to(folder).as_posix()] = p.read_text(encoding="utf-8", errors="replace")
    final = Path(folder) / "final.md"
    bundle["__final__"] = final_message if final_message is not None else (final.read_text() if final.exists() else "")
    return bundle
