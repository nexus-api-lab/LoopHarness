"""loop_guard の自己検証テスト。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import loop_guard as lg  # noqa: E402


def test_parse_porcelain_basic():
    text = " M tools/loop_logger.py\n?? newfile.py\nA  docs/loops/loop-log.jsonl\n"
    assert lg.parse_porcelain(text) == [
        "tools/loop_logger.py", "newfile.py", "docs/loops/loop-log.jsonl",
    ]


def test_parse_porcelain_rename_takes_new_name():
    assert lg.parse_porcelain("R  old.py -> new.py\n") == ["new.py"]


def test_parse_porcelain_quoted_path():
    assert lg.parse_porcelain(' M "a b.py"\n') == ["a b.py"]


def test_parse_porcelain_empty():
    assert lg.parse_porcelain("\n  \n") == []


def test_reminder_when_code_changed_without_log():
    msg = lg.evaluate(["tools/loop_logger.py"], stop_hook_active=False)
    assert msg is not None
    assert "tools/loop_logger.py" in msg
    assert "loop_logger.py result" in msg


def test_no_reminder_when_log_touched():
    changed = ["tools/loop_logger.py", lg.LOG_PATH]
    assert lg.evaluate(changed, stop_hook_active=False) is None


def test_no_reminder_when_only_log_and_trajectory():
    changed = [lg.LOG_PATH, "docs/loops/trajectory.md"]
    assert lg.evaluate(changed, stop_hook_active=False) is None


def test_no_reminder_when_nothing_changed():
    assert lg.evaluate([], stop_hook_active=False) is None


def test_no_reminder_when_already_active():
    # 二重ブロック防止: 既に一度走っていれば None
    assert lg.evaluate(["tools/x.py"], stop_hook_active=True) is None


def test_reminder_truncates_long_list():
    changed = [f"f{i}.py" for i in range(12)]
    msg = lg.evaluate(changed, stop_hook_active=False)
    assert "他4件" in msg
