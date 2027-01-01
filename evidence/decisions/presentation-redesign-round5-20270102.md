# 判断記録｜第5ラウンド　ゲートの深掘りページを「仕組みの解剖図」へ作り直し

2027-01-02

## 本人の指示（第4ラウンドへの評価、原文）

「よく分からない。こんなゲートで防いでますよ〜ってのを分かりやすくしたいんだが。なんだろう。例えばどのファイルに何を書いてとか、多分知りたいのはそっち。」

前提として維持された本人の言葉：

- 「面接の時にそんなしっかり見せる時間はないので、視覚的にわかりやすく中身を把握できるくらいの感じにしないといけない。」
- 「これじゃあ文字の羅列なので、基本的にはシステムのアイコンとかで機能の説明を軽くしてあるぐらいで、視覚的に分かりやすく、文字を極力減らして視覚的に分かりやすくするというのがとてもポイント」

## 第4ラウンドの敗因

「何が捕まったか」（標本・スコア・前後表）の展示に寄り、「どのファイルに何が書いてあり、それがどう働いて防ぐのか」が伝わらなかった。今回は実在するファイルとその中身を主役にした。

## 変更内容

対象は [ゲートの深掘り](../../reports/gates/index.html) の1ページ。配色・線・アイコンは既存ページの意匠を引き継ぎ、自己完結HTML（外部読込なし・絵文字なし）とした。構成は次の順。

1. **どのファイルが、何を防いでいるか**：発注から本人承認までの5段階に、実在のパスと「防ぐこと」を載せた全体の地図
2. **実装の前に、合格条件をファイルで固定する**：発注書・AIへの指示書・ルール台帳のカードと、ルール14件の一覧（全件「なぜ入れたか」付き）
3. **GATE 1 機械で止める**：`gate.yml` の5ジョブを背骨に、各ジョブが使うファイルを9枚のカードで表示
4. **GATE 2・GATE 3 別のAIが疑い、本人が決める**：検収の指示書・検収記録・承認記録の3枚と、hold から pass までの経過
5. **どのファイルの、どの行で落ちたか**：誤実装Bを、出題 → 差分 → 機械チェック → 2つのテスト → 証拠の順に矢印で追跡。続けて、検査を足す前後の比較と、標本A・Cを止めたファイル

カードは「アイコン、実在のパス、一言、実物の抜粋、防ぐこと」で統一した。

### 第4ラウンドの残件への対応

- **ルール14件のカタログが未掲載**：解消。名称と理由は `rules/catalog.json` の原文のまま載せた。
- **F-02 の注記がない**：解消。「指摘は全て解消」という見出しをやめ、F-02 に軽微な残件があること（出題原文 `brief.md`／`fault.md` がリポジトリ内に存在せず収録できない、非ブロッキング）を、根拠の [最終確認](../independent-reviews/gate2-final.md) と併せて記した。

### 第4ラウンドの内容の扱い

- 受け入れ条件 R-01〜R-05 の個別カードは、ルール14件の一覧へ統合した（応答コードと理由は維持）。
- 標本ごとのスコア内訳と F-01／F-05／F-09 の代表例は削った。標本A・Cは「止めたファイル」だけに要約した。

### 誤解を避けるために明記したこと

- 誤実装の実験は GitHub Actions ではなく、VM上の xUnit ランナーによる実測である。標本Bでは単体テストも1件失敗したが、上書きそのものを捉えたのは保存内容の比較だけである。
- 検査を足す前後の比較は教材用であり、正式ゲートは初回から標本Bを検出していた。
- 検収記録の形式を機械で照合する `tools/check_review.py` は未実装である。

## 掲載した実ファイル

ページからリンクした全ファイルを `git ls-files` と突き合わせ、存在を確認した。抜粋は、表示した各行が原本に同じ順序で存在することを機械照合した（字下げと、⋯・… で示した省略を除く）。行番号は基準コミット `3e3dc66` のもの。

