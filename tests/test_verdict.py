import json
from pathlib import Path
from typing import Any

from verdict import decide, main

ECON: dict[str, Any] = json.loads((Path(__file__).parent / "fixtures" / "economics.json").read_text())


def a(id: str, critical: bool = True, level: str = "real", result: str = "passed") -> dict[str, Any]:
    return {
        "id": id,
        "statement": id,
        "critical": critical,
        "level": level,
        "threshold": "t",
        "result": result,
        "sources": ["src"],
    }


def ledger(*items: dict[str, Any]) -> dict[str, Any]:
    return {"assumptions": list(items)}


def test_verdict_incomplete_when_input_missing() -> None:
    assert decide(None, ECON)["verdict"] == "Incomplete"
    assert decide(ledger(a("x")), None)["verdict"] == "Incomplete"
    partial = dict(ECON)
    del partial["fixed_costs_monthly"]
    out = decide(ledger(a("x")), partial)
    assert out["verdict"] == "Incomplete"
    assert any("fixed_costs_monthly" in r for r in out["reasons"])
    assert decide(ledger(a("x", critical=False)), ECON)["verdict"] == "Incomplete"


def test_go_requires_real_evidence_for_every_critical() -> None:
    assert decide(ledger(a("x"), a("y")), ECON)["verdict"] == "Go"
    assert decide(ledger(a("x"), a("y", level="public")), ECON)["verdict"] == "Not yet"
    assert decide(ledger(a("x"), a("y", result="untested")), ECON)["verdict"] == "Not yet"
    assert decide(ledger(a("x"), a("n", critical=False, level="assumed", result="untested")), ECON)["verdict"] == "Go"


def test_simulated_evidence_never_gives_go() -> None:
    assert decide(ledger(a("x", level="simulated")), ECON)["verdict"] == "Not yet"
    assert decide(ledger(a("x", level="simulated", result="failed")), ECON)["verdict"] == "Not yet"


def test_failed_critical_is_no_go() -> None:
    assert decide(ledger(a("x"), a("y", result="failed")), ECON)["verdict"] == "No-go"


def test_payback_over_limit_blocks_go() -> None:
    out = decide(ledger(a("x")), ECON | {"payback_limit_months": 3})
    assert out["verdict"] == "Not yet"
    assert any("payback" in r for r in out["reasons"])


def test_cli_writes_verdict(tmp_path: Path) -> None:
    (tmp_path / "assumptions.json").write_text(json.dumps(ledger(a("x"))))
    assert main(["--dir", str(tmp_path)]) == 0
    assert "Incomplete" in (tmp_path / "verdict.md").read_text()
    (tmp_path / "economics.json").write_text(json.dumps(ECON))
    main(["--dir", str(tmp_path)])
    assert json.loads((tmp_path / "verdict.json").read_text())["verdict"] == "Go"
