"""skill 構造テスト: 全 SKILL.md が必須 frontmatter を持つことを検証する。"""

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO / ".claude" / "skills"

EXPECTED_SKILLS = {"triage-loop", "fix-small-issue", "verify-loop", "write-loop-log"}


def parse_frontmatter(text: str) -> dict:
    """先頭の --- ... --- ブロックから key: value を素朴に取り出す。"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fm = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def skill_files() -> list[Path]:
    return sorted(SKILLS_DIR.glob("*/SKILL.md"))


def test_expected_skills_present():
    found = {p.parent.name for p in skill_files()}
    assert EXPECTED_SKILLS <= found, f"不足: {EXPECTED_SKILLS - found}"


@pytest.mark.parametrize("skill_path", skill_files(), ids=lambda p: p.parent.name)
def test_skill_has_required_frontmatter(skill_path):
    fm = parse_frontmatter(skill_path.read_text(encoding="utf-8"))
    assert fm.get("name"), f"{skill_path}: name が無い"
    assert fm.get("description"), f"{skill_path}: description が無い"
    # ディレクトリ名と name 一致
    assert fm["name"] == skill_path.parent.name


def test_parse_frontmatter_handles_no_frontmatter():
    assert parse_frontmatter("# just markdown\n") == {}
