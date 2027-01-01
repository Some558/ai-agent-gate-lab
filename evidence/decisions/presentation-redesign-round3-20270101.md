# 判断記録｜第3ラウンド　アイコンで追う検収フロー

2027-01-01

## 本人の指示（第2ラウンドへの評価、原文）

「いやー、ダメですね。これじゃあ文字の羅列なので、基本的にはシステムのアイコンとかで機能の説明を軽くしてあるぐらいで、視覚的に分かりやすく、文字を極力減らして視覚的に分かりやすくするというのがとてもポイントなので、これじゃあ絶対に見てもらえません。むしろそこのセンスがないと判定されます。」

## 変更内容

- [結果ページ](../../reports/latest/index.html) の冒頭 `.ov` と専用CSSを変更した。発注書、ロボット、歯車、虫眼鏡、承認者、盾を、太い輪郭と丸い線端のインラインSVGで描いた。緑の矢印で本線をつなぎ、各ゲートからの赤い線は下で合流させてAI実装へ戻した。スマホでは本線を縦にして、左側に戻り矢印を置いた。
- 数字は対応する工程のそばに置いた。下段では、誤実装を捕捉する実験と、素通りした誤実装を止める改善を、共通の虫の絵で示した。ローカルの ERROR と正式な PASS の違い、数字の出典リンクは、実行記録の直前に移した。`.ticket` 以降は変更していない。
- [README](../../README.md) の冒頭をタイトル、矢印のフロー、主要な実測値、結果ページへのリンクに絞った。「ゲート自体の実証」以降は維持した。
- 本記録に判断の根拠と表示の計測結果を残した。静的HTMLを直接編集し、生成器は使用していない。

## 数字と判定の出典

| 表示 | 確認した記録 |
|---|---|
| 承認ルール 14件 | [ルールカタログ](../../rules/catalog.md) の承認状態と[本人の一括承認](final-approval.md) |
| Gate 1 テスト 35/35、必須 29/29 | [初回検出実験](../../reports/first-run/results.json) の正常実装（`id: normal`）。`suites` の単体・HTTP結合・DBの合計と `requiredCases`。xUnit コンソールランナーによる実測。 |
| このリポジトリの初回 REJECT → 正式PASS | [初回の変更範囲検査 G1-02](final-approval.md) と [GitHub Actions での Gate 1 正式PASS](../independent-reviews/gate2-final.md)。[ローカル実行記録](../../reports/latest/gate-summary.md) の ERROR は実行環境の制約による。 |
| Gate 2 hold → pass、初回指摘6件 | [初回レビュー](../independent-reviews/gate2-review.md) の F-01〜F-06、[是正回答](../independent-reviews/gate2-review-response.md)、[再レビュー](../independent-reviews/gate2-rereview.md)、[最終確認](../independent-reviews/gate2-final.md) |
| Gate 3 承認済み | [本人の最終承認](final-approval.md) の「Gate 3 最終承認の記録」。図の並びは検収手順を示す。実際の承認時点では Gate 2 は hold で、その後の [最終確認](../independent-reviews/gate2-final.md) で pass となった。 |
| 誤実装の検出 3/3、見逃し 0 | [初回検出実験](../../reports/first-run/results.json) の `detectionSummary` |
| 素通り PASS → REJECT | [比較実験](../../reports/comparison/results.json) の `targets.silent-overwrite`。保存内容の比較を加える前後の判定。 |

## ファーストビューの自己計測

指定の Chromium Headless Shell（chromium_headless_shell-1259）で、変更前と変更後のHTMLのコピーに同じ計測スクリプトを挿入した。`--window-size=1440,900 --dump-dom` で、スクロール前の画面と交差する各要素の直下のテキストノードを取得し、空白を除いて集計した。マストヘッドも含め、空白だけのノードは項目に数えていない。

| 対象 | 可視文字数 | 項目数 |
|---|---:|---:|
| [第2ラウンド](presentation-redesign-round2-20270101.md) | 945字 | 75 |
| 第3ラウンド | **196字** | **42** |

上限315字以内。注記の上端は画面上端から912pxの位置にある。`--screenshot` で取得した1440×900の画像で、本線、差し戻し、実験、改善が一画面で見えることを確認した。390px幅では縦並びと戻り矢印、数字の折り返し、横方向のはみ出しを確認した。

計測環境では Chromium のプロセス内通信に制約があったため、起動時にローカルのソケットペア用の互換処理を一時的に読み込んだ。計測用コピー、互換処理、画像はすべて `/tmp` に置いた。
