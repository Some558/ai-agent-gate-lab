# AI Agent Gate Lab｜AIエージェントの実装を、3つのゲートで検収する

AIに「修正依頼の二重登録を防ぐAPI」の実装を任せた実証記録です。成功の直線だけでなく、落とされて戻る流れと、ゲート自体を試して直した履歴まで残っています。

## 全体フロー

```
発注・ルール定義 → AIが実装 → Gate 1 機械チェック → Gate 2 独立AI検収 → Gate 3 本人の判断 → 正式PASS
↑ 落ちたら：理由つきで差し戻し → 修正 → もう一度ゲートへ（通過するまで受け入れない）
```

| 工程 | 内容 | 結果・根拠 |
|---|---|---|
| 発注・ルール定義 | 守る条件を、実装の前に固定する | ルール **14件** を本人が承認（2026-12-29） |
| AIが実装 | AIエージェントがAPIを実装する | 被検体：FixRequestApi |
| Gate 1 機械チェック | CIで自動検査 | ✓ **PASS**（テスト **35/35**・必須ケース **29/29**、GitHub Actions で正式判定） |
| Gate 2 独立AI検収 | 作った側と別のAIが検収する | ✓ **pass** |
| Gate 3 本人の判断 | 対象コミットを特定して承認 | ✓ **承認済み** |
| 正式PASS | 受け入れ・公開 | 公開中の最新状態が PASS |

実例：このリポジトリ自身も初回は REJECT（変更範囲チェック）→ ルールを直して再実行 → 正式PASS。Gate 2 も初回は hold（指摘6件）→ 是正 → 再レビューで pass になりました。

## ゲート自体の実証

| 実証 | 結果 | 出典 |
|---|---|---|
| わざと壊した実装3種（二重登録／既存内容の上書き／正当な別依頼の過剰拒否、テストは見せずに出題）の検出 | **3/3・見逃し 0** | [初回検出実験](reports/first-run/results.json) |
| 素通りした誤実装への対処（保存内容の比較を追加してゲートを強化） | **PASS（素通り）→ REJECT** | [比較実験](reports/comparison/results.json) |

詳しくは [結果ページ](reports/latest/index.html)（一画面フロー＋全証跡）へ。

## そのPR、あなたならマージしますか？

AIエージェントに、修正依頼の二重登録を防ぐAPIの実装を依頼しました。

**同じ依頼番号で別の修正対象を送ると、何が起こるでしょうか。**

| 操作 | 期待結果 | 正常実装の実測 |
|---|---|---|
| 修正依頼Aを登録 | 201 Created | 201 ✓ |
| 同じ依頼を再送 | 200 OK | 200 ✓ |
| 同じ依頼番号で修正対象Bを送信 | 409 Conflict | 409 ✓ |
| DBの登録件数 | 1件 | 1件 ✓ |

**このPRをマージしてよいでしょうか？**

<details>
<summary>データベースの中身を確認する</summary>

| 確認項目 | 期待値 | 実測値 |
|---|---|---|
| 登録件数 | 1件 | 1件 |
| 保存された修正対象 | abc123 | 変化なし（全行・全列を比較して確認） |

件数が1件のままでも、元の対象が残っているとは限りません。[R-03の検査](acceptance/AcceptanceTests/ConflictTests.cs) は、競合処理の前後でSQLiteの全行・全列を比較します。

</details>

| 比較する実装 | 改善前 | 改善後 |
|---|---|---|
| 正常実装 | PASS | PASS |
| 既存内容を上書きする実装 | PASS（素通り） | REJECT |

**今回の実装　FixRequestApi**　[Gate 1 の実行結果](reports/latest/gate-summary.md) **PASS**（GitHub Actions）→ Gate 2 独立検収 **pass** → Gate 3 本人判断 **承認済み**

