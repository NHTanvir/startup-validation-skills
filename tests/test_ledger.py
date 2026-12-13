from pathlib import Path
from typing import Any

from shared.ledger import counts_as_validated, main, new_run_dir, validate, warnings


def item(**over: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "id": "a1",
        "statement": "s",
        "critical": True,
        "level": "real",
        "threshold": "6 of 10",
        "result": "passed",
        "sources": ["interview:x"],
    }
    return base | over


def test_valid_ledger() -> None:
    assert validate({"assumptions": [item()]}) == []


def test_errors_are_clear() -> None:
    errors = validate({"assumptions": [item(level="vibes"), item(threshold=""), {"id": "x"}]})
    assert any("level must be one of" in e for e in errors)
    assert any("duplicate id" in e for e in errors)
    assert any("missing statement" in e for e in errors)


def test_simulated_evidence_never_validates() -> None:
    simulated = item(level="simulated")
    assert not counts_as_validated(simulated)
    assert warnings({"assumptions": [simulated]})
    assert counts_as_validated(item())


def test_run_dirs_unique(tmp_path: Path) -> None:
    assert new_run_dir(tmp_path, "x") != new_run_dir(tmp_path, "x")


def test_cli(tmp_path: Path) -> None:
    good = tmp_path / "a.json"
    good.write_text('{"assumptions": []}')
    assert main(["validate", str(good)]) == 0
    bad = tmp_path / "b.json"
    bad.write_text("{")
    assert main(["validate", str(bad)]) == 2
