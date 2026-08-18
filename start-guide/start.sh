#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=./_common.sh
source "$SCRIPT_DIR/_common.sh"

echo "=========================================="
echo "泡泡来信 - 本地启动"
echo "=========================================="
echo "项目根目录: $ROOT"
echo ""

[[ -f "$ROOT/backend/app.py" ]] || die "找不到 backend/app.py，请在仓库根目录使用 start-guide/start.sh"
[[ -f "$ROOT/frontend/index.html" ]] || die "找不到 frontend/index.html"

PYTHON_BIN="$(resolve_python)"
require_python_310 "$PYTHON_BIN"
echo "Python: $PYTHON_BIN ($("$PYTHON_BIN" -V 2>&1))"

echo ""
echo "【1/4】检查依赖..."
ensure_backend_deps "$PYTHON_BIN"
echo "✅ Python 依赖可用"

echo ""
echo "【2/4】检查端口..."
require_port_free 5001
require_port_free 8000
echo "✅ 5001 / 8000 空闲"

echo ""
echo "【3/4】检查数据库..."
if [[ ! -f "$ROOT/backend/.env" ]]; then
    echo "ℹ️  未找到 backend/.env，将使用 config.py 默认值："
    echo "    mysql+pymysql://root@localhost:3306/psychological_platform?charset=utf8mb4"
    echo "    若你的 MySQL 有密码，请先："
    echo "    cp backend/.env.example backend/.env  &&  编辑 DATABASE_URI"
    echo "    或运行: $PYTHON_BIN $ROOT/backend/setup_db_config.py"
fi

if ! "$PYTHON_BIN" - "$ROOT" <<'PY'
import sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / "backend"))
from sqlalchemy import create_engine, text
from config import Config
uri = Config.SQLALCHEMY_DATABASE_URI
try:
    engine = create_engine(uri)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
except Exception as e:
    print(f"数据库连接失败: {e}")
    print("请确认 MySQL 已启动，且已创建库 psychological_platform：")
    print("  mysql -u root < database/init.sql")
    raise SystemExit(1)
print("ok")
PY
then
    die "数据库不可用，已中止启动"
fi
echo "✅ 数据库可连接"

echo ""
echo "【4/4】启动服务..."
cd "$ROOT/backend"
nohup "$PYTHON_BIN" app.py > "$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!
echo "后端 PID $BACKEND_PID  日志: $LOG_DIR/backend.log"

cd "$ROOT/frontend"
nohup "$PYTHON_BIN" -m http.server 8000 > "$LOG_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo "前端 PID $FRONTEND_PID  日志: $LOG_DIR/frontend.log"

echo ""
echo "【健康检查】..."
if wait_http_2xx "http://127.0.0.1:5001/api/health" 20; then
    echo "✅ 后端 http://127.0.0.1:5001 正常"
else
    echo "---- backend.log ----"
    tail -n 40 "$LOG_DIR/backend.log" || true
    die "后端未在 20 秒内就绪，请查看 $LOG_DIR/backend.log"
fi

if wait_http_2xx "http://127.0.0.1:8000/index.html" 10; then
    echo "✅ 前端 http://127.0.0.1:8000/index.html 正常"
else
    echo "---- frontend.log ----"
    tail -n 20 "$LOG_DIR/frontend.log" || true
    die "前端未就绪，请查看 $LOG_DIR/frontend.log"
fi

echo ""
echo "=========================================="
echo "启动完成"
echo "=========================================="
echo "主页:     http://127.0.0.1:8000/index.html"
echo "后端 API: http://127.0.0.1:5001"
echo "测试账号: student1 / 123456    teacher1 / 123456"
echo "停止:     $ROOT/start-guide/stop.sh"
echo ""
echo "不要用 file:// 打开 HTML，浏览器会拦截跨域请求。"
echo ""
