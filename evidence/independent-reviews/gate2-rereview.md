# Gate 2 独立レビュー（再レビュー、Markdown部）

- レビュー担当：Gemini Neon（agy-linux橋渡し、モデル `gemini-4-neon-high`、work_type「最終承認」から解決）
- ジョブ：career-gate-lab-gate2-rereview-20261229（exit=0）
- 実施日：2026-12-29
- 判定：**hold 維持**（ルール別：R-01 conditional／R-02 hold／R-03 hold／R-04 conditional／R-05 conditional。スキーマ上 JSON の ruleResults は全て hold）
- 対象コミット：3a4175375bf6d222bb643a3478227f957dd45841（基準コミット bdfe2edd41c438c2bd33117389d52b978babe52d）
- 構造化結果：[gate2-rereview.json](gate2-rereview.json)（reviewId gate2-phase2-20261229-02）
- 初回レビュー：[gate2-review.md](gate2-review.md)／回答・是正：[gate2-review-response.md](gate2-review-response.md)

---

#### 総合判定：**hold 維持**

- **技術的実測・実験品質の評価（reject 要素なし）**：
  今回すべての一次証跡（生 xUnit XML、全29必須ケース照合JSON、6機械ステージJSON、出題記録、パッチSHA-256、比較実験コード・生XML）を直接読み取って裏取りした結果、**実装本体・誤実装3種・初回検出（3/3）・教材用比較実験（正常 PASS→PASS、A/C REJECT→REJECT、B PASS→REJECT）の実験内容そのものは技術的に妥当であり、数値・挙動の内部整合性も完全に裏取れた**。
- **hold を維持する理由（2層）**：
  1. **ローカルで即時修正可能な記録・レポート不備が残存している**（F-02・F-04・F-05 の修正漏れ、および実物精査で新たに判明した F-07 `reports/latest/` の dirty 生成と「比較実験は計測待ち。」矛盾・F-08 文書残件）。
  2. **Gate 1 正式PASS（VSTest/TRX・G1-04）が未取得である**（後述の項目4で理由を詳述）。

---

#### 1. 初回指摘 F-01〜F-06 の解消状況（一次証跡による裏取り）

