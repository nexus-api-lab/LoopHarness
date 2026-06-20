"""End-to-End テンプレ検証。

「このフォルダをコピー → loop_init → ループを1周」が、コピー先で実際に動くことを
subprocess で通して保証する。機構（CLAUDE.md / tools / .claude）がコピー後も
自己完結して動くことの回帰テスト。

注: コピー先で `pytest` を再帰実行はしない（このテスト自身を呼び戻し無限再帰になるため）。
代わりに各ツールを実コマンドとして直接叩いて検証する。
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PY = sys.executable

# コピーする「再利用する機構」（プロジェクト固有の docs/・tests/ は持ち込まない）
MACHINERY_FILES = ["CLAUDE.md", "README.md", ".gitignore"]
MACHINERY_DIRS = ["tools", ".claude"]


def _copy_machinery(dst: Path) -> None:
    for name in MACHINERY_FILES:
        src = REPO / name
        if src.exists():
            shutil.copy(src, dst / name)
    for d in MACHINERY_DIRS:
        shutil.copytree(REPO / d, dst / d,
                        ignore=shutil.ignore_patterns("__pycache__"))


def _run(args, cwd, stdin=None):
    return subprocess.run([PY, *args], cwd=cwd, input=stdin,
                          capture_output=True, text=True, timeout=60)


def test_copied_template_runs_a_full_loop(tmp_path):
    proj = tmp_path / "proj"
    proj.mkdir()
    _copy_machinery(proj)

    # 1) 初期化: docs/ が生成され、プロジェクト名が入る
    r = _run(["tools/loop_init.py", "--project", "E2E Demo", "--date", "2026-06-20"], proj)
    assert r.returncode == 0, r.stderr
    assert "E2E Demo" in (proj / "docs/loop-state.md").read_text(encoding="utf-8")
    assert (proj / "docs/loops/loop-log.jsonl").read_text(encoding="utf-8") == ""

    # 2) ロガーで1ループ分（declare→step→cmd→files→result→render）
    log_cmds = [
        ["declare", "--loop", "loop-0001", "--purpose", "p", "--intent", "i", "--done", "d"],
        ["step", "--loop", "loop-0001", "--action", "実装した", "--why", "必要だから"],
        ["cmd", "--loop", "loop-0001", "--cmd", "echo hi", "--code", "0"],
        ["files", "--loop", "loop-0001", "--paths", "feature.py"],
        ["result", "--loop", "loop-0001", "--status", "pass", "--note", "完了"],
        ["render"],
    ]
    for c in log_cmds:
        rr = _run(["tools/loop_logger.py", *c], proj)
        assert rr.returncode == 0, f"{c}: {rr.stderr}"

    # 3) 経路が正しく残る
    raw = (proj / "docs/loops/loop-log.jsonl").read_text(encoding="utf-8")
    events = [json.loads(line) for line in raw.splitlines() if line.strip()]
    assert len(events) == 5  # declare/step/cmd/files/result（render は記録しない）
    traj = (proj / "docs/loops/trajectory.md").read_text(encoding="utf-8")
    for needle in ("loop-0001", "✅ pass", "### 検証", "echo hi", "### 変更ファイル", "feature.py"):
        assert needle in traj, f"trajectory に {needle} が無い"

    # 4) 記録忘れ防止 hook は非gitディレクトリでも安全に exit 0
    hook = _run([".claude/hooks/loop_log_reminder.py"], proj, stdin='{"stop_hook_active": false}')
    assert hook.returncode == 0, hook.stderr

    # 5) init の安全策: 履歴ありで再実行すると --force 無しは中止
    r2 = _run(["tools/loop_init.py", "--project", "X", "--date", "2026-06-20"], proj)
    assert r2.returncode == 1
    assert "中止" in r2.stderr

    # 6) --force なら再初期化でき、履歴が空に戻る
    r3 = _run(["tools/loop_init.py", "--project", "X", "--date", "2026-06-20", "--force"], proj)
    assert r3.returncode == 0
    assert (proj / "docs/loops/loop-log.jsonl").read_text(encoding="utf-8") == ""


def test_machinery_survives_but_docs_reset(tmp_path):
    """コピー後 init で、機構は残りプロジェクト状態だけ作り直されること。"""
    proj = tmp_path / "proj"
    proj.mkdir()
    _copy_machinery(proj)
    _run(["tools/loop_init.py", "--project", "Keep", "--date", "2026-06-20"], proj)

    # 機構は存在
    for p in ["tools/loop_logger.py", "tools/loop_init.py",
              ".claude/settings.json", ".claude/skills/triage-loop/SKILL.md", "CLAUDE.md"]:
        assert (proj / p).exists(), f"機構 {p} が失われた"
    # プロジェクト状態は新規
    assert "Keep" in (proj / "docs/loop-state.md").read_text(encoding="utf-8")
