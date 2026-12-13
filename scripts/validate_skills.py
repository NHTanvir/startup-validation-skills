"""Check every skill folder and keep dist/AGENTS.block.md in sync."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ("## When to use", "## Inputs", "## Steps", "## Output path", "## Never")
TOKEN_BUDGET = 3000
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK = re.compile(r"\]\(([^)#\s]+)")


def frontmatter(text: str) -> dict[str, str] | None:
    """Parse simple `key: value` frontmatter; None if it is missing."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    fields = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields


def check_skill(folder: Path) -> list[str]:
    """Return problems for one skill folder."""
    path = folder / "SKILL.md"
    if not path.exists():
        return [f"{folder.name}: SKILL.md is missing"]
    text = path.read_text(encoding="utf-8")
    meta = frontmatter(text)
    if meta is None:
        return [f"{folder.name}: frontmatter is missing"]
    problems = []
    name = meta.get("name", "")
    if name != folder.name:
        problems.append(f"{folder.name}: name {name!r} must equal the folder name")
    if not NAME.match(name):
        problems.append(f"{folder.name}: name must be lowercase kebab-case")
    description = meta.get("description", "")
    if not 20 <= len(description) <= 1024:
        problems.append(f"{folder.name}: description must be 20-1024 characters")
    for section in SECTIONS:
        if section not in text:
            problems.append(f"{folder.name}: missing section {section!r}")
    if len(text) / 4 > TOKEN_BUDGET:
        problems.append(f"{folder.name}: about {len(text) // 4} tokens, over the {TOKEN_BUDGET} budget")
    for target in LINK.findall(text):
        if "://" not in target and not (folder / target).exists():
            problems.append(f"{folder.name}: broken link {target}")
    return problems


def agents_block(skills_dir: Path) -> str:
    """Build the AGENTS.md block that lists every skill."""
    lines = [
        "<!-- startup-validation-skills: start -->",
        "## Startup validation skills",
        "",
        "Read the matching `skills/<name>/SKILL.md` before acting. Work happens in `validation/`.",
        "",
    ]
    for folder in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        meta = frontmatter((folder / "SKILL.md").read_text(encoding="utf-8")) or {}
        lines.append(f"- `{folder.name}`: {meta.get('description', '')}")
    lines += ["", "<!-- startup-validation-skills: end -->", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--write-agents", action="store_true", help="regenerate dist/AGENTS.block.md")
    args = parser.parse_args(argv)
    skills_dir = args.root / "skills"
    folders = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    problems = [p for folder in folders for p in check_skill(folder)]
    block_path = args.root / "dist" / "AGENTS.block.md"
    if not problems:
        block = agents_block(skills_dir)
        if args.write_agents:
            block_path.parent.mkdir(exist_ok=True)
            block_path.write_text(block, encoding="utf-8")
        elif not block_path.exists() or block_path.read_text(encoding="utf-8") != block:
            problems.append("dist/AGENTS.block.md is stale; run with --write-agents")
    for problem in problems:
        print(f"error: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"ok: {len(folders)} skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
