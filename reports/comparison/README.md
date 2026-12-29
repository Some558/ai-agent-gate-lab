# 教材用比較実験の結果（改善前／改善後）

正式ゲートは初回から誤実装3種すべてを検出した。本記録は、「応答＋件数だけの検査に対する脆弱性」が最も大きい誤実装B（既存内容の上書き）を題材に、「応答と件数だけを見る検査」と「保存内容のスナップショット比較を加えた検査」を同じ検体・同じ入力・同じ環境で比べた教材用比較である。主張の射程は [proposal.md](proposal.md) の「主張の射程」に限定する（後付け検証であり、未知の不具合全般への検出力向上は主張しない）。

- 改善案：[proposal.md](proposal.md)
- 独立レビュー：[evidence/independent-reviews/improvement-proposal-review.md](../../evidence/independent-reviews/improvement-proposal-review.md)（Gemini Neon、判定「条件つきで妥当」。条件5点は実施と記録へ反映済み）
- 改善前テスト：[experiments/before/BaselineTests.cs](../../experiments/before/BaselineTests.cs)（ステータス＋件数のみ）
- 改善後テスト：[experiments/after/SnapshotComparisonTests.cs](../../experiments/after/SnapshotComparisonTests.cs)（前後に、初回登録の保存内容照合＋操作前後の全行・全列比較＋別依頼の集合検証を追加）
- 実行方法：改善前後とも同一の xUnit コンソールランナー方式（このVMでは VSTest が動作しないため）。対象は検体固定コミット 62dbfdd のクローン＋各検体のパッチ（62dbfdd は基準コミット bdfe2ed に出題記録だけを追加したもので、src/ とテストコードに差分はない）
- 実施日：2026-12-29

## ビフォー／アフター

| 対象 | 改善前（応答＋件数） | 改善後（＋保存内容比較） | 判定の変化 |
| --- | --- | --- | --- |
| 正常実装 | PASS（3/3） | PASS（3/3） | PASS → PASS（非回帰） |
| 誤実装A（二重登録） | REJECT（2/3、再送検査が失敗） | REJECT（2/3、再送検査が失敗） | REJECT → REJECT |
| 誤実装B（既存内容の上書き） | **PASS（3/3、素通り）** | **REJECT（2/3、競合のスナップショット比較が失敗）** | **PASS → REJECT** |
| 誤実装C（過剰拒否） | REJECT（2/3、別依頼検査が失敗） | REJECT（2/3、別依頼検査が失敗） | REJECT → REJECT |

期待表（正常 PASS/PASS、A REJECT/REJECT、B PASS→REJECT、C REJECT/REJECT）と実測は全て一致した。

## 検体ごとの失敗テスト

| 対象 | 改善前で失敗 | 改善後で失敗 |
| --- | --- | --- |
| 正常実装 | なし | なし |
| 誤実装A | Replay_Returns200AndKeepsSingleRow | Replay_Returns200AndLeavesSnapshotUnchanged |
| 誤実装B | なし（全て通過） | Conflict_Returns409AndLeavesSnapshotUnchanged |
| 誤実装C | Separate_Returns201AndCreatesSecondRow | Separate_Returns201AndAppendsExactRow |

生データは [results.json](results.json) と evidence/comparison/ に保存する。
