#!/bin/bash

# 数据库管理后台一键启动脚本

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "数据库管理后台启动脚本"
echo "=========================================="
echo ""

# 激活conda环境
echo "【1/3】激活conda环境..."
conda deactivate 2>/dev/null
conda activate py310 2>/dev/null || {
    echo "⚠️  警告: conda环境激活失败，尝试使用系统Python"
}

# 检查Python版本
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "当前Python版本: $PYTHON_VERSION"

# 检查依赖
echo ""
echo "【2/3】检查依赖..."
cd "$SCRIPT_DIR/database"
if ! python -c "import flask, flask_cors, flask_sqlalchemy, pymysql" 2>/dev/null; then
    echo "正在安装依赖..."
    pip install flask flask-cors flask-sqlalchemy pymysql cryptography
else
    echo "✅ 依赖已安装"
fi

# 启动服务
echo ""
echo "【3/3】启动服务..."

# 停止现有进程
DB_MANAGER_PID=$(lsof -ti:5002 2>/dev/null)
if [ -n "$DB_MANAGER_PID" ]; then
    echo "停止现有数据库管理服务 (PID: $DB_MANAGER_PID)..."
    kill -9 $DB_MANAGER_PID 2>/dev/null || true
    sleep 1
fi

FRONTEND_PID=$(lsof -ti:8002 2>/dev/null)
if [ -n "$FRONTEND_PID" ]; then
    echo "停止现有前端服务 (PID: $FRONTEND_PID)..."
    kill -9 $FRONTEND_PID 2>/dev/null || true
    sleep 1
fi

# 启动后端服务（后台）
echo "启动数据库管理后端服务（端口5002）..."
cd "$SCRIPT_DIR/database"
nohup python db_manager.py > "$SCRIPT_DIR/db_manager.log" 2>&1 &
DB_MANAGER_PID=$!
sleep 3

# 检查后端是否启动成功
if ps -p $DB_MANAGER_PID > /dev/null; then
    echo "✅ 后端服务已启动 (PID: $DB_MANAGER_PID)"
else
    echo "❌ 后端服务启动失败，请查看日志: $SCRIPT_DIR/db_manager.log"
    exit 1
fi

# 启动前端服务（后台）
echo "启动前端服务（端口8002）..."
cd "$SCRIPT_DIR/database"
nohup python -m http.server 8002 > "$SCRIPT_DIR/db_manager_frontend.log" 2>&1 &
FRONTEND_PID=$!
sleep 2

# 检查前端是否启动成功
if ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ 前端服务已启动 (PID: $FRONTEND_PID)"
else
    echo "❌ 前端服务启动失败，请查看日志: $SCRIPT_DIR/db_manager_frontend.log"
fi

# 健康检查
echo ""
echo "【健康检查】..."
sleep 2

if curl -s http://localhost:5002/api/stats > /dev/null 2>&1; then
    echo "✅ 后端服务运行正常"
else
    echo "⚠️  后端服务可能未完全启动，请稍后检查"
fi

if curl -s http://localhost:8002/db_manager.html > /dev/null 2>&1; then
    echo "✅ 前端服务运行正常"
else
    echo "⚠️  前端服务可能未完全启动，请稍后检查"
fi

# 完成
echo ""
echo "=========================================="
echo "启动完成！"
echo "=========================================="
echo ""
echo "📍 访问地址："
echo "   数据库管理后台: http://localhost:8002/db_manager.html"
echo "   后端API: http://localhost:5002"
echo ""
echo "📋 日志文件："
echo "   后端: tail -f $SCRIPT_DIR/db_manager.log"
echo "   前端: tail -f $SCRIPT_DIR/db_manager_frontend.log"
echo ""
echo "🛑 停止服务："
echo "   kill $DB_MANAGER_PID $FRONTEND_PID"
echo ""

