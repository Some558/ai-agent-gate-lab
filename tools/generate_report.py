"""One structured result for the local report, GitHub Job Summary and static page."""
import argparse
from datetime import datetime, timezone
import html
import json
import os
from pathlib import Path
import platform
from string import Template

from check_catalog import RULES, load_ledger, validate
from check_required_cases import TrxError, match_cases, read_trx
from check_scope import git, initial, resolve

CHECKS = {
    "preflight": ("発注と基準の事前記録", "G1-01"),
    "scope": ("変更範囲", "G1-02"),
    "catalog": ("ルールカタログ", "G1-04"),
    "restore": ("NuGet 依存関係の復元", "G1-03"),
    "build": ("Release ビルド・静的解析", "G1-03"),
    "format": ("フォーマット", "G1-03"),
    "unit": ("単体テスト", "G1-03"),
    "acceptance": ("HTTP 結合テスト", "G1-04"),
    "database": ("DB 状態検査", "G1-04"),
    "required": ("必須ケース照合", "G1-04"),
}
SUITES = ("unit", "acceptance", "database")
GATES = ("機械チェック", "独立AI検収", "本人の判断")
LABEL = {"PASS": "PASS", "REJECT": "REJECT", "ERROR": "ERROR", "NOT_RUN": "未実施",
         "MISSING": "欠落", "SKIP": "Skip"}
SYMBOL = {"PASS": "✓", "REJECT": "×", "ERROR": "!", "NOT_RUN": "–", "MISSING": "!", "SKIP": "–"}
DEFAULT_DETAIL = {"PASS": "確認済み", "REJECT": "検査条件に不合格", "ERROR": "実行エラー",
                  "NOT_RUN": "実行記録なし"}


