"""Validate the pre-implementation record and compare all paths with the trusted ref."""
import argparse
import fnmatch
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
# A managed checkout may have an empty, read-only .git. Keep the separate local
# history opt-in outside this workspace. Clones use their normal .git directory.
if (ROOT / ".phase1-git/HEAD").is_file() and not os.environ.get("CI") and not os.environ.get("GIT_DIR"):
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"],
                      stdout=subprocess.DEVNULL).returncode:
        os.environ.update(GIT_DIR=str(ROOT / ".phase1-git"), GIT_WORK_TREE=str(ROOT))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode(errors="surrogateescape")


def resolve(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def first(path):
    changes = git("rev-list", "--first-parent", "--reverse", "HEAD", "--", path).splitlines()
    if not changes:
        raise ValueError(f"履歴なし {path}")
    return changes[0]


def initial():
    return git("rev-list", "--first-parent", "--max-parents=0", "HEAD").strip()


def preflight():
    start = initial()
    brief = "evidence/task-briefs/phase1.md"
    for name in (brief, "agents/implementer.md", "rules/acceptance-criteria.md", "rules/catalog.json"):
        content = git("show", f"{start}:{name}")
        if not content.strip() or not (ROOT / name).read_text().strip():
            raise ValueError(f"発注時または現在の文書が空です {name}")
        if name == brief and any(key not in content for key in ("目的", "対象範囲", "受け入れ条件")):
            raise ValueError("発注書の必須項目が不足")
    tests = first("acceptance/required-cases.json")
    implementation = first("src/FixRequestApi/Program.cs")
    if len({start, tests, implementation}) != 3 or subprocess.run(
            ["git", "merge-base", "--is-ancestor", tests, implementation]).returncode:
        raise ValueError("発注・独立テスト・実装の順序が不正です")
    if any(path.endswith(".cs") for path in paths("ls-tree", "-r", "-z", "--name-only", tests, "src", "tests")):
        raise ValueError("独立テスト確定時点で実装が存在します")
    print(f"基準 {start[:10]} → 独立テスト {tests[:10]} → 実装 {implementation[:10]}")


def matches(path, pattern):
    # **/ also includes a file directly in the named directory.
    return fnmatch.fnmatchcase(path, pattern) or (
        "**/" in pattern and matches(path, pattern.replace("**/", "", 1)))


def records_lane(policy, changes, linked=frozenset()):
    lane = policy.get("recordsLane")
    if not isinstance(lane, dict) or not all(
            isinstance(lane.get(key), list) and all(isinstance(p, str) for p in lane[key])
            for key in ("paths", "requiresAnyOf")):
        return False, "記録系レーンが未定義または設定が不正です"
    if not changes:
        return False, "変更がありません"
    if changes & linked:
        return False, "シンボリックリンクが含まれています"
    for path in changes:
        if not any(matches(path, pattern) for pattern in lane["paths"]):
            return False, "記録系パス以外の変更が含まれています"
    # fnmatch lets * cross directory boundaries. Only ** may do so for required records.
    if not any(matches(path, pattern) for path in changes for pattern in lane["requiresAnyOf"]
               if "**" in pattern or path.count("/") == pattern.count("/")):
        return False, "判断・承認・レビューの記録がありません"
    return True, "記録系パスだけの変更で、判断・承認・レビューのいずれかの記録を伴います"


def paths(*args):
    return set(git(*args).split("\0")) - {""}


def diff(base, *other):
    return paths("diff", "--no-ext-diff", "--no-renames", "--name-only", "-z", base, *other, "--")


def foundation(start):
    """Only the initial delivery has separate commits for tests, tooling and results."""
    history = git("rev-list", "--first-parent", "--reverse", "HEAD").splitlines()
    if len(history) < 4 or history[0] != start:
        raise ValueError("初期構築の履歴がありません")
    _, tests, implementation, tooling = history[:4]
    if first("acceptance/required-cases.json") != tests or first("tools/check_scope.py") != tooling:
        raise ValueError("検査基盤の初回コミットが不一致です")
    # The initial criteria cannot be edited by any of the bootstrap commits.
    for old, new, prefixes, names in (
        (start, tests, ("acceptance/",), set()),
        (implementation, tooling, ("docs/", "site/", ".github/", "tools/"),
         {"README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md", "Dockerfile",
          "compose.yaml", "replay.sh", ".dockerignore", "PHASE1_REPORT.md"}),
    ):
        existing = paths("ls-tree", "-r", "-z", "--name-only", old)
        for path in diff(old, new):
            if path in existing or not (
                    path.startswith(prefixes) or path in names or path.endswith("/packages.lock.json")):
                raise ValueError(f"初期基盤の範囲外 {path}")
    anchor = tooling
    if len(history) >= 5:
        report = history[4]
        artifacts = {"PHASE1_REPORT.md", "reports/latest/index.html", "reports/latest/gate-summary.json",
                     "reports/latest/gate-summary.md", "reports/latest/environment.json"}
        existing = paths("ls-tree", "-r", "-z", "--name-only", tooling)
        if diff(tooling, report) <= artifacts - existing and "reports/latest/index.html" in diff(tooling, report):
            anchor = report
    return anchor, diff(tests, implementation)


def check(base, previous_output=False):
    start = initial()
    policy = json.loads(git("show", f"{base}:rules/change-scope.json"))
    anchor, changes = foundation(start) if base == start else (base, set())
    # Include both ends of renames, deleted files, staged edits, worktree edits and new files.
    changes |= diff(anchor, "HEAD") | diff("HEAD", "--cached")
    local = diff("HEAD") | paths("ls-files", "-z", "--others", "--exclude-standard")
    # A local rerun can see its own output. Never exclude staged or committed changes,
    # and never trust an old local run as evidence in CI or in the standalone check.
    if previous_output and not os.environ.get("CI"):
        for name in ("gate-summary.json", "gate-summary.md", "environment.json", "index.html"):
            dest = Path("reports/latest") / name
            copy = Path("test-results") / name
            if (dest.is_file() and copy.is_file() and not dest.is_symlink()
                    and not copy.is_symlink() and dest.read_bytes() == copy.read_bytes()):
                local.discard(str(dest))
    changes |= local
    if os.environ.get("CI") and base != start:
        changes |= diff(git("merge-base", base, "HEAD").strip(), "HEAD")
    linked = {path for path in changes if (ROOT / path).is_symlink()}
    forbidden = []
    for path in sorted(changes):
        if (not any(matches(path, pattern) for pattern in policy["allow"])
                or any(matches(path, pattern) for pattern in policy["deny"])
                or path in linked):
            forbidden.append(path)
    if forbidden:
        allowed, reason = records_lane(policy, changes, linked)
        if allowed:
            print(f"記録系レーン適用 / {reason} / {len(changes)} ファイル")
            return
        raise ValueError("許可外の変更 " + ", ".join(forbidden))
    print(f"基準 {base[:10]} / 比較起点 {anchor[:10]} / 許可範囲内 {len(changes)} ファイル")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", help="基準ref。省略時は発注時のルートコミット")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--previous-output", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.preflight:
            preflight()
        else:
            check(resolve(args.base) if args.base else initial(), args.previous_output)
    except (KeyError, ValueError, FileNotFoundError) as exc:
        sys.exit(str(exc))
    except (subprocess.CalledProcessError, OSError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(2)
