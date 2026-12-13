import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for extra in (
    "",
    "skills/saas-economics",
    "skills/pricing-test",
    "skills/synthetic-panel",
    "skills/go-no-go",
    "scripts",
):
    sys.path.insert(0, str(ROOT / extra))
