# Loop — ループ駆動開発テンプレート

Claude Code で **小さく検証可能なループ**を回しながらプロジェクトを育てるためのテンプレート。

`発見 → 計画 → 実装 → 検証 → 記録 → 次の提案` を、観察可能で再現性のある形で繰り返す。
各ループの「経路」（なぜ/何を/完了条件・手順・結果）は自動で記録され、後から監査できる。

## これは何か

- **再利用する機構**（コピーしても残す）
  - `CLAUDE.md` … ループ運用マニュアル（Claude Code への指示）
  - `tools/` … ループ用ツール（経路ロガー・記録忘れ防止・初期化）
  - `.claude/` … skills と hooks
- **プロジェクト固有の状態**（プロジェクトごとに作り直す）
  - `docs/` … 状態・triage・実験ログ・構成・意思決定・ループ経路

## 新しいプロジェクトの始め方

1. このフォルダをコピーする（または GitHub の "Use this template"）。
2. 状態を初期化する:

   ```
   python3 tools/loop_init.py --project "<プロジェクト名>"
   ```

   `docs/` の状態ファイルが再生成され、ループ履歴が空に戻る（機構は保持）。
3. `CLAUDE.md` の「コマンド」節に、そのプロジェクトの Install/Test/Lint 等を埋める。
4. `docs/triage.md` に最初の作業候補を書き、最小の1タスクでループを始める。

## ループの回し方

```
# 0. 宣言（着手前）
python3 tools/loop_logger.py declare --loop loop-0001 --purpose <なぜ> --intent <何を> --done <完了条件>

# 1-3. 計画 → 実装 → 検証（手順を逐次記録）
python3 tools/loop_logger.py step --loop loop-0001 --action <した事> --why <理由>

# 4. 結果
python3 tools/loop_logger.py result --loop loop-0001 --status pass|fail --note <補足>

# 経路を Markdown に再生成（人間レビュー用）
python3 tools/loop_logger.py render   # -> docs/loops/trajectory.md
```

詳しい手順は `.claude/skills/` を参照:

| skill | 用途 |
|-------|------|
| `triage-loop` | 次にやる最小タスクを選ぶ |
| `fix-small-issue` | 小さな変更を1ループで実装する |
| `verify-loop` | 完了宣言を批判的に確認する |
| `write-loop-log` | ループ経路を記録する |

## 仕組みの要点

- **経路ロガー**（`tools/loop_logger.py`）: イベントを追記専用 JSONL（`docs/loops/loop-log.jsonl`）に記録し、`trajectory.md` を再生成する。イベントは書き換えない。
- **記録忘れ防止 hook**（`.claude/hooks/loop_log_reminder.py`）: 作業したのにロガー未更新だと、Claude Code の終了時に促す（`tools/loop_guard.py` が判定）。
- **言語非依存**: メタ機構は Python（3.10+）。プロジェクト本体のコードは任意の言語でよい。

## テストの実行

```
python3 -m pytest -q
```

メタ機構（ロガー・ガード・初期化・skill 構造）の自己検証テストが走る。
