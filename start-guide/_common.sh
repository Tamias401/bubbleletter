#!/usr/bin/env bash
# 启动脚本共用函数。由 start.sh / restart.sh / start_db_manager.sh source。

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$ROOT/logs"
mkdir -p "$LOG_DIR"

die() {
    echo "❌ $*" >&2
    exit 1
}

resolve_python() {
    if [[ -n "${PYTHON:-}" ]]; then
        command -v "$PYTHON" >/dev/null 2>&1 || die "PYTHON=$PYTHON 不可执行"
        echo "$PYTHON"
        return
    fi
    if command -v python3 >/dev/null 2>&1; then
        echo "python3"
        return
    fi
    if command -v python >/dev/null 2>&1; then
        echo "python"
        return
    fi
    die "未找到 python3。请安装 Python 3.10+，或先 conda activate 你的环境，或设置 PYTHON=/path/to/python"
}

require_python_310() {
    local py="$1"
    "$py" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' \
        || die "需要 Python 3.10 或更高版本（当前: $("$py" -V 2>&1)）"
}

port_in_use() {
    lsof -nP -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1
}

require_port_free() {
    if port_in_use "$1"; then
        die "端口 $1 已被占用。请先执行: $ROOT/start-guide/stop.sh"
    fi
}

stop_port() {
    local port="$1"
    local pids
    pids="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
    if [[ -n "$pids" ]]; then
        echo "停止端口 $port 上的进程: $pids"
        # shellcheck disable=SC2086
        kill $pids 2>/dev/null || true
        sleep 1
        pids="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
        if [[ -n "$pids" ]]; then
            # shellcheck disable=SC2086
            kill -9 $pids 2>/dev/null || true
        fi
    fi
}

http_code() {
    curl -sS -o /dev/null -w '%{http_code}' --max-time 5 "$1" 2>/dev/null || echo "000"
}

wait_http_2xx() {
    local url="$1"
    local retries="${2:-15}"
    local i code
    for ((i = 1; i <= retries; i++)); do
        code="$(http_code "$url")"
        if [[ "$code" == 2* ]]; then
            return 0
        fi
        sleep 1
    done
    echo "最后一次 HTTP 状态: $code"
    return 1
}

ensure_backend_deps() {
    local py="$1"
    if ! "$py" -c "import flask, flask_cors, flask_sqlalchemy, flask_socketio, flask_jwt_extended, pymysql, dotenv, openai" >/dev/null 2>&1; then
        echo "正在安装 backend/requirements.txt ..."
        "$py" -m pip install -r "$ROOT/backend/requirements.txt"
    fi
}
