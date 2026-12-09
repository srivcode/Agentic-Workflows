import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude" / "hooks"))

# Fixtures are sample agent output, not tests to run.
collect_ignore = ["fixtures", "cases"]
