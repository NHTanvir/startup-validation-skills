import json
from pathlib import Path
from typing import Any

import pytest
from saas_economics import EconomicsError, compute, main, parse_inputs

FIXTURE = Path(__file__).parent / "fixtures" / "economics.json"


def base() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(FIXTURE.read_text())
    return data


def test_saas_economics_known_example() -> None:
    r = compute(parse_inputs(base()))
    assert r["ltv"] == 1000.0
    assert r["payback_months"] == 5.0
    assert r["ltv_to_cac"] == 5.0
    assert [m["mrr"] for m in r["months"]] == [500.0, 980.0, 1440.8]
    assert r["months"][0]["cash"] == 10000 + 400 - 1000 - 2000
    assert r["payback_within_limit"] is True


def test_runway_month_cash_hits_zero() -> None:
    data = base() | {"starting_cash": 1000, "fixed_costs_monthly": 600, "new_customers_per_month": [0, 0, 0]}
    r = compute(parse_inputs(data))
    assert [m["cash"] for m in r["months"]] == [400, -200, -800]
    assert r["cash_out_month"] == 2


def test_missing_cost_field_lists_all_missing() -> None:
    data = base()
    del data["cac"]
    del data["fixed_costs_monthly"]
    data["starting_cash"] = None
    with pytest.raises(EconomicsError) as err:
        parse_inputs(data)
    message = str(err.value)
    for field in ("cac", "fixed_costs_monthly", "starting_cash"):
        assert field in message


def test_bad_ranges_reported() -> None:
    with pytest.raises(EconomicsError, match="monthly_churn"):
        parse_inputs(base() | {"monthly_churn": 0})
    with pytest.raises(EconomicsError, match="gross_margin"):
        parse_inputs(base() | {"gross_margin": 80})


def test_cli_writes_reports(tmp_path: Path) -> None:
    src = tmp_path / "economics.json"
    src.write_text(json.dumps(base() | {"price_monthly": "49,50"}))
    assert main([str(src)]) == 2
    assert main([str(src), "--decimal", "comma"]) == 0
    assert (tmp_path / "economics.md").read_text().startswith("# SaaS economics")
    assert json.loads((tmp_path / "economics.result.json").read_text())["arpa_monthly"] == 49.5
