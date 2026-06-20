#!/usr/bin/env python3
"""Stop hook: ループ経路の記録忘れを促す。

Claude Code が応答を終えるときに走る。コード/状態ファイルを変更したのに
loop-log.jsonl が未更新なら、exit 2 + stderr で Claude に記録を促す。

判定は tools/loop_guard.evaluate（純関数）に委譲し、ここは IO のみ。
失敗時は安全側に倒して exit 0（ブロックしない）。
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}
    stop_hook_active = bool(payload.get("stop_hook_active", False))

    try:
        import loop_guard

        out = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=REPO, capture_output=True, text=True, timeout=10,
        )
        if out.returncode != 0:
            return 0  # git リポジトリでない等 → 何もしない
        changed = loop_guard.parse_porcelain(out.stdout)
        message = loop_guard.evaluate(changed, stop_hook_active)
    except Exception:
        return 0

    if message:
        print(message, file=sys.stderr)
        return 2  # Stop をブロックし、stderr を Claude に返す
    return 0


if __name__ == "__main__":
    sys.exit(main())
