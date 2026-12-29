"""Render the human-readable catalog, or verify it against the case ledger and evidence."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "rules"
COUNTS = {"R-01": 1, "R-02": 3, "R-03": 4, "R-04": 1, "R-05": 20}
EXPECTED = {**dict.fromkeys(COUNTS, 1), **{f"G1-{i:02}": 1 for i in range(1, 7)},
            "G2-01": 2, "G2-02": 2, "G3-01": 3}


def load_ledger(path=ROOT / "acceptance/required-cases.json"):
    cases = json.loads(path.read_text())
    expected = {f"{rule.replace('-', '')}-{n:02}": rule
                for rule, count in COUNTS.items() for n in range(1, count + 1)}
    if (not isinstance(cases, list) or len(cases) != len(expected)
            or {c["id"]: c["rule"] for c in cases} != expected
            or len({c["test"] for c in cases}) != len(cases)):
        raise ValueError("必須ケースの欠落、重複またはルール不一致")
    for case in cases:
        test = case["test"]
        if test.count(".") < 2 or case["id"].replace("-", "_") not in test.split(".")[-1]:
            raise ValueError(f"完全修飾名とケースIDが不一致 {test}")
    return cases


def check_file(path):
    file = (ROOT / path).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file() or not file.stat().st_size:
        raise ValueError(f"根拠ファイルがありません {path}")


def validate(rules):
    if len(rules) != len(EXPECTED) or {r["id"]: r["gate"] for r in rules} != EXPECTED:
        raise ValueError("ルールIDの欠落、重複またはゲート不一致")
    cases = load_ledger()
    for rule in rules:
        for key in ("name", "requirement", "why", "decision"):
            if not isinstance(rule[key], str) or not rule[key].strip():
                raise ValueError(f"{rule['id']} {key} が空欄")
        for key in ("verification", "evidence"):
            if not isinstance(rule[key], list) or not rule[key] or not all(
                    isinstance(x, str) and x.strip() for x in rule[key]):
                raise ValueError(f"{rule['id']} {key} が不正")
        for path in rule["evidence"]:
            check_file(path)
        expected = [c["id"] for c in cases if c["rule"] == rule["id"]]
        if sorted(rule["requiredCases"]) != sorted(expected):
            raise ValueError(f"{rule['id']} の必須ケースが台帳と不一致")
        if Path(rule["decision"]).parent != Path("evidence/decisions"):
            raise ValueError("判断記録の保存先が不正")
        if rule["status"] == "approved":
            check_file(rule["decision"])
        elif rule["status"] != "pending-review":
            raise ValueError("承認状態が不正")


def render(rules):
    lines = ["# ルールカタログ", "", "[正本](catalog.json) から自動生成。"
             "pending-review は本人の判断待ち。根拠欄には今後の検査手順も含む。", "",
             "| ID | Gate | 確認内容 | なぜ入れたか | 承認状態 |", "|---|---|---|---|---|"]
    for r in rules:
        lines.append(f"| {r['id']} | {r['gate']} | [{r['name']}](#{r['id'].lower()}) "
                     f"| {r['why']} | {r['status']} |")
    for r in rules:
        links = "、".join(f"[{p}](../{p})" for p in r["evidence"])
        lines.extend(["", f"## {r['id']}", "", f"**{r['name']}**　{r['requirement']}", "",
                      f"- 理由　{r['why']}", f"- 方法　{'、'.join(r['verification'])}",
                      f"- 必須ケース　{'、'.join(r['requiredCases']) or '該当なし'}",
                      f"- 根拠・手順　{links}", f"- 判断記録　`{r['decision']}` （{r['status']}）"])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    rules = json.loads((RULES / "catalog.json").read_text())
    markdown = render(rules)
    path = RULES / "catalog.md"
    if args.generate:
        path.write_text(markdown)
    else:
        validate(rules)
        if path.read_text() != markdown:
            raise ValueError("catalog.md が古いため --generate で再生成してください")
        print(f"カタログ {len(rules)} 件を確認")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError) as exc:
        raise SystemExit(str(exc))
