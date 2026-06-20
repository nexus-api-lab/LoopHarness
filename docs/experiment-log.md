# experiment-log

各ループの実行結果を記録する。何を試し、何を変更し、何が失敗し、何が通ったかを書く。

---

## loop-0001 / 2026-06-20 — bootstrap state files

- タスクの出所: ユーザー（`/init` 実行時、scaffold を選択）
- 完了条件: `docs/` の5つの状態管理ファイルと git リポジトリが存在し、CLAUDE.md に bootstrap note がある
- ブランチ: `loop/bootstrap-state`
- 変更ファイル: `docs/loop-state.md`, `docs/triage.md`, `docs/experiment-log.md`, `docs/architecture.md`, `docs/decisions.md`, `CLAUDE.md`
- 実行コマンド: `git init`, `git status`, `git diff --stat`
- 結果: 成功（ファイル作成のみ。実行可能なコードが無いため自動テストは無し）
- 失敗した試行: なし
- 人間の介入: scaffold 範囲の選択（docs/ + git）
- 残るリスク: skills / hooks / subagent が未整備でループ基盤が不完全
- 次に推奨するループ: `.claude/skills/` 整備（T-001）または最小プロダクト定義（T-003）

---

## loop-0002 / 2026-06-20 — ループ経路ロガー

- タスクの出所: ユーザー指示「あとから経路を確認できるようにロガーを作り込む。宣言を書き込む形で」
- 完了条件: pytest green かつ trajectory.md が生成できる
- ブランチ: `loop/bootstrap-state`
- 変更ファイル: `tools/loop_logger.py`, `tests/test_loop_logger.py`, `docs/loop-state.md`, `docs/experiment-log.md`, 生成物 `docs/loops/loop-log.jsonl`・`docs/loops/trajectory.md`
- 実行コマンド: `python3 -m pytest tests/test_loop_logger.py -q`（13 passed）, ロガーCLIで dogfooding, `render`
- 結果: 成功
- 失敗した試行: なし
- 人間の介入: 題材選択（ロガー）
- 残るリスク: タイムスタンプはマシン時計依存 / 1ファイルにつき1ループ複数 result は最後採用の単純畳み込み / verifier subagent 未使用（self-review のみ）
- 次に推奨するループ: loop-state 終了前にロガー更新を促す hook（T-002 の一部）、または render を自動化する skill

---

## loop-0003 / 2026-06-20 — ループ記録忘れ防止 Stop hook

- タスクの出所: ユーザー選択「(a) ループ終了前にロガー更新を促す hook」
- 完了条件: 判定の pytest green かつ .claude/settings.json に Stop hook 登録
- ブランチ: `loop/bootstrap-state`
- 変更ファイル: `tools/loop_guard.py`, `.claude/hooks/loop_log_reminder.py`, `.claude/settings.json`, `tests/test_loop_guard.py`, `docs/loop-state.md`, `docs/experiment-log.md`
- 実行コマンド: `python3 -m pytest -q`（23 passed）, hook の exit2/exit0 実機確認
- 結果: 成功
- 失敗した試行: なし
- 人間の介入: 選択肢(a)の指定のみ
- 残るリスク: 判定は「loop-log 以外の変更ありかつ loop-log 未更新」の単純ヒューリスティック（些細なdoc編集でも促す）/ working-tree 依存のためcommit後は検出不可 / Stop hook は Claude Code 実行時のみ有効（CI不参加）
- 次に推奨するループ: render を呼ぶ skill 化（write-loop-log）/ ロガーに変更ファイル・所要時間フィールド追加 / verifier subagent 導入

---

## loop-0004 / 2026-06-20 — 新規プロジェクト初期化コマンド

- タスクの出所: ユーザー「テンプレ化したい（コピー型+初期化コマンド）」
- 完了条件: pytest green、既存ループ履歴を --force 無しで破壊しない
- 変更ファイル: `tools/loop_init.py`, `CLAUDE.md`(純化), `tests/test_loop_init.py`
- 実行コマンド: `pytest -q`（32 passed）, tmp で init/安全策を実機確認
- 結果: 成功 / 失敗試行: なし / 残るリスク: init は CLAUDE.md コマンド欄を埋めない（手動）

## loop-0005 / 2026-06-20 — skills 4種の実体化

- タスクの出所: テンプレ化ロードマップ
- 完了条件: 4 skill 存在、必須 frontmatter テスト green
- 変更ファイル: `.claude/skills/{triage-loop,fix-small-issue,verify-loop,write-loop-log}/SKILL.md`, `tests/test_skills.py`
- 実行コマンド: `pytest -q`（38 passed）
- 結果: 成功 / 残るリスク: skill の中身は手順記述のみで自動実行はされない

## loop-0006 / 2026-06-20 — README とテンプレ運用ドキュメント

- タスクの出所: テンプレ化ロードマップ
- 完了条件: README 存在、参照パス実在テスト green
- 変更ファイル: `README.md`, `docs/architecture.md`, `tests/test_docs_consistency.py`, `docs/loop-state.md`
- 実行コマンド: `pytest -q`（41 passed）
- 結果: 成功 / 残るリスク: テンプレ運用は未だ「このリポジトリ自身」でしか試していない（別フォルダでの実コピー検証が未）
- 次に推奨するループ: 別フォルダへコピー→loop_init→最初の実装ループ、で End-to-End 検証 / verifier subagent 導入 / ロガーに変更ファイル欄追加

## loop-0008 / 2026-06-20 — ロガー拡張（検証コマンド/変更ファイル/所要時間）

- タスクの出所: ユーザー「B ロガー拡張」→ A+B+C 選択
- 完了条件: pytest green かつ既存ループの trajectory も壊さず再生成できる
- ブランチ: `loop/logger-extend`
- 変更ファイル: `tools/loop_logger.py`, `tests/test_loop_logger.py`
- 実行コマンド: `python3 -m pytest -q`（48 passed）, ロガー新コマンド(cmd/files --from-git)で dogfooding
- 結果: 成功
- 失敗した試行: subparser dest と `--cmd` の衝突で cmd が dispatch されず → flag dest を `cmdline` に分離して解消（テストが検出）
- 残るリスク: `files --from-git` は loop-log.jsonl 自体も拾う（軽微なノイズ。将来 docs/loops を除外可） / 所要時間は declare〜result の壁時計で、中断時間も含む
- 次に推奨するループ: A) End-to-End 通し検証 / D) git連携＋サマリーヘッダ / files 自動取得から docs/loops を除外

## loop-0009 / 2026-06-20 — End-to-End テンプレ検証

- タスクの出所: ユーザー「A End-to-End 通し検証」
- 完了条件: E2Eテストが green（init/logger/hook がコピー先で動く）
- ブランチ: `loop/e2e-verify`
- 変更ファイル: `tests/test_e2e_template.py`
- 実行コマンド: `python3 -m pytest -q`（50 passed。うち E2E 2件）
- 結果: 成功
- 失敗した試行: なし（コピー先での pytest 再帰実行は設計上回避）
- 残るリスク: E2E はメタ機構の動作のみ検証。コピー先で「実プロダクトのテスト群が通るか」は未検証（テンプレ利用者の責任範囲）
- 次に推奨するループ: D) git連携＋サマリーヘッダ / files 自動取得から docs/loops 除外 / 実プロダクトを1つ載せてループ実演
