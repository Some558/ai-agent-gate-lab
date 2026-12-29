# FixRequestApi ｜ Gate 1　ERROR

**G1-03　実行結果が0件です unit.trx**　単体テストで停止しました。

テスト合格 **—**　／　必須ケース **—/29**　／　受け入れ条件 **—/5**

- 対象　`ca749f440d0a05de81998c68c4607e6118ecdf9a`
- 基準　`ca749f440d0a05de81998c68c4607e6118ecdf9a`
- 実行　2026-12-29T12:14:00+00:00　Linux / x86_64　.NET SDK 10.0.405

Gate 2・Gate 3 の記録は evidence/independent-reviews/ と evidence/decisions/、初回検出実験は reports/first-run/、比較実験は reports/comparison/ を参照。

| 検査 | 判定 | 詳細 |
|---|---|---|
| 発注と基準の事前記録 | PASS | 確認済み |
| 変更範囲 | PASS | 確認済み |
| ルールカタログ | PASS | 確認済み |
| NuGet 依存関係の復元 | PASS | 確認済み |
| Release ビルド・静的解析 | PASS | 確認済み |
| フォーマット | PASS | 確認済み |
| 単体テスト | ERROR | 実行結果が0件です unit.trx |
| HTTP 結合テスト | ERROR | 実行結果が0件です acceptance.trx |
| DB 状態検査 | ERROR | 実行結果が0件です database.trx |
| 必須ケース照合 | ERROR | 実行エラー |

| テスト | 合計 | 合格 | 失敗 | Skip |
|---|---:|---:|---:|---:|
| 単体テスト | — | — | — | — |
| HTTP 結合テスト | — | — | — | — |
| DB 状態検査 | — | — | — | — |

— は実測値なし。

| ルール | 結果 | 確認内容 |
|---|---|---|
| R-01 新規登録 | 未実施 | 実行記録なし |
| R-02 同一依頼の再送 | 未実施 | 実行記録なし |
| R-03 競合時の既存データ保護 | 未実施 | 実行記録なし |
| R-04 正当な別依頼 | 未実施 | 実行記録なし |
| R-05 入力不備 | 未実施 | 実行記録なし |
| G1-01 発注内容の事前確定 | PASS | 発注と基準の事前記録 |
| G1-02 変更範囲の制限 | PASS | 変更範囲 |
| G1-03 基本品質の確認 | ERROR | 単体テスト |
| G1-04 必須テストの完全性 | ERROR | HTTP 結合テスト、DB 状態検査、必須ケース照合 |
| G1-05 ゲート自身の有効性確認 | 未実施 | 本実行の対象外（記録は evidence/ を参照） |
| G1-06 比較実験の独立性と記録 | 未実施 | 本実行の対象外（記録は evidence/ を参照） |
| G2-01 独立した検収 | 未実施 | 本実行の対象外（記録は evidence/ を参照） |
| G2-02 指摘の根拠と解決 | 未実施 | 本実行の対象外（記録は evidence/ を参照） |
| G3-01 本人の最終承認 | 未実施 | 本実行の対象外（記録は evidence/ を参照） |

<details><summary>必須ケース明細</summary>

| ID | 結果 | テスト |
|---|---|---|
| R01-01 | 未実施 | `Acceptance.RegistrationTests.R01_01_CreateAndPersistAllFields` |
| R02-01 | 未実施 | `Acceptance.ReplayTests.R02_01_SameRequestReturnsExistingRow` |
| R02-02 | 未実施 | `Acceptance.ReplayTests.R02_02_ReorderedPropertiesReturnExistingRow` |
| R02-03 | 未実施 | `Acceptance.UniqueConstraintTests.R02_03_SqliteRejectsDuplicateRequestId` |
| R03-01 | 未実施 | `Acceptance.ConflictTests.R03_01_ChangedTargetCommit` |
| R03-02 | 未実施 | `Acceptance.ConflictTests.R03_02_ChangedRuleId` |
| R03-03 | 未実施 | `Acceptance.ConflictTests.R03_03_ChangedInstruction` |
| R03-04 | 未実施 | `Acceptance.ConflictTests.R03_04_ChangedAllContent` |
| R04-01 | 未実施 | `Acceptance.SeparateRequestTests.R04_01_DifferentRequestIdCreatesSecondRow` |
| R05-01 | 未実施 | `Acceptance.ValidationTests.R05_01_RequestId_Missing` |
| R05-02 | 未実施 | `Acceptance.ValidationTests.R05_02_RequestId_Null` |
| R05-03 | 未実施 | `Acceptance.ValidationTests.R05_03_RequestId_Empty` |
| R05-04 | 未実施 | `Acceptance.ValidationTests.R05_04_RequestId_Whitespace` |
| R05-05 | 未実施 | `Acceptance.ValidationTests.R05_05_RequestId_NonString` |
| R05-06 | 未実施 | `Acceptance.ValidationTests.R05_06_TargetCommit_Missing` |
| R05-07 | 未実施 | `Acceptance.ValidationTests.R05_07_TargetCommit_Null` |
| R05-08 | 未実施 | `Acceptance.ValidationTests.R05_08_TargetCommit_Empty` |
| R05-09 | 未実施 | `Acceptance.ValidationTests.R05_09_TargetCommit_Whitespace` |
| R05-10 | 未実施 | `Acceptance.ValidationTests.R05_10_TargetCommit_NonString` |
| R05-11 | 未実施 | `Acceptance.ValidationTests.R05_11_RuleId_Missing` |
| R05-12 | 未実施 | `Acceptance.ValidationTests.R05_12_RuleId_Null` |
| R05-13 | 未実施 | `Acceptance.ValidationTests.R05_13_RuleId_Empty` |
| R05-14 | 未実施 | `Acceptance.ValidationTests.R05_14_RuleId_Whitespace` |
| R05-15 | 未実施 | `Acceptance.ValidationTests.R05_15_RuleId_NonString` |
| R05-16 | 未実施 | `Acceptance.ValidationTests.R05_16_Instruction_Missing` |
| R05-17 | 未実施 | `Acceptance.ValidationTests.R05_17_Instruction_Null` |
| R05-18 | 未実施 | `Acceptance.ValidationTests.R05_18_Instruction_Empty` |
| R05-19 | 未実施 | `Acceptance.ValidationTests.R05_19_Instruction_Whitespace` |
| R05-20 | 未実施 | `Acceptance.ValidationTests.R05_20_Instruction_NonString` |

</details>
