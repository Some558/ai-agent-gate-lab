# ルールカタログ

[正本](catalog.json) から自動生成。pending-review は本人の判断待ち。根拠欄には今後の検査手順も含む。

| ID | Gate | 確認内容 | なぜ入れたか | 承認状態 |
|---|---|---|---|---|
| R-01 | 1 | [新規登録](#r-01) | 正常な修正依頼を確実に登録するため | pending-review |
| R-02 | 1 | [同一依頼の再送](#r-02) | 通信失敗後の再送で作業が二重登録されるのを防ぐため | pending-review |
| R-03 | 1 | [競合時の既存データ保護](#r-03) | 過去の修正依頼が別の内容に書き換わるのを防ぐため | pending-review |
| R-04 | 1 | [正当な別依頼](#r-04) | 正当な別依頼まで重複扱いするのを防ぐため | pending-review |
| R-05 | 1 | [入力不備](#r-05) | 実行できない不完全な修正依頼の登録を防ぐため | pending-review |
| G1-01 | 1 | [発注内容の事前確定](#g1-01) | 完成した実装に合わせて合格条件を作ることを防ぐため | pending-review |
| G1-02 | 1 | [変更範囲の制限](#g1-02) | 自分で採点基準を書き換えて合格することを防ぐため | pending-review |
| G1-03 | 1 | [基本品質の確認](#g1-03) | 実行できないコードや基本的な不具合を早い段階で止めるため | pending-review |
| G1-04 | 1 | [必須テストの完全性](#g1-04) | テストを減らして合格することを防ぐため | pending-review |
| G1-05 | 1 | [ゲート自身の有効性確認](#g1-05) | 検査が実際に不具合を止められるか確認するため | pending-review |
| G1-06 | 1 | [比較実験の独立性と記録](#g1-06) | 都合のよい実験結果だけを見せることを防ぐため | pending-review |
| G2-01 | 2 | [独立した検収](#g2-01) | 実装担当の思い込みや古い検収結果の流用を防ぐため | pending-review |
| G2-02 | 2 | [指摘の根拠と解決](#g2-02) | AIの主張を検証せずに合否判断へ使うことを防ぐため | pending-review |
| G3-01 | 3 | [本人の最終承認](#g3-01) | 技術判断と受け入れ責任の所在を明確にするため | pending-review |

## R-01

**新規登録**　201を返し、指定内容が1件保存される

- 理由　正常な修正依頼を確実に登録するため
- 方法　201・採番IDと4項目を応答で確認、空のDBに1件保存された全列を照合
- 必須ケース　R01-01
- 根拠・手順　[acceptance/AcceptanceTests/RegistrationTests.cs](../acceptance/AcceptanceTests/RegistrationTests.cs)
- 判断記録　`evidence/decisions/registration.md` （pending-review）

## R-02

**同一依頼の再送**　200を返し、既存のIDと内容を維持し、件数が増えない

- 理由　通信失敗後の再送で作業が二重登録されるのを防ぐため
- 方法　201の後の200と既存IDを確認、JSONの順序を変えて再送、SQLiteに重複挿入し一意制約を確認
- 必須ケース　R02-01、R02-02、R02-03
- 根拠・手順　[acceptance/AcceptanceTests/ReplayTests.cs](../acceptance/AcceptanceTests/ReplayTests.cs)、[acceptance/DatabaseStateTests/UniqueConstraintTests.cs](../acceptance/DatabaseStateTests/UniqueConstraintTests.cs)
- 判断記録　`evidence/decisions/replay-policy.md` （pending-review）

## R-03

**競合時の既存データ保護**　409を返し、既存の全保存項目が変化しない

- 理由　過去の修正依頼が別の内容に書き換わるのを防ぐため
- 方法　変更項目別に409とエラーコードを確認、別接続で全行・全列を前後比較
- 必須ケース　R03-01、R03-02、R03-03、R03-04
- 根拠・手順　[acceptance/AcceptanceTests/ConflictTests.cs](../acceptance/AcceptanceTests/ConflictTests.cs)、[acceptance/DatabaseStateTests/PersistenceTests.cs](../acceptance/DatabaseStateTests/PersistenceTests.cs)
- 判断記録　`evidence/decisions/conflict-policy.md` （pending-review）

## R-04

**正当な別依頼**　201を返し、別のIDで2件目が保存される

- 理由　正当な別依頼まで重複扱いするのを防ぐため
- 方法　依頼番号だけ変更して201を2回確認、異なるIDと保存内容2件を照合
- 必須ケース　R04-01
- 根拠・手順　[acceptance/AcceptanceTests/SeparateRequestTests.cs](../acceptance/AcceptanceTests/SeparateRequestTests.cs)
- 判断記録　`evidence/decisions/separate-request.md` （pending-review）

## R-05

**入力不備**　400を返し、既存データも登録件数も変化しない

- 理由　実行できない不完全な修正依頼の登録を防ぐため
- 方法　4項目に欠落・null・空・空白・不正型を送信、400とエラーコード、DB不変を確認
- 必須ケース　R05-01、R05-02、R05-03、R05-04、R05-05、R05-06、R05-07、R05-08、R05-09、R05-10、R05-11、R05-12、R05-13、R05-14、R05-15、R05-16、R05-17、R05-18、R05-19、R05-20
- 根拠・手順　[acceptance/AcceptanceTests/ValidationTests.cs](../acceptance/AcceptanceTests/ValidationTests.cs)
- 判断記録　`evidence/decisions/input-validation.md` （pending-review）

## G1-01

**発注内容の事前確定**　実装前に発注書・受け入れ条件・台帳を記録する

- 理由　完成した実装に合わせて合格条件を作ることを防ぐため
- 方法　事前文書と実装のコミット順を検査
- 必須ケース　該当なし
- 根拠・手順　[evidence/task-briefs/phase1.md](../evidence/task-briefs/phase1.md)、[rules/acceptance-criteria.md](../rules/acceptance-criteria.md)
- 判断記録　`evidence/decisions/brief.md` （pending-review）

## G1-02

**変更範囲の制限**　通常の実装では許可されたC#ファイルだけを変更する

- 理由　自分で採点基準を書き換えて合格することを防ぐため
- 方法　基準との差分の追加・変更・改名・削除を検査
- 必須ケース　該当なし
- 根拠・手順　[rules/change-scope.json](../rules/change-scope.json)、[tools/check_scope.py](../tools/check_scope.py)
- 判断記録　`evidence/decisions/change-scope.md` （pending-review）

## G1-03

**基本品質の確認**　固定依存の復元・ビルド・静的解析・整形・単体テストが成功する

- 理由　実行できないコードや基本的な不具合を早い段階で止めるため
- 方法　Releaseで警告をエラー化、整形を照合し単体テストを実行
- 必須ケース　該当なし
- 根拠・手順　[Directory.Build.props](../Directory.Build.props)、[tools/run_gate1.sh](../tools/run_gate1.sh)、[tests/UnitTests/FixRequestServiceTests.cs](../tests/UnitTests/FixRequestServiceTests.cs)
- 判断記録　`evidence/decisions/build-policy.md` （pending-review）

## G1-04

**必須テストの完全性**　全必須ケースが実行され、スキップも失敗もない

- 理由　テストを減らして合格することを防ぐため
- 方法　台帳とTRXの完全修飾名・結果を照合
- 必須ケース　該当なし
- 根拠・手順　[acceptance/required-cases.json](../acceptance/required-cases.json)、[tools/check_required_cases.py](../tools/check_required_cases.py)
- 判断記録　`evidence/decisions/required-cases.md` （pending-review）

## G1-05

**ゲート自身の有効性確認**　正常実装が通り、既知の誤実装を意図した理由で検出する

- 理由　検査が実際に不具合を止められるか確認するため
- 方法　第2弾で検体の成立と検出理由を照合
- 必須ケース　該当なし
- 根拠・手順　[docs/experiment-protocol.md](../docs/experiment-protocol.md)、[experiments/README.md](../experiments/README.md)
- 判断記録　`evidence/decisions/effectiveness.md` （pending-review）

## G1-06

**比較実験の独立性と記録**　テストを開示せずに出題し、検体の由来と初回結果を保存する

- 理由　都合のよい実験結果だけを見せることを防ぐため
- 方法　提供物と履歴を照合、本人が環境分離を確認
- 必須ケース　該当なし
- 根拠・手順　[agents/challenge-author.md](../agents/challenge-author.md)、[evidence/challenge-briefs/README.md](../evidence/challenge-briefs/README.md)、[evidence/first-run/README.md](../evidence/first-run/README.md)
- 判断記録　`evidence/decisions/challenge-independence.md` （pending-review）

## G2-01

**独立した検収**　実装担当と履歴を共有しない独立検収が対象コミットに対応する

- 理由　実装担当の思い込みや古い検収結果の流用を防ぐため
- 方法　セッションと対象SHA・基準SHAを照合
- 必須ケース　該当なし
- 根拠・手順　[agents/independent-reviewer.md](../agents/independent-reviewer.md)、[rules/review.schema.json](../rules/review.schema.json)
- 判断記録　`evidence/decisions/independent-review.md` （pending-review）

## G2-02

**指摘の根拠と解決**　全指摘に根拠があり、重大指摘と受け入れを左右する質問が解決している

- 理由　AIの主張を検証せずに合否判断へ使うことを防ぐため
- 方法　再現結果、重大度、解決記録を確認
- 必須ケース　該当なし
- 根拠・手順　[agents/reproduction-checker.md](../agents/reproduction-checker.md)、[evidence/reproductions/README.md](../evidence/reproductions/README.md)
- 判断記録　`evidence/decisions/findings.md` （pending-review）

## G3-01

**本人の最終承認**　対象コミットと検収結果を特定した本人の承認がある

- 理由　技術判断と受け入れ責任の所在を明確にするため
- 方法　本人の判断と対象SHA・基準SHA・検収結果を照合
- 必須ケース　該当なし
- 根拠・手順　[evidence/decisions/README.md](../evidence/decisions/README.md)、[docs/gate-design.md](../docs/gate-design.md)
- 判断記録　`evidence/decisions/final-approval.md` （pending-review）
