#!/usr/bin/env bash
# Gate 1 第1弾。第9.1の12（ゲート自身の試験）は第2弾の検体固定後に必須化する。
# ローカルとCIは同じステップ定義を使用する。
set -euo pipefail
cd "$(dirname "$0")/.."
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export PYTHONUTF8=1
exec python3 tools/gate.py "$@"
