# ai-agent-gate-lab 第1弾 実装報告

2026年12月29日 UTC　｜　区分 `actual-development`

**Gate 1　ERROR（終了コード2）**　[結果ページ](reports/latest/index.html) ・ [Markdown](reports/latest/gate-summary.md) ・ [JSON](reports/latest/gate-summary.json)

発注履歴、変更範囲、カタログの検査は合格した。G1-03のNuGet復元時に、実行環境が公式フィードへの通信を拒否した（NU1301）。ロック固定、ソリューションのビルド、通常の整形検査、xUnit 3プロジェクトの実行と必須ケース全件合格は未達。Gate 1の合格、マージ承認、公開の判断はできない。

## 1. 成果物

| 場所 | 役割と今回の内容 |
|---|---|
| [発注記録](evidence/task-briefs/phase1.md)・[担当指示](agents/implementer.md) | 発注日、目的、対象、受け入れ条件を実装前に記録。実装担当と後工程の4担当の指示を分離 |
| [rules](rules/catalog.md) | 5条件、運用9ルール、採用理由、変更許可、レビューと機械検査結果のJSON Schema |
| [src/FixRequestApi](src/FixRequestApi/Program.cs) | POST /fix-requests だけのMinimal API。入力検査、登録、再送、競合。EF Core、SQLite、RequestId一意インデックス |
| [tests](tests/UnitTests/FixRequestServiceTests.cs) | 検証優先、採番、再送、Ordinal比較、別依頼を確認する単体テスト |
| [acceptance](acceptance/required-cases.json) | WebApplicationFactoryによるHTTP検査と実SQLiteファイルの別接続・全列比較。必須台帳29件、追加のDB-01 |
| [tools](tools/run_gate1.sh)・[CI](.github/workflows/gate.yml) | 第9.1の1〜11をローカルと5ジョブで共用。TRXの完全修飾名と個別結果から集計。第2弾の4ツールと3ワークフローは未実装を明示して終了2 |
| [site](site/template.html)・[reports](reports/README.md) | 判定、対象SHA、理由、測定値、ゲートの進捗、ルールカードを1枚のHTMLに出力。初回成績、教材用比較、実開発を分離 |
| [README](README.md)・[docs](docs/gate-design.md) | 16節の導線、設計、実験計画、改善記録の型、既知の限界、導入方法、面談Q&A全15問 |
| [experiments](experiments/README.md)・[evidence](evidence/README.md) | 比較検体、出題、独立検収、再現、判断、初回実行を保管する雛形。未実施の成績や承認は記入していない |
| [Dockerfile](Dockerfile)・[compose.yaml](compose.yaml)・[replay.sh](replay.sh) | 履歴付きのソースを読取専用で渡し、一時コピーで検査。checkは現在の実装、比較モードは検体確定待ち |

## 2. SDKと依存関係

[global.json](global.json) で .NET SDK 10.0.405、rollForward は latestPatch。実測も10.0.405。Linux x86_64、.NET / ASP.NET Core ランタイムは10.0.16。Python 3.12.3。Nullableと.NET 10の解析を有効化した。

[中央管理](Directory.Packages.props) の直接参照は次のとおり。公式ページに該当版の掲載を確認した。復元時の解決結果は得られていない。

