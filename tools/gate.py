"""Shared local/Actions stages. A stopped stage cannot reuse an earlier run's results."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from check_scope import initial, resolve

OUTPUT = Path("test-results")
RESTORE = ["dotnet", "restore", "--locked-mode"]
BUILD = ["dotnet", "build", "-c", "Release", "--no-restore", "-warnaserror"]
PROJECTS = {
    "unit": "tests/UnitTests",
    "acceptance": "acceptance/AcceptanceTests",
    "database": "acceptance/DatabaseStateTests",
}
STAGES = ("preflight", "build-and-analyze", "unit-tests", "acceptance-tests", "gate-summary")


def invoke(command):
    print("+", *command, flush=True)
    try:
        proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, errors="replace")
    except OSError as error:
        print(error, file=sys.stderr)
        return 2, ""
    print(proc.stdout, end="", flush=True)
    return proc.returncode, proc.stdout


def step(key, command):
    rc, output = invoke(command)
    status = "PASS"
    if rc:
        status = "ERROR" if rc != 1 or key in {"restore", "build"} else "REJECT"
    code = re.search(r"\b(?:NU|NETSDK|MSB|CS|CA|IDE)\d{3,6}\b", output)
    data = {"status": status, "code": code[0] if code else ""}
    if key == "restore":
        sdk_rc, sdk = invoke(["dotnet", "--version"])
        data["sdk"] = sdk.strip() if not sdk_rc else None
        if sdk_rc:
            data["status"] = "ERROR"
    (OUTPUT / f"{key}.json").write_text(json.dumps(data))
    return data["status"] == "PASS"


def test(suite):
    return step(suite, ["dotnet", "test", PROJECTS[suite], "-c", "Release", "--no-build",
                        "--logger", f"trx;LogFileName={suite}.trx", "--results-directory",
                        str((OUTPUT / suite).resolve())])


def run(stage, base):
    if stage == "preflight":
        scope = [sys.executable, "tools/check_scope.py"]
        a = step("preflight", [*scope, "--preflight"])
        b = step("scope", [*scope, "--base", base, "--previous-output"])
        c = step("catalog", [sys.executable, "tools/check_catalog.py"])
        return a and b and c
    if stage == "build-and-analyze":
        projects = [Path(p) for p in (*PROJECTS.values(), "src/FixRequestApi")]
        absent = [p / "packages.lock.json" for p in projects if not (p / "packages.lock.json").is_file()]
        restored = step("restore", RESTORE)
        if absent:
            # NuGet may emit incomplete locks on failure. Never accept an unlocked run.
            for path in absent:
                if path.is_file():
                    path.replace(OUTPUT / f"{path.parent.name}.packages.lock.json")
            print("事前に固定された packages.lock.json が不足しています")
            stamp = OUTPUT / "restore.json"
            data = json.loads(stamp.read_text())
            data.update(status="ERROR", code=data["code"] or "LOCK_MISSING")
            stamp.write_text(json.dumps(data))
            return False
        return (restored and step("build", BUILD)
                and step("format", ["dotnet", "format", "--verify-no-changes", "--no-restore"]))
    if stage == "unit-tests":
        return test("unit")
    if stage == "acceptance-tests":
        http = test("acceptance")
        db = test("database")
        cases = step("required", [sys.executable, "tools/check_required_cases.py",
                                  str(OUTPUT / "acceptance/acceptance.trx"), str(OUTPUT / "database/database.trx")])
        return http and db and cases
    raise ValueError(stage)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--stage", choices=STAGES, help="Actions専用の分割実行")
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    if args.stage is None:
        for name in ("preflight", "scope", "catalog", "restore", "build", "format", *PROJECTS, "required"):
            (OUTPUT / f"{name}.json").unlink(missing_ok=True)
        for suite in PROJECTS:
            (OUTPUT / suite / f"{suite}.trx").unlink(missing_ok=True)
    try:
        base = resolve(args.base) if args.base else initial()
    except subprocess.CalledProcessError:
        print("ERROR 基準コミットを取得できません")
        return 2
    if args.stage and args.stage != "gate-summary":
        # Each Actions test job has a fresh workspace and rebuilds the same locked tree.
        if args.stage in ("unit-tests", "acceptance-tests"):
            if invoke(RESTORE)[0] or invoke(BUILD)[0]:
                return 2
        return 0 if run(args.stage, base) else 1
    if not args.stage and run("preflight", base) and run("build-and-analyze", base):
        run("unit-tests", base)
        run("acceptance-tests", base)
    report = [sys.executable, "tools/generate_report.py", "--base", base]
    # Do not overwrite edits to a protected file after an out-of-scope change.
    scope_path = OUTPUT / "scope.json"
    if not os.environ.get("CI") and scope_path.exists() and json.loads(scope_path.read_text())["status"] != "PASS":
        report.extend(["--out", str(OUTPUT)])
    result = subprocess.run(report)
    if result.returncode:
        print("ERROR レポートを生成できません")
        return 2
    verdict = json.loads((OUTPUT / "gate-summary.json").read_text())["verdict"]
    print("Gate 1", verdict)
    return {"PASS": 0, "REJECT": 1, "ERROR": 2}[verdict]


if __name__ == "__main__":
    sys.exit(main())
