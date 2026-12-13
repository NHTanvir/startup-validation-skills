import json
from pathlib import Path

import pytest
from panel import PanelSizeError, build_plan, main, panel_size


def test_panel_size_default_20_and_confirm_above_50() -> None:
    assert panel_size(None) == 20
    assert panel_size(50) == 50
    with pytest.raises(PanelSizeError, match="--yes"):
        panel_size(51)
    assert panel_size(51, yes=True) == 51
    with pytest.raises(PanelSizeError):
        panel_size(100, yes=True)


def test_panel_plan_is_simulated(tmp_path: Path) -> None:
    plan = build_plan(4, ["a", "b"])
    assert plan["evidence"] == "simulated"
    assert [p["segment"] for p in plan["personas"]] == ["a", "b", "a", "b"]
    assert main(["--base", str(tmp_path)]) == 0
    assert main(["--base", str(tmp_path), "--size", "60"]) == 2
    files = list(tmp_path.glob("runs/*/panel.json"))
    assert len(files) == 1
    assert json.loads(files[0].read_text())["size"] == 20
