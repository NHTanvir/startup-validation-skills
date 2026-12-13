"""Computed go/no-go verdict from the assumption ledger and SaaS economics."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "skills" / "saas-economics"))

from saas_economics import EconomicsError, compute, parse_inputs  # noqa: E402

from shared.ledger import load, validate  # noqa: E402

INCOMPLETE, NO_GO, NOT_YET, GO = "Incomplete", "No-go", "Not yet", "Go"


def decide(ledger: Any, economics: Any, decimal: str | None = None) -> dict[str, Any]:
    """Return the verdict and every reason behind it; missing input always means Incomplete."""
    missing: list[str] = []
    if ledger is None:
        missing.append("assumptions.json not found")
    else:
        missing += [f"assumptions: {e}" for e in validate(ledger)]
    result = None
    if economics is None:
        missing.append("economics.json not found")
    else:
        try:
            result = compute(parse_inputs(economics, decimal))
        except EconomicsError as exc:
            missing += [f"economics: {p}" for p in exc.problems]
    critical = [a for a in ledger["assumptions"] if a["critical"]] if ledger and not validate(ledger) else []
    if ledger is not None and not validate(ledger) and not critical:
        missing.append("assumptions: mark at least one assumption as critical")
    if missing or result is None:
        return {"verdict": INCOMPLETE, "reasons": missing, "economics": result}

    failed = [a for a in critical if a["result"] == "failed" and a["level"] in ("public", "real")]
    if failed:
        reasons = [f"critical assumption {a['id']!r} failed on {a['level']} evidence: {a['statement']}" for a in failed]
        return {"verdict": NO_GO, "reasons": reasons, "economics": result}

    reasons = []
    for a in critical:
        if a["level"] != "real":
            reasons.append(f"critical assumption {a['id']!r} has only {a['level']} evidence; it needs real evidence")
        elif a["result"] != "passed":
            reasons.append(f"critical assumption {a['id']!r} is {a['result']} (threshold: {a['threshold']})")
    if not result["payback_within_limit"]:
        reasons.append(
            f"CAC payback is {result['payback_months']} months, above your limit of {result['payback_limit_months']}"
        )
    if reasons:
        return {"verdict": NOT_YET, "reasons": reasons, "economics": result}
    reasons = [
        f"all {len(critical)} critical assumptions passed on real evidence",
        f"CAC payback {result['payback_months']} months is within your limit of {result['payback_limit_months']}",
    ]
    if result["cash_out_month"]:
        reasons.append(f"note: cash goes below zero in month {result['cash_out_month']}; plan funding before then")
    return {"verdict": GO, "reasons": reasons, "economics": result}


def to_markdown(outcome: dict[str, Any]) -> str:
    """Render the verdict as Markdown."""
    lines = ["# Go / no-go verdict", "", f"**Verdict: {outcome['verdict']}**", "", "## Why", ""]
    lines += [f"- {reason}" for reason in outcome["reasons"]]
    econ = outcome["economics"]
    if econ:
        lines += [
            "",
            "## Economics",
            "",
            f"- LTV {econ['ltv']}, CAC {econ['cac']}, payback {econ['payback_months']} months",
            f"- Ending MRR {econ['ending_mrr']}, ending cash {econ['ending_cash']}",
        ]
    lines += ["", "Computed from your ledger and numbers. Not financial or legal advice.", ""]
    return "\n".join(lines)


def _read(path: Path) -> Any:
    return load(path) if path.exists() else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute a go/no-go verdict.")
    parser.add_argument("--dir", type=Path, default=Path("validation"))
    parser.add_argument("--decimal", choices=("dot", "comma"), default=None)
    args = parser.parse_args(argv)
    try:
        outcome = decide(_read(args.dir / "assumptions.json"), _read(args.dir / "economics.json"), args.decimal)
    except ValueError as exc:
        outcome = {"verdict": INCOMPLETE, "reasons": [str(exc)], "economics": None}
    args.dir.mkdir(parents=True, exist_ok=True)
    (args.dir / "verdict.json").write_text(json.dumps(outcome, indent=2) + "\n", encoding="utf-8")
    (args.dir / "verdict.md").write_text(to_markdown(outcome), encoding="utf-8")
    print(f"Verdict: {outcome['verdict']}")
    for reason in outcome["reasons"]:
        print(f"- {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
