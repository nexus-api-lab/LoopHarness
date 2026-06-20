"""loop_init の自己検証テスト。実ファイルには触れず tmp_path で完結。"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import loop_init as li  # noqa: E402


def test_scaffold_has_all_files_and_project_name():
    files = li.scaffold("MyApp", "2026-06-20")
    expected = {
        "docs/loop-state.md", "docs/triage.md", "docs/experiment-log.md",
        "docs/architecture.md", "docs/decisions.md",
        "docs/loops/loop-log.jsonl", "docs/loops/trajectory.md",
    }
    assert set(files) == expected
    assert "MyApp" in files["docs/loop-state.md"]
    assert "2026-06-20" in files["docs/loop-state.md"]


def test_scaffold_loop_log_is_empty():
    assert li.scaffold("X", "2026-06-20")["docs/loops/loop-log.jsonl"] == ""


def test_scaffold_trajectory_is_rendered_empty():
    traj = li.scaffold("X", "2026-06-20")["docs/loops/trajectory.md"]
    assert "まだループの記録がありません" in traj


def test_write_scaffold_creates_files(tmp_path):
    written = li.write_scaffold(tmp_path, "Proj", "2026-06-20")
    assert (tmp_path / "docs/loop-state.md").exists()
    assert (tmp_path / "docs/loops/loop-log.jsonl").read_text(encoding="utf-8") == ""
    assert "docs/decisions.md" in written


def test_write_scaffold_refuses_existing_history(tmp_path):
    log = tmp_path / li.LOG_REL
    log.parent.mkdir(parents=True)
    log.write_text('{"loop":"loop-1","kind":"declare"}\n', encoding="utf-8")
    with pytest.raises(ValueError):
        li.write_scaffold(tmp_path, "Proj", "2026-06-20")


def test_write_scaffold_force_overwrites_history(tmp_path):
    log = tmp_path / li.LOG_REL
    log.parent.mkdir(parents=True)
    log.write_text('{"loop":"loop-1","kind":"declare"}\n', encoding="utf-8")
    li.write_scaffold(tmp_path, "Proj", "2026-06-20", force=True)
    assert log.read_text(encoding="utf-8") == ""


def test_empty_log_is_not_blocking(tmp_path):
    log = tmp_path / li.LOG_REL
    log.parent.mkdir(parents=True)
    log.write_text("\n  \n", encoding="utf-8")  # 空白のみ → 履歴なし扱い
    li.write_scaffold(tmp_path, "Proj", "2026-06-20")  # 例外が出なければOK


def test_cli_main_on_tmp(tmp_path, capsys):
    rc = li.main(["--project", "CliApp", "--root", str(tmp_path), "--date", "2026-06-20"])
    assert rc == 0
    assert "CliApp" in capsys.readouterr().out
    assert (tmp_path / "docs/triage.md").exists()


def test_cli_main_refuses_without_force(tmp_path, capsys):
    log = tmp_path / li.LOG_REL
    log.parent.mkdir(parents=True)
    log.write_text('{"loop":"l","kind":"declare"}\n', encoding="utf-8")
    rc = li.main(["--project", "X", "--root", str(tmp_path), "--date", "2026-06-20"])
    assert rc == 1
    assert "中止" in capsys.readouterr().err
