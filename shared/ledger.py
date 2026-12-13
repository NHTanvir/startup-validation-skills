"""Assumption ledger: schema check, evidence levels and fresh run directories."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

LEVELS = ("assumed", "public", "simulated", "real")
RESULTS = ("untested", "passed", "failed")
REQUIRED = ("id", "statement", "critical", "level", "threshold", "result", "sources")


def load(path: Path) -> Any:
    """Read a JSON file, raising ValueError with the path on bad JSON."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON ({exc})") from exc


def validate(data: Any) -> list[str]:
    """Return every schema error in a ledger; an empty list means valid."""
    if not isinstance(data, dict) or not isinstance(data.get("assumptions"), list):
        return ['top level must be an object with an "assumptions" list']
    errors: list[str] = []
    seen: set[str] = set()
    for index, item in enumerate(data["assumptions"]):
        where = f"assumptions[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where}: must be an object")
            continue
        missing = [key for key in REQUIRED if key not in item]
        if missing:
            errors.append(f"{where}: missing {', '.join(missing)}")
            continue
        where = f"assumption {item['id']!r}"
        if not isinstance(item["id"], str) or not item["id"].strip():
            errors.append(f"{where}: id must be a non-empty string")
        elif item["id"] in seen:
            errors.append(f"{where}: duplicate id")
        else:
            seen.add(item["id"])
        if not isinstance(item["statement"], str) or not item["statement"].strip():
            errors.append(f"{where}: statement must be a non-empty string")
        if not isinstance(item["critical"], bool):
            errors.append(f"{where}: critical must be true or false")
        if item["level"] not in LEVELS:
            errors.append(f"{where}: level must be one of {', '.join(LEVELS)}")
        if item["result"] not in RESULTS:
            errors.append(f"{where}: result must be one of {', '.join(RESULTS)}")
        if not isinstance(item["threshold"], str):
            errors.append(f"{where}: threshold must be a string")
        elif item["result"] != "untested" and not item["threshold"].strip():
            errors.append(f"{where}: a tested assumption needs a threshold set in advance")
        sources = item["sources"]
        if not isinstance(sources, list) or not all(isinstance(s, str) and s.strip() for s in sources):
            errors.append(f"{where}: sources must be a list of non-empty strings")
        elif item["level"] != "assumed" and not sources:
            errors.append(f"{where}: level {item['level']!r} needs at least one source")
    return errors


def counts_as_validated(item: dict[str, Any]) -> bool:
    """Only public or real evidence can pass an assumption; simulated never does."""
    return item.get("result") == "passed" and item.get("level") in ("public", "real")


def warnings(data: dict[str, Any]) -> list[str]:
    """Non-fatal notes, such as simulated evidence marked as passed."""
    notes = []
    for item in data.get("assumptions", []):
        if item.get("result") == "passed" and item.get("level") in ("assumed", "simulated"):
            notes.append(
                f"assumption {item.get('id')!r}: passed on {item.get('level')} evidence, "
                "which does not count as validated"
            )
    return notes


def new_run_dir(base: Path, label: str) -> Path:
    """Create a brand-new run directory so re-tests never reuse old answers."""
    runs = base / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    counter = 1
    while True:
        suffix = "" if counter == 1 else f"-{counter}"
        path = runs / f"{stamp}-{label}{suffix}"
        try:
            path.mkdir()
            return path
        except FileExistsError:
            counter += 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check an assumptions.json ledger.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "summary"):
        cmd = sub.add_parser(name)
        cmd.add_argument("path", type=Path, nargs="?", default=Path("validation/assumptions.json"))
    args = parser.parse_args(argv)
    try:
        data = load(args.path)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    errors = validate(data)
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    for note in warnings(data):
        print(f"warning: {note}", file=sys.stderr)
    if args.command == "validate":
        print(f"ok: {len(data['assumptions'])} assumptions")
        return 0
    for item in data["assumptions"]:
        flag = "CRITICAL" if item["critical"] else "        "
        state = "validated" if counts_as_validated(item) else item["result"]
        print(f"{flag} {item['id']:<20} {item['level']:<9} {state:<10} {item['statement']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
