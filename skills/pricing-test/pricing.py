"""Van Westendorp price sensitivity points from a survey CSV."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from shared.ledger import new_run_dir  # noqa: E402
from shared.numbers import NumberError, add_decimal_argument, parse_number  # noqa: E402

COLUMNS = ("too_cheap", "cheap", "expensive", "too_expensive")
MIN_RESPONDENTS = 30

Answer = tuple[float, float, float, float]


def read_answers(path: Path, decimal: str | None, delimiter: str) -> tuple[list[Answer], list[str]]:
    """Read respondents; return clean answers and a note for each dropped row."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        header = [name.strip() for name in reader.fieldnames or []]
        missing = [c for c in COLUMNS if c not in header]
        if missing:
            raise ValueError(f"{path}: missing column(s) {', '.join(missing)}")
        answers: list[Answer] = []
        dropped: list[str] = []
        for line, row in enumerate(reader, start=2):
            clean = {(k or "").strip(): v for k, v in row.items()}
            try:
                tc, ch, ex, te = (parse_number(clean[c], decimal) for c in COLUMNS)
            except NumberError as exc:
                raise ValueError(f"{path} line {line}: {exc}") from exc
            if not tc < ch < ex < te:
                dropped.append(f"line {line}: answers must rise too_cheap < cheap < expensive < too_expensive")
                continue
            answers.append((tc, ch, ex, te))
    return answers, dropped


def _crossing(prices: list[float], falling: Callable[[float], float], rising: Callable[[float], float]) -> float | None:
    previous = None
    for price in prices:
        gap = falling(price) - rising(price)
        if gap <= 0:
            if previous is None:
                return price
            p0, g0 = previous
            return p0 + (price - p0) * g0 / (g0 - gap)
        previous = (price, gap)
    return None


def van_westendorp(answers: list[Answer]) -> dict[str, float | None]:
    """Return PMC, OPP, IPP and PME using linear interpolation between answered prices."""
    if not answers:
        raise ValueError("no valid respondents")
    n = len(answers)
    prices = sorted({value for answer in answers for value in answer})

    def too_cheap(p: float) -> float:
        return sum(a[0] >= p for a in answers) / n

    def cheap(p: float) -> float:
        return sum(a[1] >= p for a in answers) / n

    def expensive(p: float) -> float:
        return sum(a[2] <= p for a in answers) / n

    def too_expensive(p: float) -> float:
        return sum(a[3] <= p for a in answers) / n

    def not_cheap(p: float) -> float:
        return 1 - cheap(p)

    def not_expensive(p: float) -> float:
        return 1 - expensive(p)

    points = {
        "point_of_marginal_cheapness": _crossing(prices, too_cheap, not_cheap),
        "optimal_price_point": _crossing(prices, too_cheap, too_expensive),
        "indifference_price_point": _crossing(prices, cheap, expensive),
        "point_of_marginal_expensiveness": _crossing(prices, not_expensive, too_expensive),
    }
    return {k: None if v is None else round(v, 2) for k, v in points.items()}


def to_markdown(result: dict[str, Any]) -> str:
    """Render the pricing result as Markdown."""
    p = result["points"]
    lines = [
        "# Pricing test (Van Westendorp)",
        "",
        f"Respondents used: {result['respondents']} (dropped {len(result['dropped'])}). Evidence: {result['evidence']}.",
        "",
        "| Point | Price |",
        "| --- | --- |",
        f"| Point of marginal cheapness | {p['point_of_marginal_cheapness']} |",
        f"| Optimal price point | {p['optimal_price_point']} |",
        f"| Indifference price point | {p['indifference_price_point']} |",
        f"| Point of marginal expensiveness | {p['point_of_marginal_expensiveness']} |",
        "",
        "Acceptable range: marginal cheapness to marginal expensiveness.",
    ]
    lines += ["", *[f"- Warning: {w}" for w in result["warnings"]]] if result["warnings"] else []
    return "\n".join(lines) + "\n"


def run(
    csv_path: Path, base: Path, evidence: str, decimal: str | None = None, delimiter: str = ","
) -> tuple[Path, dict[str, Any]]:
    """Analyse a survey into a fresh run directory and return that directory and the result."""
    answers, dropped = read_answers(csv_path, decimal, delimiter)
    points = van_westendorp(answers)
    notes = []
    if len(answers) < MIN_RESPONDENTS:
        notes.append(f"only {len(answers)} respondents; aim for at least {MIN_RESPONDENTS} before trusting the range")
    if evidence == "simulated":
        notes.append("simulated answers cannot validate a pricing assumption")
    result = {
        "evidence": evidence,
        "respondents": len(answers),
        "dropped": dropped,
        "points": points,
        "warnings": notes,
    }
    run_dir = new_run_dir(base, "pricing")
    shutil.copyfile(csv_path, run_dir / "survey.csv")
    (run_dir / "pricing.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (run_dir / "pricing.md").write_text(to_markdown(result), encoding="utf-8")
    return run_dir, result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Van Westendorp analysis of a price survey CSV.")
    parser.add_argument("csv", type=Path)
    parser.add_argument("--evidence", choices=("real", "simulated"), required=True)
    parser.add_argument("--base", type=Path, default=Path("validation"))
    parser.add_argument("--delimiter", default=",")
    add_decimal_argument(parser)
    args = parser.parse_args(argv)
    try:
        run_dir, result = run(args.csv, args.base, args.evidence, args.decimal, args.delimiter)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for name, value in result["points"].items():
        print(f"{name}: {value}")
    for note in result["warnings"]:
        print(f"warning: {note}", file=sys.stderr)
    print(f"wrote {run_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
