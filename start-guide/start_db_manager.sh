#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=./_common.sh
source "$SCRIPT_DIR/_common.sh"

echo "=========================================="
echo "泡泡来信 - 数据库管理后台"
echo "=========================================="
echo "项目根目录: $ROOT"
echo ""

[[ -f "$ROOT/database/db_manager.py" ]] || die "找不到 database/db_manager.py"
[[ -f "$ROOT/database/db_manager.html" ]] || die "找不到 database/db_manager.html"

PYTHON_BIN="$(resolve_python)"
require_python_310 "$PYTHON_BIN"
echo "Python: $PYTHON_BIN ($("$PYTHON_BIN" -V 2>&1))"

ensure_backend_deps "$PYTHON_BIN"

echo ""
echo "检查端口..."
require_port_free 5002
require_port_free 8002
echo "✅ 5002 / 8002 空闲"

cd "$ROOT/database"
nohup "$PYTHON_BIN" db_manager.py > "$LOG_DIR/db_manager.log" 2>&1 &
DB_PID=$!
echo "管理后端 PID $DB_PID  日志: $LOG_DIR/db_manager.log"

nohup "$PYTHON_BIN" -m http.server 8002 > "$LOG_DIR/db_manager_frontend.log" 2>&1 &
FE_PID=$!
echo "管理前端 PID $FE_PID  日志: $LOG_DIR/db_manager_frontend.log"

echo ""
echo "【健康检查】..."
if wait_http_2xx "http://127.0.0.1:5002/api/stats" 20; then
    echo "✅ 管理 API http://127.0.0.1:5002 正常"
else
    tail -n 40 "$LOG_DIR/db_manager.log" || true
    die "数据库管理后端未就绪，请查看 $LOG_DIR/db_manager.log"
fi

if wait_http_2xx "http://127.0.0.1:8002/db_manager.html" 10; then
    echo "✅ 管理页面 http://127.0.0.1:8002/db_manager.html 正常"
else
    tail -n 20 "$LOG_DIR/db_manager_frontend.log" || true
    die "数据库管理前端未就绪"
fi

echo ""
echo "=========================================="
echo "启动完成"
echo "=========================================="
echo "管理后台: http://127.0.0.1:8002/db_manager.html"
echo "停止:     $ROOT/start-guide/stop.sh"
echo ""