| ファイル | 抜粋した行 |
|---|---|
| [evidence/task-briefs/phase1.md](../../evidence/task-briefs/phase1.md) | 5、6、7 |
| [agents/implementer.md](../../agents/implementer.md) | 21 |
| [rules/catalog.json](../../rules/catalog.json) | 154、155、158、166 |
| [.github/workflows/gate.yml](../../.github/workflows/gate.yml) | 33、36 |
| [rules/change-scope.json](../../rules/change-scope.json) | 4、5、6、8、9、10、31、40、41 |
| [tools/check_scope.py](../../tools/check_scope.py) | 144、145、153 |
| [tools/gate.py](../../tools/gate.py) | 14、128 |
| [tests/UnitTests/FixRequestServiceTests.cs](../../tests/UnitTests/FixRequestServiceTests.cs) | 12、23、27 |
| [acceptance/AcceptanceTests/ReplayTests.cs](../../acceptance/AcceptanceTests/ReplayTests.cs) | 30、32、34 |
| [acceptance/DatabaseStateTests/DatabaseSnapshot.cs](../../acceptance/DatabaseStateTests/DatabaseSnapshot.cs) | 9、13、14 |
| [acceptance/required-cases.json](../../acceptance/required-cases.json) | 23、24、25 |
| [tools/check_required_cases.py](../../tools/check_required_cases.py) | 56、76 |
| [tools/generate_report.py](../../tools/generate_report.py) | 124、125 |
| [agents/independent-reviewer.md](../../agents/independent-reviewer.md) | 3、40、42、43 |
| [evidence/independent-reviews/gate2-review.json](../../evidence/independent-reviews/gate2-review.json) | 3、5、6、7 |
| [evidence/decisions/final-approval.md](../../evidence/decisions/final-approval.md) | 20、23、24 |
| [evidence/challenge-briefs/silent-overwrite.md](../../evidence/challenge-briefs/silent-overwrite.md) | 9、15 |
| [experiments/silent-overwrite/change.patch](../../experiments/silent-overwrite/change.patch) | 9、10、24 |
| [evidence/first-run/silent-overwrite/scope.json](../../evidence/first-run/silent-overwrite/scope.json) | 1 |
| [acceptance/AcceptanceTests/ConflictTests.cs](../../acceptance/AcceptanceTests/ConflictTests.cs) | 34、39、40 |
| [acceptance/DatabaseStateTests/PersistenceTests.cs](../../acceptance/DatabaseStateTests/PersistenceTests.cs) | 23、30、31 |
| [evidence/first-run/silent-overwrite/cases.json](../../evidence/first-run/silent-overwrite/cases.json) | 27、30 |
| [experiments/before/BaselineTests.cs](../../experiments/before/BaselineTests.cs) | 61、62 |
| [experiments/after/SnapshotComparisonTests.cs](../../experiments/after/SnapshotComparisonTests.cs) | 93、95 |

抜粋なしで、リンクまたは値の出典として載せたファイル：

- [reports/latest/gate-summary.json](../../reports/latest/gate-summary.json)
- [acceptance/DatabaseStateTests/UniqueConstraintTests.cs](../../acceptance/DatabaseStateTests/UniqueConstraintTests.cs)
- [acceptance/AcceptanceTests/SeparateRequestTests.cs](../../acceptance/AcceptanceTests/SeparateRequestTests.cs)
- [rules/catalog.md](../../rules/catalog.md)
- [evidence/independent-reviews/gate2-final.md](../../evidence/independent-reviews/gate2-final.md)
- [tools/check_review.py](../../tools/check_review.py)
- [reports/first-run/results.json](../../reports/first-run/results.json)
- [reports/first-run/README.md](../../reports/first-run/README.md)
- [reports/comparison/README.md](../../reports/comparison/README.md)
- [reports/latest/index.html](../../reports/latest/index.html)（戻り先のリンク）

全体の地図に載せたフォルダ（`evidence/task-briefs/`、`agents/`、`rules/`、`src/FixRequestApi/`、`tests/UnitTests/`、`tools/`、`acceptance/`、`evidence/independent-reviews/`、`evidence/decisions/`）も、配下に管理対象のファイルがあることを確認した。

## 数字と判定の出典

| 表示 | 確認した記録 |
|---|---|
| ルール14件・全件承認、名称、理由、R-01〜R-05 の応答コード | [ルール台帳](../../rules/catalog.json) |
| 必須ケース29件 | [必須ケース台帳](../../acceptance/required-cases.json) |
| 5ジョブの名称と順序 | [gate.yml](../../.github/workflows/gate.yml) |
| 標本Bの必須ケース 25/29、失敗 R03-01〜R03-04・DB-01、R-03 として検出 | [初回検出実験](../../reports/first-run/results.json) の `silent-overwrite` |
| 標本Bの機械チェック6つの PASS | `evidence/first-run/silent-overwrite/` の `preflight`・`scope`・`catalog`・`restore`・`build`・`format` の各JSON |
| `abc123` → `def456` | [必須ケースの照合結果](../first-run/silent-overwrite/cases.json) の R03-01 |
| 検出 3/3、正常実装 35/35・29/29、標本A・Cの失敗ケース | [初回検出実験](../../reports/first-run/results.json) |
| 検査を足す前後の PASS → REJECT | [比較実験](../../reports/comparison/results.json) の `silent-overwrite` |
| 指摘6件 → 新たに3件 → pass、F-01〜F-09 の最終状態 | [初回レビュー](../independent-reviews/gate2-review.md)、[再レビュー](../independent-reviews/gate2-rereview.md)、[最終確認](../independent-reviews/gate2-final.md) |

## 作り手と確認範囲

- 作り手：Claude Opus 5.6。変更したのは、対象ページと本記録の2ファイルだけである。
- 確認：PC幅（1280px）とスマートフォン幅（390px）で表示を目視した。コミット・push・公開後の表示確認は発注側が行う。
