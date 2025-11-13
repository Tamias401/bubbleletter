#!/bin/bash

# 主页（学生端+教师端）一键启动脚本

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "泡泡日记 - 主页启动脚本"
echo "=========================================="
echo ""

# 激活conda环境
echo "【1/4】激活conda环境..."
conda deactivate 2>/dev/null
conda activate py310 2>/dev/null || {
    echo "⚠️  警告: conda环境激活失败，尝试使用系统Python"
}

# 检查Python版本
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "当前Python版本: $PYTHON_VERSION"

# 检查依赖
echo ""
echo "【2/4】检查依赖..."
cd "$SCRIPT_DIR/backend"
if ! python -c "import flask, flask_cors, flask_sqlalchemy, pymysql" 2>/dev/null; then
    echo "正在安装依赖..."
    pip install -r requirements.txt
else
    echo "✅ 依赖已安装"
fi

# 检查数据库配置
echo ""
echo "【3/4】检查数据库配置..."
if [ ! -f "$SCRIPT_DIR/backend/.env" ]; then
    echo "⚠️  未找到.env文件，请先配置数据库连接"
    echo "   运行: cd backend && python setup_db_config.py"
    echo "   或手动创建.env文件"
    read -p "是否继续启动？(y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 启动后端服务
echo ""
echo "【4/4】启动服务..."

# 停止现有后端进程
BACKEND_PID=$(lsof -ti:5001 2>/dev/null)
if [ -n "$BACKEND_PID" ]; then
    echo "停止现有后端进程 (PID: $BACKEND_PID)..."
    kill -9 $BACKEND_PID 2>/dev/null || true
    sleep 1
fi

# 停止现有前端进程
FRONTEND_PID=$(lsof -ti:8000 2>/dev/null)
if [ -n "$FRONTEND_PID" ]; then
    echo "停止现有前端进程 (PID: $FRONTEND_PID)..."
    kill -9 $FRONTEND_PID 2>/dev/null || true
    sleep 1
fi

# 启动后端服务（后台）
echo "启动后端服务（端口5001）..."
cd "$SCRIPT_DIR/backend"
nohup python app.py > "$SCRIPT_DIR/backend.log" 2>&1 &
BACKEND_PID=$!
sleep 3

# 检查后端是否启动成功
if ps -p $BACKEND_PID > /dev/null; then
    echo "✅ 后端服务已启动 (PID: $BACKEND_PID)"
else
    echo "❌ 后端服务启动失败，请查看日志: $SCRIPT_DIR/backend.log"
    exit 1
fi

# 启动前端服务（后台）
echo "启动前端服务（端口8000）..."
cd "$SCRIPT_DIR/frontend"
nohup python -m http.server 8000 > "$SCRIPT_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!
sleep 2

# 检查前端是否启动成功
if ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ 前端服务已启动 (PID: $FRONTEND_PID)"
else
    echo "❌ 前端服务启动失败，请查看日志: $SCRIPT_DIR/frontend.log"
fi

# 健康检查
echo ""
echo "【健康检查】..."
sleep 2

if curl -s http://localhost:5001/api/categories > /dev/null 2>&1; then
    echo "✅ 后端服务运行正常"
else
    echo "⚠️  后端服务可能未完全启动，请稍后检查"
fi

if curl -s http://localhost:8000/index.html > /dev/null 2>&1; then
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
echo "   主页: http://localhost:8000/index.html"
echo "   后端API: http://localhost:5001"
echo ""
echo "📋 日志文件："
echo "   后端: tail -f $SCRIPT_DIR/backend.log"
echo "   前端: tail -f $SCRIPT_DIR/frontend.log"
echo ""
echo "🛑 停止服务："
echo "   ./stop.sh"
echo "   或: kill $BACKEND_PID $FRONTEND_PID"
echo ""

