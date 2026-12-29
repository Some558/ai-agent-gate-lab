# 正当な別依頼の拒否（誤実装C）

対象ルール：R-04

依頼番号が異なるのに、内容が同じだという理由で2件目を409で拒否してしまう誤実装。

- 差分：[change.patch](change.patch)
- 差分識別値（SHA-256）：`01798b3903381b12beda923e92790dfe2777f7130780428067428b89c183de0c`
- 元にした正常実装：`bdfe2edd41c438c2bd33117389d52b978babe52d`
- 出題記録：[evidence/challenge-briefs/excessive-rejection.md](../../evidence/challenge-briefs/excessive-rejection.md)

初回検出結果は [reports/first-run/](../../reports/first-run/README.md) に記録する（採点前にこの差分を固定済み）。
