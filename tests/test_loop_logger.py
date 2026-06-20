"""loop_logger の自己検証テスト。

実ファイル（docs/loops/）には触れず、tmp_path 上で完結させる。
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import loop_logger as ll  # noqa: E402


def test_append_and_read_roundtrip(tmp_path):
    log = tmp_path / "log.jsonl"
    ll.append_event(log, "loop-1", "declare", ts="2026-06-20T00:00:00+00:00",
                    purpose="p", intent="i", done="d")
    events = ll.read_events(log)
    assert len(events) == 1
    assert events[0] == {"ts": "2026-06-20T00:00:00+00:00", "loop": "loop-1",
                         "kind": "declare", "purpose": "p", "intent": "i", "done": "d"}


def test_read_missing_file_returns_empty(tmp_path):
    assert ll.read_events(tmp_path / "nope.jsonl") == []


def test_append_is_append_only(tmp_path):
    log = tmp_path / "log.jsonl"
    ll.append_event(log, "loop-1", "step", action="a1")
    ll.append_event(log, "loop-1", "step", action="a2")
    assert len(ll.read_events(log)) == 2


def test_none_fields_are_dropped(tmp_path):
    log = tmp_path / "log.jsonl"
    ll.append_event(log, "loop-1", "step", action="a", why=None)
    assert "why" not in ll.read_events(log)[0]


def test_result_rejects_bad_status(tmp_path):
    log = tmp_path / "log.jsonl"
    with pytest.raises(ValueError):
        ll.append_event(log, "loop-1", "result", status="maybe")


def test_empty_loop_id_rejected(tmp_path):
    with pytest.raises(ValueError):
        ll.append_event(tmp_path / "log.jsonl", "", "step", action="a")


def test_fold_preserves_first_seen_order():
    events = [
        {"loop": "b", "kind": "declare", "purpose": "pb"},
        {"loop": "a", "kind": "declare", "purpose": "pa"},
        {"loop": "b", "kind": "step", "action": "x"},
    ]
    views = ll.fold(events)
    assert [v.loop for v in views] == ["b", "a"]


def test_fold_last_declare_and_result_win():
    events = [
        {"loop": "l", "kind": "declare", "purpose": "first", "intent": "i", "done": "d"},
        {"loop": "l", "kind": "declare", "purpose": "second", "intent": "i", "done": "d"},
        {"loop": "l", "kind": "result", "status": "fail"},
        {"loop": "l", "kind": "result", "status": "pass"},
    ]
    v = ll.fold(events)[0]
    assert v.purpose == "second"
    assert v.status == "pass"


def test_render_contains_declaration_and_status():
    events = [
        {"loop": "loop-9", "kind": "declare", "purpose": "なぜX",
         "intent": "何をするY", "done": "完了Z"},
        {"loop": "loop-9", "kind": "step", "action": "実装した", "why": "必要だから",
         "ts": "2026-06-20T01:00:00+00:00"},
        {"loop": "loop-9", "kind": "result", "status": "pass", "note": "全テスト緑"},
    ]
    md = ll.render_markdown(events)
    assert "## loop-9  ✅ pass" in md
    assert "🎯 なぜ: なぜX" in md
    assert "🛠 何をする: 何をするY" in md
    assert "✅ 完了条件: 完了Z" in md
    assert "1. 実装した — 必要だから" in md
    assert "全テスト緑" in md


def test_render_empty_message():
    assert "まだループの記録がありません" in ll.render_markdown([])


def test_render_banner_uses_python3():
    # python3-only 環境で copy-paste しても動くこと
    md = ll.render_markdown([])
    assert "python3 tools/loop_logger.py render" in md
    assert "`python tools/loop_logger.py render`" not in md


def test_render_in_progress_icon():
    md = ll.render_markdown([{"loop": "l", "kind": "declare", "purpose": "p"}])
    assert "⏳ 進行中" in md


def test_render_to_file_roundtrips(tmp_path):
    log = tmp_path / "log.jsonl"
    out = tmp_path / "sub" / "trajectory.md"
    ll.append_event(log, "l", "declare", purpose="p", intent="i", done="d")
    text = ll.render_to_file(log, out)
    assert out.read_text(encoding="utf-8") == text
    assert "## l" in text


def test_cli_full_flow(tmp_path, capsys):
    log = tmp_path / "log.jsonl"
    out = tmp_path / "trajectory.md"
    ll.main(["--log", str(log), "declare", "--loop", "loop-cli",
             "--purpose", "p", "--intent", "i", "--done", "d"])
    ll.main(["--log", str(log), "step", "--loop", "loop-cli", "--action", "did", "--why", "because"])
    ll.main(["--log", str(log), "result", "--loop", "loop-cli", "--status", "pass", "--note", "ok"])
    ll.main(["--log", str(log), "render", "--out", str(out)])
    md = out.read_text(encoding="utf-8")
    assert "loop-cli" in md and "✅ pass" in md
    # JSONL は3イベント
    assert len(ll.read_events(log)) == 3
