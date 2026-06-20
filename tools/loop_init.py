#!/usr/bin/env python3
"""新規プロジェクト初期化（テンプレ運用）。

このリポジトリは「ループ駆動開発テンプレート」である。
コピー（または GitHub の Use this template）して使い始めるとき、本コマンドで
プロジェクト固有の状態（docs/）だけを真っさらに再生成する。

再利用する機構には触れない:
  - CLAUDE.md（ループ運用マニュアル）
  - tools/ , .claude/（ロガー・hook 等）

リセットする（プロジェクト固有）:
  - docs/ の状態管理ファイル5種
  - docs/loops/loop-log.jsonl（空に）, docs/loops/trajectory.md（空を再生成）

安全策: 既存の loop-log.jsonl に記録があれば、--force 無しでは中止する。
"""

from __future__ import annotations

import argparse
import sys
from datetime import date as _date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loop_logger  # noqa: E402  (空の trajectory 生成を DRY に再利用)

LOG_REL = "docs/loops/loop-log.jsonl"
TRAJECTORY_REL = "docs/loops/trajectory.md"


def scaffold(project: str, date: str) -> dict[str, str]:
    """生成するファイルの {相対パス: 中身} を返す純関数。"""
    p, d = project, date
    files = {
        "docs/loop-state.md": f"""# loop-state — {p}

現在の状態、実行中のループ、未解決リスク、次に推奨する行動を記録する。

## プロジェクト

- 名前: {p}
- 初期化日: {d}

## 現在の状態

- 初期化直後。最初のループは未実行。

## 実行中のループ

なし

## 未解決リスク

- なし

## 次に推奨する行動

1. `docs/triage.md` に最初の作業候補を登録する
2. 最も小さく検証可能なタスクを1つ選びループを開始する
""",
        "docs/triage.md": f"""# triage — {p}

作業候補を、価値・リスク・工数・検証しやすさで整理する。スコアは 1〜5。
`検証しやすさ` が高く `リスク` が低いものを優先する。

| id | 候補 | 価値 | リスク | 工数 | 検証しやすさ | メモ |
|----|------|------|--------|------|--------------|------|

## 次に着手する候補

未決定。
""",
        "docs/experiment-log.md": f"""# experiment-log — {p}

各ループの実行結果を記録する。何を試し、何を変更し、何が失敗し、何が通ったかを書く。
""",
        "docs/architecture.md": f"""# architecture — {p}

現在理解しているシステム構成を記録する。

## 現状

未記入。最初の実装ループ後に、モジュール構成・依存・データフローを記録する。
""",
        "docs/decisions.md": f"""# decisions — {p}

重要な意思決定と理由を短く記録する（ADR形式に近い形）。
""",
        LOG_REL: "",
        TRAJECTORY_REL: loop_logger.render_markdown([]),
    }
    return files


def _has_loop_history(root: Path) -> bool:
    log = root / LOG_REL
    return log.exists() and log.read_text(encoding="utf-8").strip() != ""


def write_scaffold(root: Path, project: str, date: str, force: bool = False) -> list[str]:
    """scaffold を root 配下に書き出す。書いたパスを返す。

    既存ループ履歴があり force=False なら ValueError。
    """
    if _has_loop_history(root) and not force:
        raise ValueError(
            f"{root/LOG_REL} に既存のループ記録があります。"
            "上書きするには --force を付けてください。"
        )
    written: list[str] = []
    for rel, content in scaffold(project, date).items():
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(content, encoding="utf-8")
        written.append(rel)
    return written


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="ループ駆動テンプレートの新規プロジェクト初期化")
    p.add_argument("--project", required=True, help="プロジェクト名")
    p.add_argument("--root", type=Path, default=Path("."), help="プロジェクトルート")
    p.add_argument("--date", default=None, help="初期化日 YYYY-MM-DD（既定: 今日）")
    p.add_argument("--force", action="store_true", help="既存ループ記録があっても上書き")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    date = args.date or _date.today().isoformat()
    try:
        written = write_scaffold(args.root, args.project, date, force=args.force)
    except ValueError as e:
        print(f"中止: {e}", file=sys.stderr)
        return 1
    print(f"初期化しました: {args.project} ({date})")
    for rel in written:
        print(f"  - {rel}")
    print("\n次: docs/triage.md に最初の作業候補を登録し、ループを開始してください。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
