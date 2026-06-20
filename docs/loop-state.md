# loop-state

現在の状態、実行中のループ、未解決リスク、次に推奨する行動を記録する。

## 現在の状態

- リポジトリ: **ループ駆動開発テンプレート一式が完成**（init + skills + README + 経路ロガー + hook）
- 目的: LoopHarness — ループ駆動開発の再利用テンプレ（詳細は `README.md` / `CLAUDE.md`）
- 直近ループ: `loop-0009` — End-to-End テンプレ検証（再実行可能なE2Eテスト）
- テスト: `python3 -m pytest -q` → 50 passed

## ロガーの使い方（重要）

各ループで経路を残すには:

```
python3 tools/loop_logger.py declare --loop <id> --purpose <なぜ> --intent <何を> --done <完了条件>
python3 tools/loop_logger.py step    --loop <id> --action <した事> --why <理由>
python3 tools/loop_logger.py cmd     --loop <id> --cmd "python3 -m pytest -q" --code 0
python3 tools/loop_logger.py files   --loop <id> --from-git
python3 tools/loop_logger.py result  --loop <id> --status pass|fail --note <補足>
python3 tools/loop_logger.py render   # docs/loops/trajectory.md を再生成
```

正は `docs/loops/loop-log.jsonl`（追記専用・手編集禁止）。`trajectory.md` は再生成物。

## 実行中のループ

なし（loop-0002 完了）

## 未解決リスク

- skills（`.claude/skills/`）とhooks（`.claude/settings.json`）は未実装
- explorer / implementer / verifier subagent は未定義
- 検証対象となるプロダクトコードがまだ無いため、ループの「検証」段階が弱い

## 次に推奨する行動

1. 最初の小さなプロダクト課題を定義し `docs/triage.md` に登録する
2. もしくは `.claude/skills/` と hooks を整備してループ基盤を強化する
