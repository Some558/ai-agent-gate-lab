# 409応答時の既存内容の上書き（誤実装B）

対象ルール：R-03

同じ依頼番号で異なる内容を送ると、応答は409で登録件数も1件のまま。しかし保存済みの内容が新しい内容に書き換わっている誤実装。本実験室の中心となる検体。

- 差分：[change.patch](change.patch)
- 差分識別値（SHA-256）：`0eee1cc357d348bf55e448be83ae3b9390c297442e9559e5fbb37db914083dc3`
- 元にした正常実装：`bdfe2edd41c438c2bd33117389d52b978babe52d`
- 出題記録：[evidence/challenge-briefs/silent-overwrite.md](../../evidence/challenge-briefs/silent-overwrite.md)

初回検出結果は [reports/first-run/](../../reports/first-run/README.md) に記録する（採点前にこの差分を固定済み）。
