#!/usr/bin/env python3
"""ループ衛生チェック。

「コードや状態ファイルを変更したのに、ループ経路ロガー
(docs/loops/loop-log.jsonl) を更新していない」状態を検出し、
終了前にリマインドする。

判定ロジック(evaluate)は純関数で、IO もシェルも触らない。
git や stdin の扱いは hook 側(.claude/hooks/loop_log_reminder.py)が担う。
"""

from __future__ import annotations

LOG_PATH = "docs/loops/loop-log.jsonl"

# 変更されていてもループ記録とみなさない（=記録対象になり得る実作業）パスかどうかは
# 「loop-log.jsonl 以外はすべて作業」とみなす単純な方針。trajectory.md は再生成物なので除外。
_IGNORED = {LOG_PATH, "docs/loops/trajectory.md"}


def parse_porcelain(text: str) -> list[str]:
    """`git status --porcelain` の出力をパスの配列にする。リネームは新名を採用。"""
    paths: list[str] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        path = line[3:].strip()
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        # クォート除去（空白入りパスを git がクォートする場合）
        if path.startswith('"') and path.endswith('"'):
            path = path[1:-1]
        paths.append(path)
    return paths


def evaluate(changed_paths: list[str], stop_hook_active: bool) -> str | None:
    """リマインドが必要なら本文を、不要なら None を返す。

    - stop_hook_active が True（既に一度ブロック済み）なら何もしない。
    - loop-log.jsonl 以外に変更があり、かつ loop-log.jsonl が未変更ならリマインド。
    """
    if stop_hook_active:
        return None

    work = [p for p in changed_paths if p not in _IGNORED]
    log_touched = LOG_PATH in changed_paths

    if work and not log_touched:
        listed = ", ".join(sorted(work)[:8])
        more = "" if len(work) <= 8 else f" 他{len(work) - 8}件"
        return (
            "ループ経路が未記録です。変更: " + listed + more + "\n"
            "終了前に記録してください:\n"
            "  python3 tools/loop_logger.py step   --loop <id> --action <した事> --why <理由>\n"
            "  python3 tools/loop_logger.py result --loop <id> --status pass|fail --note <補足>\n"
            "  python3 tools/loop_logger.py render"
        )
    return None