| ID | 判定 | 確認した一次証跡と根拠 |
|---|---|---|
| **F-01** | **一部解消** | **解消部分**：[evidence/first-run/normal/acceptance.xml](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/first-run/normal/acceptance.xml)・[database.xml](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/first-run/normal/database.xml)・[unit.xml](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/first-run/normal/unit.xml)・[cases.json](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/first-run/normal/cases.json) および誤実装A/B/Cの全XML・JSONを [acceptance/required-cases.json](file:///home/hatch/workspace/ai-agent-gate-lab/acceptance/required-cases.json)（29件）と機械突合し、全4検体で XML＝`tests.json`＝`summary.json`＝`cases.json`＝[reports/first-run/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/first-run/results.json) の完全一致を確認。特に非回帰確認のみの **R01-01** および **R05-01〜R05-20（全20件）** が正常検体・全誤実装検体とも個別 `Pass`・Skip 0 であることを確認。6機械ステージJSON（preflight/scope/catalog/restore/build/format）も全4検体 `PASS`。[gate1-unit-tests-vstest.txt](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/first-run/normal/gate1-unit-tests-vstest.txt) で VSTest 90秒接続タイムアウトも確認。<br>**未解消部分**：Gate 1 の正式テスト・TRX照合（[tools/check_required_cases.py](file:///home/hatch/workspace/ai-agent-gate-lab/tools/check_required_cases.py)／G1-04）は未取得のまま（[reports/latest/gate-summary.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/latest/gate-summary.json#L4) は `verdict: "ERROR"`）。 |
| **F-02** | **一部解消** | **解消部分**：[evidence/challenge-briefs/duplicate-registration.md](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/challenge-briefs/duplicate-registration.md)・[silent-overwrite.md](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/challenge-briefs/silent-overwrite.md)・[excessive-rejection.md](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/challenge-briefs/excessive-rejection.md) を確認。3パッチの `sha256sum` は [experiments/manifest.json](file:///home/hatch/workspace/ai-agent-gate-lab/experiments/manifest.json)・出題記録・結果JSONと完全一致。`62dbfdd`（`11:30:58Z`）は初回実行（`11:34:35Z`〜）より前に固定され、`bdfe2ed..3a41753` で `src/`・`tests/`・`acceptance/`・`rules/`・`tools/` に差分なし。[reports/first-run/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/first-run/results.json#L73-L77) に `missingRequired`・`failedTests` も追加済み。<br>**未解消部分**：初回指摘で明示的に求めた [reports/first-run/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/first-run/results.json#L66) の `duplicate-registration.faultVerified` に **`R02-03`（一意制約欠落：[database.xml](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/first-run/duplicate-registration/database.xml#L19) の `Assert.Throws() Failure`）の記載が未追記のまま**。また `challenge-briefs/*.md` には `brief.md`/`fault.md` の原文自体は未収録（軽微補足）。 |
| **F-03** | **一部解消**（※JSON上は未添付解消＝`resolved`、新発見は F-07/F-08 へ分離） | **解消部分**：[reports/comparison/proposal.md](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/proposal.md)・[improvement-proposal-review.md](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/independent-reviews/improvement-proposal-review.md)・[BaselineTests.cs](file:///home/hatch/workspace/ai-agent-gate-lab/experiments/before/BaselineTests.cs)・[SnapshotComparisonTests.cs](file:///home/hatch/workspace/ai-agent-gate-lab/experiments/after/SnapshotComparisonTests.cs)・[reports/comparison/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/results.json)・`evidence/comparison/*/{before,after}.xml` 全8件を直接確認。受け入れ条件6.2（実SQLite・一時DB・`Pooling=false`・別接続再読込・全列比較）準拠、同一入力・同一ランナー、レビュー5条件の実装反映（[SnapshotComparisonTests.cs](file:///home/hatch/workspace/ai-agent-gate-lab/experiments/after/SnapshotComparisonTests.cs#L63-L72) 初回DB照合、[L139-L152](file:///home/hatch/workspace/ai-agent-gate-lab/experiments/after/SnapshotComparisonTests.cs#L139-L152) 別依頼の集合検証等）、生XMLと集計の100%一致を確認。<br>**未解消部分（新発見）**：同時精査した `reports/latest/` に重大な不整合があり **F-07** として切り出し、比較文書の軽微残件を **F-08** として切り出した。 |
| **F-04** | **一部解消** | **解消部分**：`git diff --stat bdfe2ed..62dbfdd` が `evidence/challenge-briefs/` と `experiments/` の10ファイルのみ（`src/`・テストに差分なし）であることを確認。[reports/comparison/README.md](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/README.md#L9) は「検体固定コミット 62dbfdd」へ訂正済み。<br>**未解消部分**：機械可読の [reports/comparison/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/results.json#L4) が依然 **`"baselineCommit": "62dbfdd"` のまま**（[reports/first-run/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/first-run/results.json#L2) および [manifest.json](file:///home/hatch/workspace/ai-agent-gate-lab/experiments/manifest.json#L3) と矛盾）。また 40桁フルSHA（`62dbfddfe042781b7c7d9ade1a921aa9459ed3ef`）も未記載。 |
| **F-05** | **一部解消** | **解消部分**：[reports/first-run/README.md](file:///home/hatch/workspace/ai-agent-gate-lab/reports/first-run/README.md#L43) は「応答＋件数だけの検査に対する脆弱性」と誤実装Cとの対比へ適切に訂正済み。<br>**未解消部分**：[reports/comparison/README.md](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/README.md#L3) に旧表現「**検出が最も弱かった誤実装B**」がそのまま残存。 |
| **F-06** | **解消** | `targetCommit` は HEAD の40桁確定SHA `3a4175375bf6d222bb643a3478227f957dd45841` に統一され、範囲定義の自己矛盾は解消。[gate2-review-response.md](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/independent-reviews/gate2-review-response.md#L25-L31) で `phase2.md` の事後コミット（`ebf510cb...`）も G1-01 手続き上の不備として明記済み。 |

---

#### 2. ルール R-01〜R-05 ごとの判定

（※[rules/review.schema.json](file:///home/hatch/workspace/ai-agent-gate-lab/rules/review.schema.json#L66-L70) の `ruleResults[].result` は `pass` / `fail` / `hold` の3値のみ許容し `conditional` を持たないため、JSON上はすべて `"hold"` とし、以下に実態上の `conditional` / `hold` 区分を示す）

| ルール | Markdown判定 | JSON値 | 根拠と残条件 |
|---|---|---|---|
| **R-01**（新規登録） | **conditional** | `hold` | `R01-01` は正常・全誤実装検体の生XMLで Pass。F-06 解消済み。残条件は GitHub Actions での Gate 1 正式PASS取得（F-01）のみ（軽微衛生 F-09 は本人確認）。 |
| **R-02**（同一依頼の再送） | **hold** | `hold` | `R02-01`〜`R02-03` は正常で Pass、誤実装Aで全3件 Fail を生XMLで確認済み。ただし [reports/first-run/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/first-run/results.json#L66) の `faultVerified` への `R02-03` 追記漏れ（F-02）＋Gate 1 正式PASS未取得（F-01）が残る。 |
| **R-03**（競合時の既存データ保護） | **hold** | `hold` | `R03-01`〜`R03-04`・`DB-01` および比較実験（B：PASS→REJECT）の技術的実測は完全裏取り済み。ただし [reports/comparison/results.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/results.json#L4) の `baselineCommit` 矛盾（F-04）、`reports/latest/` の dirty 生成・MD/HTML矛盾（F-07）、比較文書残件（F-05/F-08）＋Gate 1 正式PASS未取得（F-01）が残る。 |
| **R-04**（正当な別依頼） | **conditional** | `hold` | `R04-01` は正常で Pass、誤実装Cで Fail（`Expected: Created, Actual: Conflict`）を生XMLで確認済み。残条件は [reports/comparison/README.md](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/README.md#L3) の表現統一（F-05）および Gate 1 正式PASS取得（F-01）。 |
| **R-05**（入力不備） | **conditional** | `hold` | `R05-01`〜`R05-20` 全20件を正常・全誤実装検体の生XMLで個別 Pass 確認済み（Skip 0）。残条件は GitHub Actions での Gate 1 正式PASS取得（F-01）のみ。 |

---

#### 3. 新たに発見した問題（F-07〜F-09）

1. **F-07（major）：`reports/latest/` の dirty 生成・古いコミット参照・MD/HTML 矛盾**
   - [reports/latest/gate-summary.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/latest/gate-summary.json#L6-L9) および [environment.json](file:///home/hatch/workspace/ai-agent-gate-lab/reports/latest/environment.json#L2-L5) が中間コミット `87c6f4ad02c0ee75ed5d20c12f0395464edc02ac`・`"dirty": true`（作業ツリーに変更あり）のまま生成されている。
   - [reports/latest/gate-summary.md](file:///home/hatch/workspace/ai-agent-gate-lab/reports/latest/gate-summary.md#L11) に **`Gate 2・3 は未実施。比較実験は計測待ち。`** と残っており（[tools/generate_report.py](file:///home/hatch/workspace/ai-agent-gate-lab/tools/generate_report.py#L182) のハードコード文字列が未更新）、同ディレクトリの [reports/latest/index.html](file:///home/hatch/workspace/ai-agent-gate-lab/reports/latest/index.html#L271-L283)（比較実験結果と `3/3 検出` を表示）と正面から矛盾している。
   - `gate-summary.json`・`index.html` 上で `G1-05`・`G1-06` が `NOT_RUN`（未実施）のままになっており、`index.html` 本文の「第2弾で実施しました」とも食い違っている。
2. **F-08（minor）：比較実験ドキュメントの独立レビュー反映漏れ**
   - [reports/comparison/proposal.md](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/proposal.md#L3) が「状態：独立レビュー待ち（本書はレビュー前の提案）」のまま、同ファイル [10行目](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/proposal.md#L10)・[34〜36行目](file:///home/hatch/workspace/ai-agent-gate-lab/reports/comparison/proposal.md#L34-L36) にレビュー後追記が混在している。
   - [docs/improvements.md](file:///home/hatch/workspace/ai-agent-gate-lab/docs/improvements.md#L8) が「保存内容をDBから読み直す検査でのみ検出できた（正式ゲートの初回検出でも同型）」と記載しており、独立レビュー条件4で是正した単体テスト1件失敗（`4/5`）との整合が抜けている。
3. **F-09（minor・公開前衛生）：追跡ファイル内のローカル絶対パス・リポジトリ外参照**
   - [evidence/task-briefs/phase2.md](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/task-briefs/phase2.md#L5) にリポジトリ外パス `~/workspace/career_research_20261110/GATE_BUILD_SPEC.md` がある。
   - `evidence/first-run/*/unit.xml`・`acceptance.xml`・`database.xml`、[gate1-unit-tests-vstest.txt](file:///home/hatch/workspace/ai-agent-gate-lab/evidence/first-run/normal/gate1-unit-tests-vstest.txt#L3-L18)、`evidence/comparison/*/*.xml` に `/home/hatch/workspace/gate-lab-work/...` のローカル絶対パスが含まれる（`reports/latest/` には含まれていない）。GitHub 公開前にマスキング要否を本人が確認すべき。

---

#### 4. Gate 1 正式PASS未取得（F-01）に対する判定と理由

**判定：条件つき合格や合格へは移さず、Gate 1 正式PASS取得まで Gate 2 は `hold` を維持すべき。**

- **理由**：
  1. **ゲート設計原則（Gate 1 優先）の遵守**：[docs/gate-design.md](file:///home/hatch/workspace/ai-agent-gate-lab/docs/gate-design.md#L11) は「後段でGate 1の拒否は取り消せない」「ERROR（終了値2）はマージ停止」と規定している。xUnit 生XMLにより業務ロジックの動作確認自体は高く裏取れたが、G1-04 の検査器本体（[tools/check_required_cases.py](file:///home/hatch/workspace/ai-agent-gate-lab/tools/check_required_cases.py) による TRX `TestDefinitions`/`UnitTestResult` 照合）と [tools/generate_report.py](file:///home/hatch/workspace/ai-agent-gate-lab/tools/generate_report.py) の `PASS` 出力経路は未検証のまま残っている。
  2. **スキーマ上の意味的整合**：[rules/review.schema.json](file:///home/hatch/workspace/ai-agent-gate-lab/rules/review.schema.json#L234-L240) の `verdict` は `pass` / `reject` / `hold` のみであり、未達の必須前提条件（Gate 1 正式PASS）を抱えた状態で `verdict: "pass"` を記録すると「ゲートを黙って免除した」実態と区別がつかなくなる。
  3. **ローカル是正残件の存在**：VSTest 環境制約とは無関係に、F-02・F-04・F-05・F-07・F-08 がコミット `3a41753` 内に残っているため、そもそも現コミットは条件免除の有無にかかわらず `hold` が妥当である。
- **推奨する現実的な進め方（Gate 2 と Gate 3 の役割分担）**：
  1. まずローカルで **F-02・F-04・F-05・F-07・F-08（および本人判断で F-09）** を是正し、クリーンなコミットを作る。
  2. GitHub Actions で Gate 1 正式PASSを取得するために公開リポジトリへプッシュする行為自体は、**Gate 2 を `pass` に書き換えるのではなく、Gate 3（本人の判断）として「Gate 2 は `hold`（残条件＝CIでの Gate 1 正式PASS取得のみ）であることを確認したうえで、CI取得目的の公開を承認する」** と記録する。
  3. GitHub Actions で Gate 1（VSTest/TRX・G1-04）の正式 `PASS` とクリーンな `reports/latest/` が得られた時点で、Gate 2 を最終確認し `verdict: "pass"` へ移行する。