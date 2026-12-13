import json
from pathlib import Path

from pricing import main, read_answers, run, van_westendorp

SURVEY = Path(__file__).parent / "fixtures" / "survey.csv"


def test_van_westendorp_known_points() -> None:
    answers, dropped = read_answers(SURVEY, None, ",")
    assert dropped == []
    points = van_westendorp(answers)
    assert points == {
        "point_of_marginal_cheapness": 17.5,
        "optimal_price_point": 25.0,
        "indifference_price_point": 22.5,
        "point_of_marginal_expensiveness": 30.0,
    }


def test_inconsistent_rows_dropped(tmp_path: Path) -> None:
    csv = tmp_path / "s.csv"
    csv.write_text(SURVEY.read_text() + "30,20,10,5\n")
    answers, dropped = read_answers(csv, None, ",")
    assert len(answers) == 4
    assert len(dropped) == 1


def test_retest_uses_new_run_dir(tmp_path: Path) -> None:
    first, _ = run(SURVEY, tmp_path, "real")
    second, result = run(SURVEY, tmp_path, "real")
    assert first != second
    assert first.exists() and second.exists()
    assert (second / "survey.csv").exists()
    assert any("respondents" in w for w in result["warnings"])


def test_simulated_survey_is_labelled(tmp_path: Path) -> None:
    run_dir, result = run(SURVEY, tmp_path, "simulated")
    assert json.loads((run_dir / "pricing.json").read_text())["evidence"] == "simulated"
    assert any("cannot validate" in w for w in result["warnings"])


def test_cli_comma_decimals(tmp_path: Path) -> None:
    csv = tmp_path / "s.csv"
    csv.write_text("too_cheap;cheap;expensive;too_expensive\n5,5;10;20;30\n10;15;25;35,5\n")
    args = [str(csv), "--evidence", "real", "--base", str(tmp_path), "--delimiter", ";"]
    assert main(args) == 2
    assert main([*args, "--decimal", "comma"]) == 0
