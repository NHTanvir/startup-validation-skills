from pathlib import Path

from validate_skills import ROOT, check_skill, main


def test_skills_validate() -> None:
    folders = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    assert len(folders) == 8
    for folder in folders:
        assert check_skill(folder) == []
    assert main([]) == 0


def test_bad_skill_detected(tmp_path: Path) -> None:
    folder = tmp_path / "bad-skill"
    folder.mkdir()
    (folder / "SKILL.md").write_text("---\nname: other\ndescription: short\n---\n[x](missing.md)\n")
    problems = check_skill(folder)
    assert any("folder name" in p for p in problems)
    assert any("description" in p for p in problems)
    assert any("broken link" in p for p in problems)
    assert any("When to use" in p for p in problems)
