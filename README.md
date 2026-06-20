# LoopHarness — ループ駆動開発テンプレート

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

1ループは「宣言 → 実装/検証の記録 → 結果 → 再生成」。経路の正は追記専用 JSONL
（`docs/loops/loop-log.jsonl`）で、`render` が人間用の `trajectory.md` を作る。

```
# 0. 宣言（着手前: なぜ / 何を / 完了条件）
python3 tools/loop_logger.py declare --loop loop-0001 --purpose <なぜ> --intent <何を> --done <完了条件>

# 1. 手順（した事 + 理由）を逐次
python3 tools/loop_logger.py step --loop loop-0001 --action <した事> --why <理由>

# 2. 検証コマンドと終了コード
python3 tools/loop_logger.py cmd --loop loop-0001 --cmd "python3 -m pytest -q" --code 0

# 3. 変更ファイル（明示 or git から自動）
python3 tools/loop_logger.py files --loop loop-0001 --from-git

# 4. 結果
python3 tools/loop_logger.py result --loop loop-0001 --status pass|fail --note <補足>

# 5. 経路を Markdown に再生成（人間レビュー用）
python3 tools/loop_logger.py render   # -> docs/loops/trajectory.md
```

`render` すると各ループが `⏱所要時間 / 検証(コマンド+終了コード) / 変更ファイル` 付きで
`trajectory.md` に並ぶ。これを人間レビューやスマホ確認に回す。

### 実例（完全な1ループ）

ブラウザゲーム 2048 を新規プロジェクトとして起こし、1機能を1ループで足した例:

```
# テンプレをコピーして新プロジェクトを起こす
cp -r <このフォルダ> ../my-2048 && cd ../my-2048
python3 tools/loop_init.py --project "2048"

# 1ループ: コア実装 → 検証 → 記録
python3 tools/loop_logger.py declare --loop loop-0001 \
  --purpose "遊べる2048の初版" --intent "盤面ロジック+UI" --done "node テスト green かつ盤面描画"
# ...実装...
python3 tools/loop_logger.py step   --loop loop-0001 --action "game.js とUIを実装" --why "..."
python3 tools/loop_logger.py cmd    --loop loop-0001 --cmd "node --test" --code 0
python3 tools/loop_logger.py files  --loop loop-0001 --from-git
python3 tools/loop_logger.py result --loop loop-0001 --status pass --note "13テスト緑"
python3 tools/loop_logger.py render
```

プロジェクト本体は任意の言語（この例は JS、テストは `node --test`）。テンプレのメタ機構は
そのまま動く。各ループは `loop/<タスク名>` ブランチで作り、1つのレビュー可能な差分にする。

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
- **コピー後も動く保証**: `tests/test_e2e_template.py` が「コピー → `loop_init` → ループ1周 → hook」を
  通しで検証する。テンプレを別フォルダに持ち出しても機構が自己完結して動く。

## テストの実行

```
python3 -m pytest -q
```

メタ機構（ロガー・ガード・初期化・skill 構造）の自己検証テストが走る。
