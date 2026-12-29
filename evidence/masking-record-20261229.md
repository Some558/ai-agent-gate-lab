# F-09 マスキング実施記録（2026-12-29）

## 根拠

- Gate 2 再レビュー指摘 F-09（証跡ファイル内のローカル絶対パス）への本人の判断：2026-12-29「マスキングして」
- 実施：2026-12-29、公開（GitHub リポジトリ作成）に先立って作業ツリーへ適用し、本記録と同一コミットで固定した

## 置換ルール

| 置換前（パターン） | 置換後 |
|---|---|
| `/home/` + VMユーザー名 + `/workspace/ai-agent-gate-lab` | `[workspace]/ai-agent-gate-lab` |
| `/home/` + VMユーザー名 + `/workspace/gate-lab-work` | `[workspace]/gate-lab-work` |
| `~/workspace/` | `[workspace]/` |

- 置換したのはパス文字列のみ。テスト結果・実測値・記録の内容は変更していない
- 置換後も XML／JSON としての形式妥当性を確認済み

## 対象ファイル（15件）

- `evidence/first-run/silent-overwrite/acceptance.xml`、`unit.xml`、`database.xml`
- `evidence/first-run/excessive-rejection/acceptance.xml`、`database.xml`
- `evidence/first-run/normal/gate1-unit-tests-vstest.txt`
- `evidence/comparison/duplicate-registration/before.xml`、`after.xml`
- `evidence/comparison/excessive-rejection/before.xml`、`after.xml`
- `evidence/comparison/silent-overwrite/after.xml`
- `evidence/independent-reviews/gate2-rereview.md`、`gate2-rereview.json`、`gate2-rereview-response.md`（F-09 対象一覧の引用部分を含む）
- `evidence/task-briefs/phase2.md`（リポジトリ外の製作仕様への参照）

## 事前確認

- 対象パスは開発用VM上の作業パス（ユーザー名・フォルダ構造）のみで、本人の実名・メールアドレス・住所・電話番号等の個人情報は含まれていないことを、evidence／reports／docs／rules 全体の走査で確認した

## 履歴側の範囲（書き換えていない）

- 過去コミット `c8e5ed8` から `234bdfc` までの10コミットには、同一ファイルに置換前のパスが含まれる
- 証跡がコミットSHAを参照しているため、履歴の書き換えは行っていない。公開後も過去コミットを辿れば置換前のパスが見える状態であることを、ここに明記する
