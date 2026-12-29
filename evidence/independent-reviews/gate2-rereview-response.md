# Gate 2 再レビューへの回答・記録是正

- 対象レビュー：[gate2-rereview.md](gate2-rereview.md)（Gemini Neon、判定 **hold 維持**、対象コミット `3a41753`）
- 是正実施：2026-12-29
- 是正コミット：`ca749f4`（記録是正と生成器修正）、`848dfc3`（reports/latest 再生成）
- 範囲：本是正は記録の表現・追記・生成基準の正常化のみ。**実験の実測値と、Gate 1／Gate 2 の判定は変更していない**（Gate 2 は hold のまま）

## 指摘への対応

| ID | 是正後の状態 | 内容 |
|---|---|---|
| F-01 | **未解消（本是正の対象外）** | Gate 1 正式PASS（VSTest/TRX・G1-04）は GitHub Actions での取得待ち。レビュー推奨どおり、取得は Gate 3（本人の公開承認）を経て行う。 |
| F-02 | **解消**（軽微残件あり） | `reports/first-run/results.json` の `duplicate-registration.faultVerified` へ R02-03 のケース単位内訳を追記した（DB状態検査 `R02_03_SqliteRejectsDuplicateRequestId` が `Assert.Throws() Failure: No exception was thrown` で失敗し、一意制約の欠落を確認した旨）。残件：`evidence/challenge-briefs/` への `brief.md`／`fault.md` 原文の未収録（軽微補足。原文はリポジトリ内に存在しないため収録できず、未解消として残す）。 |
| F-03 | 解消済み | 再レビューで一次証跡により裏取り済み。派生指摘は F-07／F-08 へ分離され、本是正で対応した。 |
| F-04 | **解消** | `reports/comparison/results.json` の `baselineCommit` を短縮形 `62dbfdd` からフルSHA `62dbfddfe042781b7c7d9ade1a921aa9459ed3ef` へ是正し、`reports/first-run/results.json`・`experiments/manifest.json` の表記と揃えた。 |
| F-05 | **解消** | `reports/comparison/README.md` の旧表現「検出が最も弱かった誤実装B」を、「『応答＋件数だけの検査に対する脆弱性』が最も大きい誤実装B」へ訂正し、`reports/first-run/README.md` の訂正済み表現に統一した。 |
| F-06 | 解消済み | 再レビューで解消を確認済み。本是正での変更なし。 |
| F-07 | **解消** | (1) `tools/generate_report.py` の固定文「Gate 2・3 は未実施。比較実験は計測待ち。」を、各記録への参照文へ置き換えた（状態の固定文を埋め込まない形にし、再発を防ぐ）。(2) パイプライン対象外ルール（G1-05・G1-06・G2-01・G2-02・G3-01）の詳細「実行記録なし」を「本実行の対象外（記録は evidence/ を参照）」へ正常化した。ステータス `NOT_RUN` 自体は変更していない。(3) `reports/latest/` を是正コミット `ca749f4` 基準・クリーンな作業ツリー（`dirty: false`）で再生成した（コミット `848dfc3`）。中間コミット `87c6f4a`・`dirty: true` の生成は置き換え済み。Gate 1 の判定は再生成後も `ERROR`（このVMの VSTest 環境制約による）で変更なし。 |
| F-08 | **解消** | (1) `reports/comparison/proposal.md` の状態行を「独立レビュー済み（Gemini Neon、判定『条件つきで妥当』。条件は実施と記録へ反映済み）／比較実験は実施済み」へ更新した。(2) `docs/improvements.md` の検出経緯を、「保存内容の上書きそのものを捉えたのは保存内容をDBから読み直して比較する検査だけだった（単体テストでも1件失敗したが、競合時の副次的影響によるもので、上書き自体の検出ではない）」へ是正し、proposal.md・first-run README の記述と整合させた。 |
| F-09 | **未是正（本人判断待ち）** | 下表の対象一覧を作成したのみで、ファイルの書き換え（マスキング）はしていない。公開前に本人が要否を判断する。 |

## F-09 対象一覧（マスキング判断待ち）

リポジトリ外パス参照：

| ファイル | 箇所 | 内容 |
|---|---|---|
| `evidence/task-briefs/phase2.md` | 5行目（1箇所） | 製作仕様への参照 `~/workspace/career_research_20261110/GATE_BUILD_SPEC.md` |

ローカル絶対パス `/home/hatch/workspace/gate-lab-work/...` を含む行数（2026-12-29 実測。含まないファイルは省略）：

| ファイル | 含む行数 |
|---|---|
| `evidence/first-run/silent-overwrite/acceptance.xml` | 8 |
| `evidence/first-run/normal/gate1-unit-tests-vstest.txt` | 11 |
| `evidence/first-run/silent-overwrite/unit.xml` | 3 |
| `evidence/first-run/excessive-rejection/acceptance.xml` | 3 |
| `evidence/first-run/excessive-rejection/database.xml` | 3 |
| `evidence/first-run/silent-overwrite/database.xml` | 2 |
| `evidence/comparison/duplicate-registration/before.xml` | 2 |
| `evidence/comparison/duplicate-registration/after.xml` | 2 |
| `evidence/comparison/excessive-rejection/before.xml` | 2 |
| `evidence/comparison/excessive-rejection/after.xml` | 2 |
| `evidence/comparison/silent-overwrite/after.xml` | 2 |

対象は11ファイル・計40行。`reports/latest/` には含まれていない（再レビュー時点の確認どおり）。

## 残条件（Gate 2 が hold を維持する理由として残るもの）

1. F-01：GitHub Actions での Gate 1 正式PASS（VSTest/TRX・G1-04）の取得。
2. F-09：証跡ファイル内のローカル絶対パスのマスキング要否（本人の判断）。
3. F-02 軽微残件：出題原文（brief.md／fault.md）の未収録。
