---
name: write-loop-log
description: ループの経路（なぜ/何を/完了条件、手順、結果）を loop_logger で記録し trajectory.md を再生成する。各ループの宣言時・手順実行時・完了時に使う。
---

# write-loop-log

ループ経路を後から再構築できる形で記録する手順。正は追記専用 JSONL（`docs/loops/loop-log.jsonl`、手編集禁止）。

## コマンド

```
# 着手前: 宣言（なぜ / 何を / 完了条件）
python3 tools/loop_logger.py declare --loop <id> --purpose <なぜ> --intent <何を> --done <完了条件>

# 作業中: 手順を1つずつ（した事 + 理由）
python3 tools/loop_logger.py step --loop <id> --action <した事> --why <理由>

# 検証: 実行コマンドと終了コード
python3 tools/loop_logger.py cmd --loop <id> --cmd "python3 -m pytest -q" --code 0

# 変更ファイル（明示 or git から自動取得）
python3 tools/loop_logger.py files --loop <id> --paths a.py b.py
python3 tools/loop_logger.py files --loop <id> --from-git

# 完了: 結果
python3 tools/loop_logger.py result --loop <id> --status pass|fail --note <補足>

# 表示用 Markdown を再生成
python3 tools/loop_logger.py render
```

## 規約

- `<id>` は `loop-0001` のような連番。`docs/loops/loop-log.jsonl` の末尾で次番号を確認する。
- declare は着手前に書く。完了してから後付けで書かない（経路の意味が薄れる）。
- step は「何をしたか」だけでなく「なぜ」を必ず添える。
- 作業したら必ず result まで書く。Stop hook（`.claude/hooks/loop_log_reminder.py`）が記録漏れを促す。
- `render` 後、`docs/loops/trajectory.md` を人間レビュー用に共有してよい。
