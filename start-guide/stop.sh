#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=./_common.sh
source "$SCRIPT_DIR/_common.sh"

echo "=========================================="
echo "停止本地服务"
echo "=========================================="

stop_port 5001
stop_port 8000
stop_port 5002
stop_port 8002

echo ""
echo "已处理端口 5001 / 8000 / 5002 / 8002"
echo "=========================================="
