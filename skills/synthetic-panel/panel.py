"""Prepare a small, labelled synthetic panel run; it collects objections only."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from shared.ledger import new_run_dir  # noqa: E402

DEFAULT_SIZE = 20
CONFIRM_ABOVE = 50
HARD_MAX = 75


class PanelSizeError(ValueError):
    """Raised when a panel size is not allowed."""


def panel_size(requested: int | None, yes: bool = False) -> int:
    """Return the panel size: 20 by default, --yes needed above 50, never above 75."""
    size = DEFAULT_SIZE if requested is None else requested
    if size < 1:
        raise PanelSizeError("panel size must be at least 1")
    if size > HARD_MAX:
        raise PanelSizeError(f"panel size {size} is above the hard limit of {HARD_MAX}")
    if size > CONFIRM_ABOVE and not yes:
        raise PanelSizeError(f"panel size {size} is above {CONFIRM_ABOVE}; pass --yes to confirm the cost")
    return size


def build_plan(size: int, segments: list[str]) -> dict[str, Any]:
    """Spread persona slots across customer segments, all tagged simulated."""
    pool = segments or ["target customer"]
    personas = [{"id": f"p{i + 1:02d}", "segment": pool[i % len(pool)], "objections": []} for i in range(size)]
    return {
        "evidence": "simulated",
        "purpose": "objections only; never counts as validation",
        "size": size,
        "personas": personas,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a new synthetic panel run directory.")
    parser.add_argument("--size", type=int, default=None, help=f"default {DEFAULT_SIZE}")
    parser.add_argument("--segment", action="append", default=[], help="repeat for each customer segment")
    parser.add_argument("--yes", action="store_true", help=f"confirm a panel above {CONFIRM_ABOVE}")
    parser.add_argument("--base", type=Path, default=Path("validation"))
    args = parser.parse_args(argv)
    try:
        size = panel_size(args.size, args.yes)
    except PanelSizeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    run_dir = new_run_dir(args.base, "panel")
    (run_dir / "panel.json").write_text(json.dumps(build_plan(size, args.segment), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {run_dir / 'panel.json'} ({size} personas, evidence: simulated)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
