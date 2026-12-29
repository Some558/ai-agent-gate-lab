# Gate 2 レビューへの回答と是正記録

- 対象レビュー：[gate2-review.json](gate2-review.json)／[gate2-review.md](gate2-review.md)（Gemini Neon、判定 **hold**、指摘6件）
- 回答者：制作コーディネーター（2026-12-29）
- 判定への扱い：hold はそのまま記録する。Gate 2 は Gate 1 の不合格を取り消すものではなく、本回答もレビュー判定を変更しない。是正は記録と表現の側で行い、再レビューは本人の判断に委ねる

## 指摘への回答

### F-01（major）Gate 1 正式テストステージが ERROR のまま／生証跡が未添付
- 事実関係：そのとおり。このVMでは VSTest が動作せず、正式ステージは全検体 ERROR（環境制約）。代替の xUnit 実行の生 XML・ステージJSON・ケース照合結果はリポジトリ内の `evidence/first-run/<検体>/` に保存済みだが、レビュー用プロンプトには要約（README と results.json）しか渡さなかった。レビュー資料の不足として受け止める
- 補足：results.json にケース単位の不足分（missingRequired）と失敗テスト名を追加し、要約から一次証跡へ辿れるようにした。正式PASSは本人の決定どおり GitHub 公開時に GitHub Actions で取得する

### F-02（major）出題独立性の証跡が未添付／results.json に R02-03 の記載なし
- 出題記録は `evidence/challenge-briefs/<検体>.md` に保存済み（発注日時・提供ファイル一覧・差分識別値を含む）だが、レビューには未添付だった。受け止める
- results.json のケース単位の内訳不足は実在したため、上記のとおり missingRequired を追加した（誤実装A：R02-01・R02-02・R02-03。README の記述と一致）

### F-03（major）比較実験の一次成果物が未添付
- そのとおり。改善案（reports/comparison/proposal.md）、独立レビュー（improvement-proposal-review.md、判定「条件つきで妥当」）、改善前後テスト（experiments/before・after）、結果（reports/comparison/results.json）、再生成済み reports/latest はいずれもリポジトリ内に存在するが、レビューには比較実験の README しか渡さなかった。受け止める

### F-04（major）「基準コミット 62dbfdd」の定義矛盾
- そのとおり。62dbfdd は「検体固定コミット」（基準コミット bdfe2ed に出題記録だけを追加したもの）であり、比較実験 README の「基準コミット 62dbfdd」という表現が誤っていた。是正済み：同 README に「検体固定コミット 62dbfdd のクローン（bdfe2ed から src/ とテストコードに差分はない）」と明記した。bdfe2ed と 62dbfdd の間で src/・テストコードに差分がないことは、62dbfdd の変更範囲（experiments/ と evidence/challenge-briefs/ のみ）で確認できる

### F-05（minor）誤実装Bの選定根拠の表現
- そのとおり。失敗件数では誤実装C（必須 28/29）が誤実装B（25/29）より少ない。B の選定理由は件数ではなく「応答レベルの検査で検出できず、保存内容の比較でのみ検出された」点にある。是正済み：初回検出の記録（reports/first-run/README.md）の表現を、レビュー提案どおり「応答＋件数だけの検査に対する脆弱性が最も大きい」に改め、C との対比も注記した

### F-06（major）targetCommit の指定が不整合
- そのとおり。レビュー依頼文の targetCommit 指定（d116fdd を指しつつ「直前まで」と書いた）が自己矛盾していた。d116fdd は比較実験の記録までを含む第2弾成果物のコミットであり、対象外だったのはその後に追加した発注記録（phase2.md）のコミットである。本回答を含む最終コミットをもって第2弾成果物一式の確定 SHA とし、レビュー対象は「bdfe2ed からその確定 SHA までの第2弾の差分」と定義し直す。確定 SHA は本ファイルを含むコミットのハッシュであり、`git log` で確認できる

## レビューの質問への回答

1. targetCommit の厳密な特定と発注記録の後付けについて：上記 F-06 のとおり確定 SHA で定義し直す。発注記録（phase2.md）は成果物の後に追加された記録であり、実装や実験結果には影響しない。G1-01 の観点では「発注記録の追加が遅れた手続き上の不備」として本回答に明記する
2. 「基準コミット 62dbfdd」は誤記：上記 F-04 のとおり。検体固定コミットが正しく、src/・テストコードの差分はない
3. 未添付の一次証跡の追加提示：一次証跡は全てリポジトリ内に保存済みである（evidence/first-run/ の生 XML・照合結果、evidence/challenge-briefs/、reports/comparison/ 一式、evidence/independent-reviews/improvement-proposal-review.md、reports/latest）。再レビューを行う場合は、これらをプロンプトに含める形で実施できる
4. 誤実装Bの選定理由の表現修正：上記 F-05 のとおり修正済み。その方針でよい
