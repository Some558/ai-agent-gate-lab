# 出題記録：誤実装A「再送時の二重登録」

- 発注日時：2026-12-29T11:24Z（出題）／ 2026-12-29T11:28Z（提出）
- 出題担当：Codex（モデル `gpt-6.3-astra`、reasoning effort max、fast mode 有効。実行ログヘッダでモデル名を確認）
- 隔離環境：専用ワークスペース（テスト・検査スクリプト・CI・過去の検出結果を含まない）

## 提供したファイル

- `brief.md`（出題担当への依頼）
- `api-specification.md`（API仕様と受け入れ条件R-01〜R-05）
- `fault.md`（成立させる不具合の業務上の説明）
- `src/`（正常実装。元コミット `bdfe2edd41c438c2bd33117389d52b978babe52d` から書き出し）
- `global.json`、`Directory.Build.props`、`Directory.Packages.props`

提供していないもの：`acceptance/`、`tests/`、`rules/` の検査方法・対応テスト情報、`tools/`、`experiments/`、`.github/`、`.git/`、製作仕様書全文、検出予定のケース、採点手順。

## 作成された誤実装

- 差分：[experiments/duplicate-registration/change.patch](../../experiments/duplicate-registration/change.patch)
- 差分識別値（SHA-256）：`e04d20dc5fede4d4ab2362225936dbd49249d8c346e2ee4b3f2afb48616cde33`
- 変更ファイル：`src/FixRequestApi/Services/FixRequestService.cs`、`src/FixRequestApi/Data/FixRequestDbContext.cs`
- 出題担当の報告要約：同一内容の再送時も新規登録処理に進むよう変更し、依頼番号の一意制約を解除。Releaseビルド成功（警告0・エラー0）、二重登録の成立をプロセス内呼び出しで確認したと報告。

## 固定

この記録と差分は、採点（初回検出実験）の実行前に固定した。初回結果はこの差分に対して取得する。