| パッケージ | 指定版 |
|---|---|
| Microsoft.EntityFrameworkCore.Sqlite | [10.0.16](https://www.nuget.org/packages/Microsoft.EntityFrameworkCore.Sqlite/10.0.16) |
| Microsoft.AspNetCore.Mvc.Testing | [10.0.16](https://www.nuget.org/packages/Microsoft.AspNetCore.Mvc.Testing/10.0.16) |
| Microsoft.NET.Test.Sdk | [17.14.1](https://www.nuget.org/packages/Microsoft.NET.Test.Sdk/17.14.1) |
| xunit | [2.9.3](https://www.nuget.org/packages/xunit/2.9.3) |
| xunit.runner.visualstudio | [3.1.5](https://www.nuget.org/packages/xunit.runner.visualstudio/3.1.5) |

Dockerは `mcr.microsoft.com/dotnet/sdk:10.0.405` を指定。外部Actionは [checkout v6.0.2](https://github.com/actions/checkout/releases/tag/v6.0.2)、[setup-dotnet v5.1.0](https://github.com/actions/setup-dotnet/releases/tag/v5.1.0)、[upload-artifact v6.0.0](https://github.com/actions/upload-artifact/releases/tag/v6.0.0)、[download-artifact v7.0.0](https://github.com/actions/download-artifact/releases/tag/v7.0.0) のコミットSHAで固定した。Dockerイメージの取得とActionsの実行は未確認。

## 3. 実行結果

指定のDOTNET_ROOT、PATH、DOTNET_CLI_TELEMETRY_OPTOUT、TMPDIRを設定した。書き込み可能な一時領域にCLIホームとNuGetキャッシュを分離した。MSBuildのプロセス間通信制限を受け、単一ノードでも再試行した。

| 実行コマンド | 結果 |
|---|---|
| `dotnet --info`、`dotnet --version` | SDK 10.0.405 を確認 |
| `dotnet restore`、`dotnet restore -m:1 --verbosity normal` | 失敗。プロセス間通信が制限され、単一ノードではNuGetへの接続拒否 NU1301 |
| `dotnet restore --locked-mode` | 失敗。復元失敗で生じた空のロックではNU1004。空のロックを退避して再試行するとNU1301 |
| `dotnet build -c Release -warnaserror` | 終了1。復元時にNU1301。コンパイルまで到達せず |
| `dotnet build -c Release -warnaserror --no-restore` | 終了1。復元失敗による依存関係の不一致 |
| `dotnet format --verify-no-changes` | 終了1。復元に失敗。--no-restore でもMSBuildワークスペースの読み込みに失敗 |
| `dotnet format whitespace --folder . --include <対象のC#ファイル> --verify-no-changes` | 終了0。対象18ファイル、変更0。空白・改行の検査のみ |
| `dotnet test <プロジェクト> -c Release --no-build --logger trx` | 3件とも終了1。ビルド済みテストDLLがなく、テスト実行前に停止。TRXなし |
| `python3 tools/check_catalog.py` | 14件のID、理由、必須欄、台帳、根拠の実在、Markdown一致を確認 |
| `python3 tools/test_gate.py -v` | 6件合格。試験用TRXによる欠落、Skip、重複、失敗、空、破損、異なる完全修飾名の検査を含む |
| `bash tools/run_gate1.sh` | **ERROR / 2**。再実行でもNU1301。実測結果を [reports/latest](reports/latest/gate-summary.md) に生成 |

### 正式なテスト集計

「定義」はソース上のFact数。「—」は実測なし。テスト実行に至らず、合計・合格・失敗・Skipの確定値は得られなかった。

| プロジェクト | 定義 | 必須台帳 | 実行合計 | 合格 | 失敗 | Skip |
|---|---:|---:|---:|---:|---:|---:|
| UnitTests | 5 | 対象外 | — | — | — | — |
| AcceptanceTests | 28 | 28 | — | — | — | — |
| DatabaseStateTests | 2 | 1 | — | — | — | — |
| 合計 | 35 | 29 | — | — | — | — |

R-01は1件、R-02は同一再送・JSON順序変更・直接重複挿入の3件、R-03は4件、R-04は1件、R-05は20件。DB-01は文字列表現と複数行保護の追加検査。台帳とFact・Traitの静的対応を確認した。

### 正式判定と分けて実施した確認

- SDKのASP.NET Core共有フレームワークと実装のハンドラー、契約、サービス、エンティティを一時プロジェクトでReleaseビルドした。警告・エラーとも0。DefaultHttpContext経由で50回の入力を試し、採番、再送、競合、欠落・型違い・不正JSON、検証前のDB検索がないことを確認した。
- 同じ50回の操作を一時的な別の保存アダプターでも実行した。Python標準のSQLite 3.45.1で仕様どおりの表を作り、別接続で全列を再取得した。直接の重複挿入は2067で拒否され、最後の4行は全列不変だった。実際のEF Coreモデル、起動時の配線、WebApplicationFactory、xUnitはこの確認に含まれない。
- 一時cloneで許可内のC#追加を許可し、rulesへの新規ファイル、独立テストの移動、ステージ済みcsproj変更を拒否した。プレースホルダ4ツールの終了値は各2。
- YAMLの構文、Shellの構文、両Schemaを確認。レビュー形式は仕様例のSHAをテスト用に置換して検証した。初回の集計で空の詳細欄がスキーマ不一致になったため、実行状態を記録するよう生成器を修正し再検証した。
- 生成HTMLの判定・理由・分母とJSON、Markdownが一致。3ゲート、14カード、必須29件、計測待ち8セル、リンク29件の宛先、外部読込なしを検査した。判定文字は840px付近のサイズを調整し、360〜1280pxの9幅でフォント寸法と欄の幅を照合した。ChromiumはVMの制限で起動できず、描画・操作の実機確認は未実施。

## 4. 履歴と未達事項

既存の `.git` は初期化済みでコミットがなく、サンドボックスで読み取り専用だった。既存領域は変更せず、同じ作業ツリーに別のローカルGit管理領域 `.phase1-git` を用意した。権限リクエストは自動承認側で `approval request failed` と却下され、理由の詳細は返らなかった。NuGet接続、ビルド・整形、ブラウザ検証、ゲート再実行の権限拡大も利用できなかった。

| 順 | 内容 |
|---|---|
| 1 | `a583be1` 発注記録、基準、指示書、プロジェクトの骨格 |
| 2 | `3599ced` 独立テストと必須台帳 |
| 3 | `6fd467b` APIと単体テスト |
| 4 | `c1811ee` ツール、CI、ページ、ドキュメント。今回の判定対象 |
| 5 | 本報告と実行結果。対象コミットを変えずに別コミットで保存 |

このVM上では作業ルートで `git --git-dir=.phase1-git --work-tree=. log --oneline` を使う。通常の `git log` は元の空の管理領域を見る。別添の `phase1.bundle` は履歴付き。新規ディレクトリへ `git clone phase1.bundle gate-lab-copy` すると通常のGit操作で確認できる。GitHubへの作成・送信・公開は行っていない。

### 完了に必要な環境と再検査

1. NuGetに接続できる環境、または推移依存も含む承認済みローカルフィードが必要。このVMに必要なパッケージキャッシュはなかった。失敗時の空の `packages.lock.json` はコミットしていない。
2. 履歴付きコピーで `dotnet restore` を成功させ、4件のロックの解決版と内容を確認する。ロック追加は通常実装の範囲外なので、基盤変更として固定する。以降は `dotnet restore --locked-mode` を使う。
3. ロックを含む基準SHAを指定して `bash tools/run_gate1.sh --base <基準SHA>` を再実行する。Release・解析・整形、3つのTRX、全必須ケース、最終判定0とページを確認する。ブランチの基準変更は本人の判断対象とする。
4. Docker未導入のためDockerfile、Compose、replay.shのコンテナ実行は未検証。GitHub Actionsも未実行。比較モードと第9.1の12「ゲート自身の試験」は検体固定後の第2弾で必須化する。

## 5. 本人の判断待ち点

- **仕様と全14ルール**　完成物を見て本人が判断する方針。全て `pending-review`。decisionは今後の記録先を示す。競合時の409と既存行維持、同内容の別番号を登録する方針、SQLiteの保証範囲を含めて確認する。
- **Git identityとライセンス**　仮のローカル設定は `gate-lab-dev <gate-lab-dev@localhost>`。公開前に本人のidentityに差し替える。既存履歴の著者も変更する場合はSHAが変わるため証跡の更新と再検査が必要。指定どおりMITを採用し、著作権者はプロジェクト貢献者の表記にした。公開時の名義を確認する。
- **検収・公開**　正式なGate 1の通過後に独立検収、本人判断、正常実装SHA、GitHubの作成・公開範囲と公開可否を確定する。未実施の承認記録は作成していない。

## 6. 第2弾

出題側に検査を見せず、二重登録、409時の上書き、別依頼の過剰拒否の差分を採点前に固定する。[実験計画](docs/experiment-protocol.md) に従って取りこぼしを含む初回成績を保存し、教材用の改善前後を同一入力・同一検体で比較する。現状のパッチは説明のみ。

Gate 2は[独立検収指示](agents/independent-reviewer.md)と[レビュー形式](rules/review.schema.json)を使い、対象SHA、根拠、再現結果、重大指摘の解決を確認する。Gate 3は本人が判断を記録する。Pagesは承認済みの結果に限定し、実機表示・公開リンク・非公開情報を確認してから公開する。
