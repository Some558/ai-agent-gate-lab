# 修正依頼登録APIの構成

通信失敗で同じ修正依頼を送り直しても作業を増やさず、過去の検収結果と修正対象の対応を保つ。

```text
POST /fix-requests → JSON 読み取り → サービスで4項目を先に検証
                                      ├─ 不正 → 400
                                      └─ RequestId で検索
                                           ├─ 未登録 → INSERT → 201
                                           ├─ 同じ内容 → 既存結果 → 200
                                           └─ 異なる内容 → 409
```

[ハンドラー](../src/FixRequestApi/FixRequestEndpoint.cs) がJSONの型エラーと構文エラーを400に揃え、[サービス](../src/FixRequestApi/Services/FixRequestService.cs) が登録・再送・競合を選ぶ。Instructionの前後の空白も値の一部。比較はOrdinalで行い、指定値を加工しない。

[EF Coreのコンテキスト](../src/FixRequestApi/Data/FixRequestDbContext.cs) をリクエストごとに生成する。既存データは追跡なしで検索する。保存は新規登録時の一度だけ。SQLite側でもRequestIdをBINARY照合の一意インデックスで保護する。

起動時にEnsureCreatedで空のDBにスキーマを作成する。既定は `fix-requests.db`。環境変数 `ConnectionStrings__FixRequests` で接続先を変更できる。既存DBの移行と同時書き込み時の応答保証は[範囲外](limitations.md)。

## 証拠の取り方

単体テストは保存先への呼び出しを観察する。独立テストは公開契約だけを使い、テストごとに専用の一時SQLiteファイルを指定する。プールを無効にした別接続で全行をId順に読み、5列の値を比較する。直接挿入の検査では別の内容でも同じ依頼番号がSQLiteで拒否されることを確認する。

[入力・応答と受け入れ条件](../rules/acceptance-criteria.md) ・ [台帳](../acceptance/required-cases.json)
