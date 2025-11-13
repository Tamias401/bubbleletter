#!/bin/bash

# 停止所有服务脚本

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "停止所有服务"
echo "=========================================="
echo ""

# 停止主页后端服务
BACKEND_PID=$(lsof -ti:5001 2>/dev/null)
if [ -n "$BACKEND_PID" ]; then
    echo "停止主页后端服务 (PID: $BACKEND_PID)..."
    kill -9 $BACKEND_PID 2>/dev/null || true
    echo "✅ 主页后端服务已停止"
else
    echo "ℹ️  主页后端服务未运行"
fi

# 停止主页前端服务
FRONTEND_PID=$(lsof -ti:8000 2>/dev/null)
if [ -n "$FRONTEND_PID" ]; then
    echo "停止主页前端服务 (PID: $FRONTEND_PID)..."
    kill -9 $FRONTEND_PID 2>/dev/null || true
    echo "✅ 主页前端服务已停止"
else
    echo "ℹ️  主页前端服务未运行"
fi

# 停止数据库管理后端服务
DB_MANAGER_PID=$(lsof -ti:5002 2>/dev/null)
if [ -n "$DB_MANAGER_PID" ]; then
    echo "停止数据库管理后端服务 (PID: $DB_MANAGER_PID)..."
    kill -9 $DB_MANAGER_PID 2>/dev/null || true
    echo "✅ 数据库管理后端服务已停止"
else
    echo "ℹ️  数据库管理后端服务未运行"
fi

# 停止数据库管理前端服务
DB_FRONTEND_PID=$(lsof -ti:8002 2>/dev/null)
if [ -n "$DB_FRONTEND_PID" ]; then
    echo "停止数据库管理前端服务 (PID: $DB_FRONTEND_PID)..."
    kill -9 $DB_FRONTEND_PID 2>/dev/null || true
    echo "✅ 数据库管理前端服务已停止"
else
    echo "ℹ️  数据库管理前端服务未运行"
fi

echo ""
echo "=========================================="
echo "所有服务已停止"
echo "=========================================="

