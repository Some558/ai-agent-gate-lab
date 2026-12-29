#!/usr/bin/env bash
set -euo pipefail
source_dir=${GATE_SOURCE:-/source}
output=${GATE_OUTPUT:-/output}
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
repo="$work/lab"
mkdir -p "$repo" "$output"
# Read a private copy, including history and the reader's current edits.
tar -C "$source_dir" --exclude='./test-results' --exclude='*/bin' --exclude='*/obj' \
  --exclude='*.db*' --exclude='*.sqlite*' -cf - . | tar -xf - -C "$repo"
cd "$repo"
if [[ ! -f .git/HEAD ]]; then
  echo "履歴付きでcloneしたリポジトリが必要です。" >&2
  exit 2
fi
case "${1:-compare}" in
  check)
    rc=0
    bash tools/run_gate1.sh || rc=$?
    if [[ -d test-results ]]; then cp -R test-results/. "$output/"; fi
    exit "$rc"
    ;;
  compare)
    # 第2弾でmanifestの固定SHAから検体を一時生成し、改善前後の全結果を評価する。
    python3 tools/run_experiments.py --manifest experiments/manifest.json --output "$output"
    python3 tools/evaluate_experiments.py --results "$output"
    ;;
  *)
    echo "使い方　docker compose run --rm replay [check]" >&2
    exit 2
    ;;
esac
