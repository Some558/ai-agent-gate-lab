# 検証記録　G1-02 記録系レーン導入（2026-12-29）

## 背景

- 従来の G1-02（変更範囲の制限）は、記録のみのコミット（`2057453` マスキング、`f140f24` Gate 3 記録）も許可外として REJECT していた
- `2057453` を対象とした GitHub Actions 初回実行（run `52521438965`）はこの判定で失敗し、Gate 1 の正式PASSは未取得のままだった
- 対策として、証跡・レポート・文書・ルール記録だけの変更を、Gate 3 の承認記録を伴う場合に限り通す「記録系レーン」を G1-02 に追加した

## 改訂の根拠

- 本人の承認（2026-12-29 21:35）「記録系レーンを追加して再実行する」
- 判断記録は `evidence/decisions/change-scope.md` の「改訂記録（2026-12-29）記録系レーンの追加」に残した

## 実装内容（レーン導入コミット `086b03af2a1be2eabf771412edbeeed3e5a97a82`）

- 制作　Codex Astra 6.3（max＋fast）。変更は指定6ファイルのみで、検収で差分を全件確認済み
- `rules/catalog.json`／`rules/catalog.md`　G1-02 の要件と検証方法を改訂し、カタログを再生成
- `rules/change-scope.json`　`recordsLane` を追加（レーン対象パスと、伴うべき記録の条件）
- `tools/check_scope.py`　`records_lane()` を実装。ポリシーは従来どおり基準（base）コミット側から読む
- `tools/test_gate.py`　記録系レーンの単体テスト9件を追加
- `evidence/decisions/change-scope.md`　改訂記録を追記

### レーンの条件

- 変更の全てが記録系パス（`evidence/**`、`reports/**`、`docs/**`、`rules/**`、`README.md`、`PHASE1_REPORT.md`）で完結する
- 判断・承認・レビューの記録（`evidence/decisions/**`、`evidence/independent-reviews/**`、`evidence/` 直下の記録用 `.md` ファイル）のいずれかを伴う
- シンボリックリンクは対象外。実装（`src/`）・テスト（`tests/`）・ツール（`tools/`）・受け入れ条件（`acceptance/`）への変更が1件でも混ざれば従来どおり REJECT

## ローカル検証の実測（導入担当コーディネーターの実測）

### 正例（レーン適用で通過）

- スクラッチクローンで新ポリシーを基準側に置いた条件で実施
- マスキングコミット範囲（16ファイル）　「記録系レーン適用」で exit=0
- Gate 3 記録コミット範囲（1ファイル）　「記録系レーン適用」で exit=0

### 負例（従来どおり REJECT）

- 本体コード（src）変更＋記録　REJECT
- reports のみ（伴う記録なし）　REJECT
- ツール（tools）変更＋記録　REJECT
- レーン導入差分自身を旧ポリシー基準で判定　REJECT（レーンは自己承認できない）

### その他の確認

- 単体テスト　新規9件は全合格。カタログ検査も合格
- 既存の失敗1件（test_catalog の status subTest）は変更前からある無関係のもので、CI の対象外

## レーン導入コミットの位置づけ

- 導入コミット `086b03a` の push で走る Actions 実行は、基準側の旧ポリシーで判定されるため REJECT が設計どおりの見込み（本記録の作成時点では未確認）
- 本記録のコミットはレーン導入後の最初の記録系コミットであり、この push の Actions 実行が正式PASSの本命（全ステージが現行ツリーで実行される）

## この後の手順

- Actions の正式判定（Gate 1 の正式PASSかどうか）は、ブラウザ確認で実測する
- 正式PASSが確認できたら、Gate 2 を pass へ進める記録を `evidence/independent-reviews/` に作成する。それまでは Gate 2 は hold のまま
- その後に、リポジトリの Public 化と Pages 設定を行う

## 本記録の作成・push の許可

- 本人の明示回答（2026-12-29 21:46）「検証記録のpushとGate 2記録まで続けてよい」
