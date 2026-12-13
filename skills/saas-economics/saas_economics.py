"""SaaS economics: MRR, churn, LTV, CAC payback and month-by-month runway."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from shared.numbers import NumberError, add_decimal_argument, parse_number  # noqa: E402

SCALARS = (
    "price_monthly",
    "gross_margin",
    "monthly_churn",
    "cac",
    "fixed_costs_monthly",
    "starting_cash",
    "payback_limit_months",
)
REQUIRED = (*SCALARS[:4], "new_customers_per_month", *SCALARS[4:])


class EconomicsError(ValueError):
    """Raised with every problem found in an economics input."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


def parse_inputs(data: Any, decimal: str | None = None) -> dict[str, Any]:
    """Check and convert an economics.json object, collecting all problems at once."""
    if not isinstance(data, dict):
        raise EconomicsError(["economics input must be a JSON object"])
    missing = [key for key in REQUIRED if data.get(key) in (None, "")]
    if missing:
        raise EconomicsError([f"missing required field(s): {', '.join(missing)}"])
    problems: list[str] = []
    values: dict[str, Any] = {}
    for key in SCALARS:
        try:
            values[key] = parse_number(data[key], decimal)
        except NumberError as exc:
            problems.append(f"{key}: {exc}")
    plan = data["new_customers_per_month"]
    months: list[float] = []
    if not isinstance(plan, list) or not plan:
        problems.append("new_customers_per_month: must be a non-empty list, one number per month")
    else:
        for index, item in enumerate(plan):
            try:
                months.append(parse_number(item, decimal))
            except NumberError as exc:
                problems.append(f"new_customers_per_month[{index}]: {exc}")
    values["new_customers_per_month"] = months
    if not problems:
        problems.extend(_range_problems(values))
    if problems:
        raise EconomicsError(problems)
    return values


def _range_problems(v: dict[str, Any]) -> list[str]:
    problems = []
    if v["price_monthly"] <= 0:
        problems.append("price_monthly must be above 0")
    if not 0 < v["gross_margin"] <= 1:
        problems.append("gross_margin must be a fraction above 0 and at most 1 (0.8 = 80%)")
    if not 0 < v["monthly_churn"] < 1:
        problems.append("monthly_churn must be a fraction above 0 and below 1 (0.03 = 3%)")
    for key in ("cac", "fixed_costs_monthly"):
        if v[key] < 0:
            problems.append(f"{key} must not be negative")
    if v["payback_limit_months"] <= 0:
        problems.append("payback_limit_months must be above 0")
    if any(n < 0 for n in v["new_customers_per_month"]):
        problems.append("new_customers_per_month must not contain negative numbers")
    return problems


def compute(v: dict[str, Any]) -> dict[str, Any]:
    """Compute unit economics and the monthly cash path from parsed inputs."""
    price = v["price_monthly"]
    margin = v["gross_margin"]
    churn = v["monthly_churn"]
    cac = v["cac"]
    monthly_profit = price * margin
    ltv = monthly_profit / churn
    payback = cac / monthly_profit
    customers = 0.0
    cash = v["starting_cash"]
    cash_out_month = None
    rows = []
    for month, new in enumerate(v["new_customers_per_month"], start=1):
        customers = customers * (1 - churn) + new
        mrr = customers * price
        cash += mrr * margin - v["fixed_costs_monthly"] - new * cac
        if cash < 0 and cash_out_month is None:
            cash_out_month = month
        rows.append(
            {"month": month, "new": new, "customers": round(customers, 2), "mrr": round(mrr, 2), "cash": round(cash, 2)}
        )
    return {
        "arpa_monthly": round(price, 2),
        "gross_profit_per_customer_monthly": round(monthly_profit, 2),
        "average_lifetime_months": round(1 / churn, 2),
        "ltv": round(ltv, 2),
        "cac": round(cac, 2),
        "ltv_to_cac": None if cac == 0 else round(ltv / cac, 2),
        "payback_months": round(payback, 2),
        "payback_limit_months": v["payback_limit_months"],
        "payback_within_limit": payback <= v["payback_limit_months"],
        "ending_mrr": rows[-1]["mrr"],
        "ending_customers": rows[-1]["customers"],
        "ending_cash": rows[-1]["cash"],
        "cash_out_month": cash_out_month,
        "months": rows,
    }


def to_markdown(r: dict[str, Any]) -> str:
    """Render a result as a short Markdown report."""
    runway = (
        f"Cash goes below zero in month {r['cash_out_month']}."
        if r["cash_out_month"]
        else f"Cash stays above zero for all {len(r['months'])} planned months."
    )
    ratio = "n/a (CAC is 0)" if r["ltv_to_cac"] is None else f"{r['ltv_to_cac']}"
    lines = [
        "# SaaS economics",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| ARPA (monthly) | {r['arpa_monthly']} |",
        f"| Gross profit per customer (monthly) | {r['gross_profit_per_customer_monthly']} |",
        f"| Average lifetime (months) | {r['average_lifetime_months']} |",
        f"| LTV | {r['ltv']} |",
        f"| CAC | {r['cac']} |",
        f"| LTV:CAC | {ratio} |",
        f"| CAC payback (months) | {r['payback_months']} (limit {r['payback_limit_months']}) |",
        f"| Ending MRR | {r['ending_mrr']} |",
        f"| Ending cash | {r['ending_cash']} |",
        "",
        runway,
        "",
        "| Month | New | Customers | MRR | Cash |",
        "| --- | --- | --- | --- | --- |",
    ]
    lines += [f"| {m['month']} | {m['new']:g} | {m['customers']} | {m['mrr']} | {m['cash']} |" for m in r["months"]]
    lines += ["", "Planning math only, not financial advice.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute SaaS unit economics and runway.")
    parser.add_argument("input", type=Path, nargs="?", default=Path("validation/economics.json"))
    parser.add_argument("--out-dir", type=Path, default=None, help="default: folder of the input file")
    add_decimal_argument(parser)
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        result = compute(parse_inputs(data, args.decimal))
    except EconomicsError as exc:
        for problem in exc.problems:
            print(f"error: {problem}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: {args.input}: {exc}", file=sys.stderr)
        return 2
    out = args.out_dir or args.input.parent
    out.mkdir(parents=True, exist_ok=True)
    (out / "economics.result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (out / "economics.md").write_text(to_markdown(result), encoding="utf-8")
    print(f"LTV {result['ltv']}, payback {result['payback_months']} months, ending MRR {result['ending_mrr']}")
    print(f"wrote {out / 'economics.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
