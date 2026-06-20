#!/usr/bin/env python3
"""ループ経路ロガー (event-sourced)。

各ループの「宣言 → 手順 → 結果」を追記専用 JSONL に記録し、
そこから人間可読の trajectory.md を再生成する。

- 正の情報源: JSONL（追記専用イベントログ。手で編集しない）
- 表示用: render で再生成する Markdown

設計意図:
- declare = 着手前の宣言（なぜ / 何をする / 完了条件）。経路の「目的」を残す。
- step    = 手順（何をした + なぜ）。経路の「足跡」を残す。
- result  = 結末（pass / fail + 補足）。

イベントは決して書き換えない。render はイベントを畳んで現在の見え方を作るだけ。
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

# リポジトリ標準の保存先
DEFAULT_LOG = Path("docs/loops/loop-log.jsonl")
DEFAULT_TRAJECTORY = Path("docs/loops/trajectory.md")

VALID_STATUS = ("pass", "fail")

STATUS_ICON = {"pass": "✅", "fail": "❌", None: "⏳"}


@dataclass(frozen=True)
class LoopView:
    """1ループ分のイベントを畳んだ表示用ビュー。"""

    loop: str
    purpose: str | None
    intent: str | None
    done: str | None
    steps: list[dict]
    status: str | None
    result_note: str | None


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def append_event(log_path: Path, loop: str, kind: str, ts: str | None = None, **fields) -> dict:
    """イベントを1件、追記専用で書き込む。書いたイベントを返す。"""
    if not loop:
        raise ValueError("loop id は必須です")
    if kind == "result":
        status = fields.get("status")
        if status not in VALID_STATUS:
            raise ValueError(f"status は {VALID_STATUS} のいずれか。受け取り: {status!r}")

    event = {"ts": ts or _now_iso(), "loop": loop, "kind": kind}
    event.update({k: v for k, v in fields.items() if v is not None})

    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event


def read_events(log_path: Path) -> list[dict]:
    """JSONL を読み、イベントの配列を返す。空行は無視。"""
    if not log_path.exists():
        return []
    events: list[dict] = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            events.append(json.loads(line))
    return events


def fold(events: list[dict]) -> list[LoopView]:
    """イベント列を初出順のループビュー列に畳む。

    declare が複数あれば最後を採用、step は全件、result は最後を採用。
    """
    order: list[str] = []
    acc: dict[str, dict] = {}
    for ev in events:
        loop = ev.get("loop")
        if loop is None:
            continue
        if loop not in acc:
            acc[loop] = {"purpose": None, "intent": None, "done": None,
                         "steps": [], "status": None, "result_note": None}
            order.append(loop)
        cur = acc[loop]
        kind = ev.get("kind")
        if kind == "declare":
            cur["purpose"] = ev.get("purpose", cur["purpose"])
            cur["intent"] = ev.get("intent", cur["intent"])
            cur["done"] = ev.get("done", cur["done"])
        elif kind == "step":
            cur["steps"].append({"action": ev.get("action", ""),
                                 "why": ev.get("why"), "ts": ev.get("ts", "")})
        elif kind == "result":
            cur["status"] = ev.get("status", cur["status"])
            cur["result_note"] = ev.get("note", cur["result_note"])

    return [LoopView(loop=l, **acc[l]) for l in order]


def render_markdown(events: list[dict]) -> str:
    """ループビュー列から trajectory.md の中身を組み立てる（純関数）。"""
    views = fold(events)
    out: list[str] = [
        "# Loop Trajectory",
        "",
        "_自動生成: `python3 tools/loop_logger.py render`。手で編集しない（正は loop-log.jsonl）。_",
        "",
    ]
    if not views:
        out.append("_まだループの記録がありません。_")
        return "\n".join(out) + "\n"

    for v in views:
        icon = STATUS_ICON.get(v.status, "⏳")
        status_label = v.status or "進行中"
        out.append(f"## {v.loop}  {icon} {status_label}")
        out.append("")
        out.append(f"- 🎯 なぜ: {v.purpose or '—'}")
        out.append(f"- 🛠 何をする: {v.intent or '—'}")
        out.append(f"- ✅ 完了条件: {v.done or '—'}")
        out.append("")
        if v.steps:
            out.append("### 手順")
            for i, s in enumerate(v.steps, 1):
                why = f" — {s['why']}" if s.get("why") else ""
                ts = f"  _{s['ts']}_" if s.get("ts") else ""
                out.append(f"{i}. {s['action']}{why}{ts}")
            out.append("")
        if v.status is not None:
            note = f" — {v.result_note}" if v.result_note else ""
            out.append(f"### 結果\n{icon} {v.status}{note}")
            out.append("")

    return "\n".join(out).rstrip() + "\n"


def render_to_file(log_path: Path, out_path: Path) -> str:
    text = render_markdown(read_events(log_path))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return text


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="ループ経路ロガー")
    p.add_argument("--log", type=Path, default=DEFAULT_LOG, help="JSONL ログのパス")
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("declare", help="着手前の宣言を記録")
    d.add_argument("--loop", required=True)
    d.add_argument("--purpose", required=True, help="なぜ")
    d.add_argument("--intent", required=True, help="何をする")
    d.add_argument("--done", required=True, help="完了条件")

    s = sub.add_parser("step", help="手順を記録")
    s.add_argument("--loop", required=True)
    s.add_argument("--action", required=True)
    s.add_argument("--why", default=None)

    r = sub.add_parser("result", help="結果を記録")
    r.add_argument("--loop", required=True)
    r.add_argument("--status", required=True, choices=VALID_STATUS)
    r.add_argument("--note", default=None)

    rd = sub.add_parser("render", help="trajectory.md を再生成")
    rd.add_argument("--out", type=Path, default=DEFAULT_TRAJECTORY)

    sub.add_parser("show", help="trajectory を標準出力へ")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    log: Path = args.log

    if args.cmd == "declare":
        append_event(log, args.loop, "declare", purpose=args.purpose,
                     intent=args.intent, done=args.done)
        print(f"declared {args.loop}")
    elif args.cmd == "step":
        append_event(log, args.loop, "step", action=args.action, why=args.why)
        print(f"step logged for {args.loop}")
    elif args.cmd == "result":
        append_event(log, args.loop, "result", status=args.status, note=args.note)
        print(f"result {args.status} for {args.loop}")
    elif args.cmd == "render":
        render_to_file(log, args.out)
        print(f"rendered -> {args.out}")
    elif args.cmd == "show":
        print(render_markdown(read_events(log)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
