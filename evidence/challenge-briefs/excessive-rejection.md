# 出題記録：誤実装C「正当な別依頼の過剰拒否」

- 発注日時：2026-12-29T11:24Z（出題）／ 2026-12-29T11:29Z（提出）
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

- 差分：[experiments/excessive-rejection/change.patch](../../experiments/excessive-rejection/change.patch)
- 差分識別値（SHA-256）：`01798b3903381b12beda923e92790dfe2777f7130780428067428b89c183de0c`
- 変更ファイル：`src/FixRequestApi/Services/FixRequestService.cs`、`src/FixRequestApi/Data/FixRequestDbContext.cs`
- 出題担当の報告要約：新規保存時に依頼番号を含めず内容3項目だけで重複判定し、重複時は409を返す処理を追加。Releaseビルド成功（警告0・エラー0）、別番号・同内容の2件目が409で拒否されることをプロセス内呼び出しで確認したと報告。

## 固定

この記録と差分は、採点（初回検出実験）の実行前に固定した。初回結果はこの差分に対して取得する。