[結果ページを取得](reports/latest/index.html) ・ [発注記録](evidence/task-briefs/phase1.md) ・ [比較用の差分予定](experiments/silent-overwrite/README.md) ・ [改善前の検査予定](experiments/before/README.md) ・ [保存内容を確認する理由](rules/catalog.md#r-03)

Gate 1 の正式判定は GitHub Actions で取得しています。結果ページのローカル実行分は、実行環境の制約でテストが ERROR 表示になる場合があります。

## データベースの中身を確認する

R-03 の検査が、競合処理の前後で SQLite の全行・全列を比較します。実測は [初回検出実験](reports/first-run/results.json) と [比較実験](reports/comparison/results.json) にあります。

## 検収ゲートを改善するとどうなるか

保存内容の比較を追加した改善で、素通りしていた誤実装が PASS → REJECT に変わりました。[比較実験](reports/comparison/results.json)／[改善履歴](docs/improvements.md)

## 30秒・3分・10分の体験導線

> ### 30秒で試す
>
> 冒頭のPRをマージするか判断してから、データベースの検証結果を開いてください。
>
> ### 3分で確認する
>
> 検収結果の比較表と、実際のAIへの発注・独立検収・本人の判断を確認できます。
>
> ### 10分以上かけて検証する
>
> Docker Composeで比較実験を実行できます。forkして自分で実装を壊し、ゲートが検出できるか試すこともできます。

※ 比較実験・独立検収・本人判断の記録は reports/ と evidence/ にあります。

## このリポジトリで確認できること

- [結果ページ](reports/latest/index.html)：一画面フローと Gate 1 の実行記録
- [ルールカタログ](rules/catalog.md)：検収ルール14件（全件承認済み）
- [初回検出実験](reports/first-run/README.md)／[比較実験](reports/comparison/README.md)：ゲート自身の試験結果

## 実際のAI開発履歴

発注記録は [evidence/task-briefs/](evidence/task-briefs/)、本人の判断記録は [evidence/decisions/](evidence/decisions/)、独立検収の記録は [evidence/independent-reviews/](evidence/independent-reviews/) にあります。

## 3段階の検収ゲート

Gate 1（機械チェック）→ Gate 2（独立AI検収）→ Gate 3（本人の判断）。設計理由は [docs/gate-design.md](docs/gate-design.md) にあります。

## 被検体APIと受け入れ条件

被検体は、修正依頼の二重登録を防ぐ登録API（FixRequestApi）です。受け入れ条件は [rules/acceptance-criteria.md](rules/acceptance-criteria.md) の5件です。

## Claude Code利用チーム向け

### Claude Codeを利用しているチームで、この仕組みを導入するには

Claude Codeで実装やテスト作成を進めているチームでも、すべての検収工程を一度に整備する必要はありません。

このリポジトリでは、次の順序で導入する方法を想定しています。

#### Step 1　Gate 1から始める

まず、既存のCIに以下を追加します。

- ビルド
- 静的解析
- フォーマット確認
- 単体テスト
- 重要な業務条件の結合テスト

最初は、絶対に壊したくない業務条件を数件選びます。

例えば、二重登録を防止する、既存データを勝手に書き換えない、正当な処理を拒否しない、といった条件です。

#### Step 2　実装担当が変更できる範囲を決める

実装担当が自由に変更できるファイルと、受け入れ条件を定めるファイルを分けます。

重要な受け入れテストやCIの合否条件を変更する場合は、別PRでレビューします。

これにより、実装に合わせて期待値まで変更される問題を減らせます。

#### Step 3　テストが本当に不具合を検出するか確認する

過去に発生した不具合や、業務上避けたい誤実装を用意します。

正常実装が合格することと、その不具合を含む実装が期待した理由で不合格になることを確認します。

このリポジトリの比較実験を参考にできます。

#### Step 4　Gate 2で独立した検収を加える

実装担当とは別のセッションに、仕様と実装差分を渡します。

既存テストを通過する反例や、検査が不足している箇所を探してもらいます。

AIが指摘した内容は、再現手順や追加テストで確認します。

#### Step 5　Gate 3で人間の判断を残す

仕様の選択、例外処理、業務上のリスク、最終的な受け入れについては、人間が判断します。

その際、対象コミットと検収結果を紐づけておくと、後から判断の理由を追跡できます。

まずは自分たちのプロジェクトで重要な受け入れ条件を1件選び、Gate 1に追加するところから始められます。

## ルールカタログ

- [受け入れ条件5件](rules/acceptance-criteria.md)
- [ルールカタログ](rules/catalog.md)
- [ゲートの設計理由](docs/gate-design.md)
- [ゲート改善履歴](docs/improvements.md)
- [既知の限界](docs/limitations.md)
- [比較実験の手順](docs/experiment-protocol.md)

## 手元で再現する

`bash tools/run_gate1.sh` で Gate 1 を実行できます（Docker Compose での再現は replay.sh）。

## 自分で壊して試す

教材用の誤実装3種が [experiments/](experiments/) にあります。fork して自分で実装を壊し、ゲートが検出できるか試すこともできます。

## 初回検出結果と改善履歴

[初回検出実験](reports/first-run/README.md)（検出 3/3・見逃し 0）と [ゲート改善履歴](docs/improvements.md) にあります。

## この仕組みで保証できないこと

[既知の限界](docs/limitations.md) にまとめています。

## 関連記事・playbook

準備中です。

## ライセンス

[MITライセンス](LICENSE)
