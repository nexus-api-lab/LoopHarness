# architecture

現在理解しているシステム構成を記録する。

## 位置づけ

このリポジトリは **ループ駆動開発テンプレート**。再利用する「ループ機構」と、
プロジェクト固有の「状態」を分離している。使い方は `README.md`。

## 構成要素

### 再利用する機構（コピーしても残す）

- `CLAUDE.md` — ループ運用マニュアル（単一の正）
- `tools/loop_logger.py` — ループ経路ロガー（event-sourced。declare/step/result → JSONL → trajectory.md）
- `tools/loop_guard.py` — ループ衛生判定（純関数 `evaluate`）
- `tools/loop_init.py` — 新規プロジェクト初期化（`docs/` 状態の再生成）
- `.claude/hooks/loop_log_reminder.py` — Stop hook（記録忘れを促す。判定は loop_guard に委譲）
- `.claude/settings.json` — hook 登録
- `.claude/skills/` — triage-loop / fix-small-issue / verify-loop / write-loop-log
- `tests/` — メタ機構の自己検証テスト

### プロジェクト固有の状態（init で再生成）

- `docs/loop-state.md` — 現在地・実行中ループ・リスク・次の行動
- `docs/triage.md` — 作業候補（価値/リスク/工数/検証しやすさ）
- `docs/experiment-log.md` — 各ループの結果
- `docs/architecture.md` — 構成（このファイル）
- `docs/decisions.md` — 意思決定（ADR風）
- `docs/loops/loop-log.jsonl` — ループ経路の正（追記専用）
- `docs/loops/trajectory.md` — 経路の表示用（再生成物）

## データフロー（ループ経路）

```
declare/step/result  ->  loop-log.jsonl (追記専用・正)
                              |
                          render (畳み込み)
                              v
                        trajectory.md (表示用)

Stop 時: git status --porcelain -> loop_guard.evaluate -> 記録忘れなら促す
```