def read_json(path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def combine(statuses):
    if "ERROR" in statuses:
        return "ERROR"
    if any(s in ("REJECT", "MISSING", "SKIP") for s in statuses):
        return "REJECT"
    if not statuses or "NOT_RUN" in statuses:
        return "NOT_RUN"
    return "PASS"


def record(key, name, status, detail=""):
    return dict(id=key, name=name, status=status, detail=detail or DEFAULT_DETAIL[status])


def build_summary(directory, base, rules):
    checks = {}
    for key, (name, _) in CHECKS.items():
        data = read_json(directory / f"{key}.json", {})
        status = data.get("status", "NOT_RUN")
        checks[key] = record(key, name, status if status in DEFAULT_DETAIL else "ERROR", data.get("code", ""))
    suites, outcomes = [], []
    for key in SUITES:
        check = checks[key]
        counts = dict(total=None, passed=None, failed=None, skipped=None)
        if check["status"] != "NOT_RUN":
            try:
                rows = read_trx(directory / key / f"{key}.trx")
                states = [status for _, status in rows]
                counts.update(total=len(rows), passed=states.count("PASS"), failed=states.count("REJECT"),
                              skipped=states.count("SKIP"))
                check["status"] = combine([check["status"], *states])
                check["detail"] = f"{counts['passed']}/{counts['total']} 件合格"
                if key != "unit":
                    outcomes.extend(rows)
            except TrxError as exc:
                check.update(status="ERROR", detail=str(exc))
        suites.append(dict(id=key, status=check["status"], **counts))

    try:
        ledger = load_ledger()
    except (ValueError, OSError, KeyError, TypeError):
        ledger = []
        checks["required"].update(status="REJECT", detail="必須ケース台帳が不正")
    cases = match_cases(ledger, outcomes)
    if not outcomes:
        for case in cases:
            case["status"] = "NOT_RUN"
    if checks["required"]["status"] == "PASS":
        if not outcomes or not ledger:
            checks["required"].update(status="ERROR", detail="実行証跡なし")
        elif any(case["status"] != "PASS" for case in cases):
            checks["required"].update(status="REJECT", detail="必須ケースに欠落・Skip・失敗あり")
        else:
            checks["required"]["detail"] = f"{passed(cases)}/{len(cases)} 件合格"

    rules_report = []
    for r in rules:
        key = r["id"]
        related = [case for case in cases if case["rule"] == key]
        if related:
            status = combine([case["status"] for case in related])
            failed = [f'{c["id"]} {LABEL[c["status"]]}' for c in related
                      if c["status"] not in ("PASS", "NOT_RUN")]
            detail = "" if status == "NOT_RUN" else f"{passed(related)} / {len(related)} 件合格"
            if failed:
                detail += "　" + "、".join(failed)
            if key == "R-03" and any(".PersistenceTests." in test and result != "PASS"
                                     for test, result in outcomes):
                status, detail = "REJECT", "DB-01 保存値の比較に失敗"
        else:
            steps = [checks[s] for s, (_, owner) in CHECKS.items() if owner == key]
            status = combine([step["status"] for step in steps])
            detail = "、".join(step["name"] for step in steps if step["status"] == status and status != "NOT_RUN")
            if not steps:
                # No pipeline stage owns this rule; its records live outside this run.
                detail = "本実行の対象外（記録は evidence/ を参照）"
        rules_report.append(record(key, r["name"], status, detail))

    verdict = combine([item["status"] for item in checks.values()])
    if verdict == "NOT_RUN":
        verdict = "ERROR"
    if verdict == "PASS" and (len(cases) == 0 or passed(cases) != len(cases)):
        verdict = "REJECT"
    gates = [record(str(n), title, verdict if n == 1 else "NOT_RUN")
             for n, title in enumerate(GATES, 1)]
    env = dict(targetCommit=os.getenv("GATE_TARGET") or resolve("HEAD"), criteriaCommit=base,
               sampleId="actual-development", dirty=bool(git("status", "--porcelain").strip()),
               sdk=read_json(directory / "restore.json", {}).get("sdk"),
               platform=f"{platform.system()} / {platform.machine()}",
               executedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"),
               runId=os.getenv("GITHUB_RUN_ID"))
    return dict(schemaVersion=1, implementation="FixRequestApi", verdict=verdict, environment=env,
                checks=list(checks.values()), suites=suites, cases=cases, rules=rules_report, gates=gates)


def passed(rows):
    return sum(item["status"] == "PASS" for item in rows)


def ratio(rows):
    if not rows:
        return "—"
    if all(item["status"] == "NOT_RUN" for item in rows):
        return f"—/{len(rows)}"
    return f"{passed(rows)}/{len(rows)}"


def metrics(data):
    tests = data["suites"]
    total = "—" if any(s["total"] is None for s in tests) else (
        f"{sum(s['passed'] for s in tests)}/{sum(s['total'] for s in tests)}")
    return [(total, "テスト合格"), (ratio(data["cases"]), "必須ケース"),
            (ratio([r for r in data["rules"] if r["id"].startswith("R-")]), "受け入れ条件")]


def cause(data):
    if data["verdict"] == "PASS":
        return "全必須ケース合格", "HTTP応答と、SQLiteに保存した全項目を確認しました。"
    problems = [r for r in data["rules"] if r["id"].startswith("R-") and r["status"] == "REJECT"]
    if problems and data["verdict"] == "REJECT":
        return "・".join(r["id"] for r in problems), problems[0]["name"] + "　" + problems[0]["detail"]
    for step in data["checks"]:
        if step["status"] == data["verdict"]:
            key = step["id"]
            label = CHECKS[key][1] + ("　" + step["detail"] if step["detail"] not in DEFAULT_DETAIL.values() else "")
            if key == "restore":
                return label, "依存パッケージを復元できず、テスト開始前に停止しました。"
            return label, step["name"] + "で停止しました。"
    return "検査記録不足", "すべての検査結果を取得できませんでした。"


def value(n):
    return "—" if n is None else str(n)


def markdown(data):
    env = data["environment"]
    reason, why = cause(data)
    lines = [f"# {data['implementation']} ｜ Gate 1　{data['verdict']}", "", f"**{reason}**　{why}", "",
             "　／　".join(f"{label} **{metric}**" for metric, label in metrics(data)), "",
             f"- 対象　`{env['targetCommit']}`" + ("（作業ツリーに変更あり）" if env["dirty"] else ""),
             f"- 基準　`{env['criteriaCommit']}`", f"- 実行　{env['executedAt']}　{env['platform']}　"
             f".NET SDK {env['sdk'] or '未取得'}", "",
             "Gate 2・Gate 3 の記録は evidence/independent-reviews/ と evidence/decisions/、"
             "初回検出実験は reports/first-run/、比較実験は reports/comparison/ を参照。", "",
             "| 検査 | 判定 | 詳細 |", "|---|---|---|"]
    for item in data["checks"]:
        lines.append(f"| {item['name']} | {LABEL[item['status']]} | {item['detail']} |")
    lines.extend(["", "| テスト | 合計 | 合格 | 失敗 | Skip |", "|---|---:|---:|---:|---:|"])
    for item in data["suites"]:
        counts = " | ".join(value(item[k]) for k in ("total", "passed", "failed", "skipped"))
        lines.append(f"| {CHECKS[item['id']][0]} | {counts} |")
    lines.extend(["", "— は実測値なし。", "", "| ルール | 結果 | 確認内容 |", "|---|---|---|"])
    for item in data["rules"]:
        lines.append(f"| {item['id']} {item['name']} | {LABEL[item['status']]} | {item['detail']} |")
    lines.extend(["", "<details><summary>必須ケース明細</summary>", "", "| ID | 結果 | テスト |", "|---|---|---|"])
    for case in data["cases"]:
        lines.append(f"| {case['id']} | {LABEL[case['status']]} | `{case['test']}` |")
    return "\n".join([*lines, "", "</details>", ""])


def badge(status):
    return (f'<span class="badge {status}"><b aria-hidden="true">{SYMBOL[status]}</b>'
            f'{LABEL[status]}</span>')


def page(data, catalog):
    e = html.escape
    def description(item):
        return "" if item["detail"] in DEFAULT_DETAIL.values() else e(item["detail"])

    env = data["environment"]
    reason, why = cause(data)
    numbers = "".join(f'<div><strong>{n}</strong><span>{name}</span></div>' for n, name in metrics(data))
    flow = "".join(f'<li><a href="#gate-{g["id"]}"><small>Gate {g["id"]}</small>'
                   f'<strong>{g["name"]}</strong>{badge(g["status"])}</a></li>' for g in data["gates"])
    tests = ""
    for s in data["suites"]:
        counts = "".join(f'<td>{value(s[k])}</td>' for k in ("total", "passed", "failed", "skipped"))
        tests += f'<tr><th scope="row">{CHECKS[s["id"]][0]}</th>{counts}</tr>'
    checks = "".join(f'<li><span>{s["name"]} <code>{description(s)}</code></span>{badge(s["status"])}</li>'
                     for s in data["checks"])
    cards = []
    for rule, item in zip(catalog, data["rules"]):
        key = rule["id"]
        rows = [c for c in data["cases"] if c["rule"] == key]
        detail = f'<p class="detail">{description(item)}</p>' if description(item) else ""
        if rows:
            cases = "".join(f'<li><code>{e(c["id"])}</code>{badge(c["status"])}'
                            f'<span>{e(c["test"].split(".")[-1].split("_", 2)[-1])}</span></li>' for c in rows)
            detail += f'<details><summary>必須ケース {len(rows)} 件</summary><ul class="cases">{cases}</ul></details>'
        path = e(rule["evidence"][0])
        cards.append(f'<article class="rule {item["status"]}" id="{key}"><header><code>{key}</code>'
                     f'{badge(item["status"])}</header><h3>{e(rule["name"])}</h3>'
                     f'<p>{e(rule["requirement"])}</p><p class="why"><b>理由</b>{e(rule["why"])}</p>'
                     f'{detail}<a class="source" href="../../{path}">検査・根拠を見る ↗</a></article>')
    return Template(Path("site/template.html").read_text()).substitute(
        style=Path("site/style.css").read_text(), verdict=data["verdict"], symbol=SYMBOL[data["verdict"]],
        implementation=e(data["implementation"]), reason=e(reason), why=e(why), flow=flow, metrics=numbers,
        tests=tests, checks=checks, acceptance="".join(cards[:5]), operations="".join(cards[5:11]),
        independent="".join(cards[11:13]), decision="".join(cards[13:]), criteria=env["criteriaCommit"][:10],
        commit=e(env["targetCommit"][:10]) + (" + 変更あり" if env["dirty"] else ""),
        when=env["executedAt"][:16].replace("T", " ") + " UTC", sdk=e(env["sdk"] or "未取得"),
        source="GitHub Actions" if env["runId"] else "ローカル実行",
        gate_badge=badge(data["verdict"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("test-results"))
    parser.add_argument("--out", type=Path, default=Path("reports/latest"))
    parser.add_argument("--base")
    args = parser.parse_args()
    catalog = read_json(RULES / "catalog.json", [])
    try:
        validate(catalog)
    except (TypeError, KeyError, ValueError, OSError):
        # Use the unchanged criteria for presentation if the working catalog is broken.
        catalog = json.loads(git("show", f"{initial()}:rules/catalog.json"))
    data = build_summary(args.results, resolve(args.base) if args.base else initial(), catalog)

    def to_json(obj):
        return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    reports = {"gate-summary.json": to_json(data), "environment.json": to_json(data["environment"]),
               "gate-summary.md": markdown(data), "index.html": page(data, catalog)}
    for directory in (args.results, args.out):
        directory.mkdir(parents=True, exist_ok=True)
        for filename, text in reports.items():
            (directory / filename).write_text(text)


if __name__ == "__main__":
    main()
