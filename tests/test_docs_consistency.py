"""ドキュメント整合テスト: README が参照するツールパスが実在することを保証する。"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def test_readme_exists():
    assert (REPO / "README.md").exists()


def test_referenced_tool_paths_exist():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    # `tools/xxx.py` や `.claude/...` の形のパス参照を抽出
    refs = set(re.findall(r"`((?:tools|\.claude|docs)/[\w./-]+)`", readme))
    # ディレクトリ参照（末尾 /）と loop-log/trajectory は生成物なので除外
    skip = {"docs/loops/loop-log.jsonl", "docs/loops/trajectory.md"}
    missing = [
        r for r in refs
        if not r.endswith("/") and r not in skip and not (REPO / r).exists()
    ]
    assert not missing, f"README が参照するが存在しないパス: {missing}"


def test_readme_lists_all_skills():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for skill in ("triage-loop", "fix-small-issue", "verify-loop", "write-loop-log"):
        assert skill in readme, f"README に {skill} の記載が無い"
