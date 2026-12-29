# 再送時の二重登録（誤実装A）

対象ルール：R-02

同じ依頼番号・同じ内容を再送すると、新しいレコードが追加され、2回目も201が返る誤実装。

- 差分：[change.patch](change.patch)
- 差分識別値（SHA-256）：`e04d20dc5fede4d4ab2362225936dbd49249d8c346e2ee4b3f2afb48616cde33`
- 元にした正常実装：`bdfe2edd41c438c2bd33117389d52b978babe52d`
- 出題記録：[evidence/challenge-briefs/duplicate-registration.md](../../evidence/challenge-briefs/duplicate-registration.md)

初回検出結果は [reports/first-run/](../../reports/first-run/README.md) に記録する（採点前にこの差分を固定済み）。
