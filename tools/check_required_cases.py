"""Read VSTest TRX definitions and results, without trusting display names or test counts."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from check_catalog import load_ledger, ROOT


class TrxError(Exception):
    pass


def read_trx(path):
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as exc:
        raise TrxError(f"TRXを取得できません {path.name}") from exc
    definitions = {}
    for definition in root.findall("./{*}TestDefinitions/{*}UnitTest"):
        method = definition.find("{*}TestMethod")
        key = definition.get("id")
        if key in definitions or not key or method is None:
            raise TrxError("TRXのテスト定義が不正")
        cls = method.get("className", "").split(",")[0]
        name = method.get("name")
        if not cls or not name:
            raise TrxError("TRXに完全修飾名がありません")
        definitions[key] = f"{cls}.{name}"
    results = []
    for result in root.findall("./{*}Results/{*}UnitTestResult"):
        test = definitions.get(result.get("testId"))
        outcome = result.get("outcome")
        if not test or not outcome:
            raise TrxError("TRXに対応する定義または結果がありません")
        status = {"Passed": "PASS", "NotExecuted": "SKIP", "Skipped": "SKIP"}.get(outcome, "REJECT")
        results.append((test, status))
    if not results:
        raise TrxError(f"実行結果が0件です {path.name}")
    summary = root.find("{*}ResultSummary")
    if summary is not None:
        counters = summary.find("{*}Counters")
        if counters is not None and counters.get("total") != str(len(results)):
            raise TrxError("TRXの集計件数が結果明細と不一致")
        if summary.get("outcome") in ("Aborted", "Error", "Timeout"):
            raise TrxError("テスト実行が中断されました")
    return results


def match_cases(ledger, results):
    counts = Counter(name for name, _ in results)
    outcomes = dict(results)
    return [{**case, "status": ("REJECT" if counts[case["test"]] > 1
                                else outcomes.get(case["test"], "MISSING"))} for case in ledger]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("trx", nargs="+", type=Path, help="TRXファイルまたはディレクトリ")
    parser.add_argument("--ledger", type=Path, default=ROOT / "acceptance/required-cases.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    ledger = load_ledger(args.ledger)
    results = []
    for path in args.trx:
        files = sorted(path.rglob("*.trx")) if path.is_dir() else [path]
        if not files:
            raise TrxError("TRXがありません")
        for file in files:
            results.extend(read_trx(file))
    cases = match_cases(ledger, results)
    if args.output:
        args.output.write_text(json.dumps(cases, ensure_ascii=False, indent=2) + "\n")
    failures = [case for case in cases if case["status"] != "PASS"]
    for case in failures:
        print(case["id"], case["status"], case["test"])
    print(f"必須ケース {len(cases) - len(failures)}/{len(cases)} 合格")
    return int(bool(failures))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except TrxError as exc:
        print(exc, file=sys.stderr)
        sys.exit(2)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        sys.exit(str(exc))
