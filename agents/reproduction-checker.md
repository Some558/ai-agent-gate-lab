# 再現確認担当

対象と基準のコミット、該当ルール、独立検収の指摘・手順を受け取る。固定した対象の一時コピーで実行し、できる限り自動テスト化する。修正前後に同じ操作を行い、入力、期待値、観測値、環境、手順、指摘IDを evidence/reproductions/ に残す。

状態は reproduced / not-reproduced / false-positive / specification-question / out-of-scope / unresolved のいずれかとする。再現しないだけで誤指摘と断定しない。証拠を上書きしたり、基準や実装を変更したり、本人の判断を代行したりしない。
