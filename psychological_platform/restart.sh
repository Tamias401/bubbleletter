#!/bin/bash

# 重启脚本：重启后端和前端服务

# 获取脚本所在目录的绝对路径
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "正在重启服务..."
echo "=========================================="
echo "脚本目录: $SCRIPT_DIR"
echo ""

# ==================== 重启后端 ====================
echo "【1/2】重启后端服务..."

# 激活conda环境
if command -v conda &> /dev/null; then
    # 尝试使用conda activate（如果可用）
    if [ -n "$CONDA_DEFAULT_ENV" ]; then
        conda deactivate 2>/dev/null || true
    fi
    # 使用source激活（更可靠）
    source "$(conda info --base)/etc/profile.d/conda.sh" 2>/dev/null || true
    conda activate py310 2>/dev/null || {
        # 如果conda activate失败，尝试直接使用环境
        export PATH="/Applications/anaconda3/envs/py310/bin:$PATH"
    }
else
    # 如果conda不可用，直接使用环境路径
    export PATH="/Applications/anaconda3/envs/py310/bin:$PATH"
fi

# 检查Python版本
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "当前Python版本: $python_version"

# 检查是否在py310环境
if [[ ! "$python_version" =~ ^3\.(10|12|13)\. ]]; then
    echo "警告: Python版本不是3.10+，请检查conda环境"
fi

# 进入后端目录
BACKEND_DIR="$SCRIPT_DIR/backend"
cd "$BACKEND_DIR" || {
    echo "错误: 无法进入后端目录 $BACKEND_DIR"
    exit 1
}

# 查找并杀掉后端进程（端口5001）
echo "检查后端进程（端口5001）..."
BACKEND_PID=$(lsof -ti:5001 2>/dev/null)
if [ -n "$BACKEND_PID" ]; then
    echo "发现后端进程 (PID: $BACKEND_PID)，正在停止..."
    kill -9 $BACKEND_PID 2>/dev/null || true
    sleep 1
    echo "后端进程已停止"
else
    echo "未发现运行中的后端进程"
fi

# 检查并执行数据库迁移（添加cancel_reason字段）
echo "检查数据库迁移..."
MIGRATION_FILE="$SCRIPT_DIR/database/add_cancel_reason_simple.sql"
if [ -f "$MIGRATION_FILE" ]; then
    echo "执行数据库迁移（添加cancel_reason字段）..."
    mysql -u root psychological_platform < "$MIGRATION_FILE" 2>/dev/null && echo "数据库迁移成功" || echo "数据库迁移可能已完成或需要手动执行"
fi

# 检查依赖是否安装
if [ ! -d "venv" ] && [ ! -f ".installed" ]; then
    echo "正在安装依赖..."
    pip install -r requirements.txt
    touch .installed
fi

# 在后台启动后端服务
echo "启动后端服务（后台运行）..."
nohup python app.py > "$SCRIPT_DIR/backend.log" 2>&1 &
BACKEND_PID=$!
echo "后端服务已启动 (PID: $BACKEND_PID)"
echo "后端日志: $SCRIPT_DIR/backend.log"

# ==================== 重启前端 ====================
echo ""
echo "【2/2】重启前端服务..."

# 查找并杀掉前端进程（端口8000）
echo "检查前端进程（端口8000）..."
FRONTEND_PID=$(lsof -ti:8000 2>/dev/null)
if [ -n "$FRONTEND_PID" ]; then
    echo "发现前端进程 (PID: $FRONTEND_PID)，正在停止..."
    kill -9 $FRONTEND_PID 2>/dev/null || true
    sleep 1
    echo "前端进程已停止"
else
    echo "未发现运行中的前端进程"
fi

# 进入前端目录
FRONTEND_DIR="$SCRIPT_DIR/frontend"
cd "$FRONTEND_DIR" || {
    echo "错误: 无法进入前端目录 $FRONTEND_DIR"
    exit 1
}

# 检查index.html是否存在
if [ ! -f "index.html" ]; then
    echo "错误: 找不到 index.html 文件在 $FRONTEND_DIR"
    exit 1
fi

# 在后台启动前端服务（从frontend目录启动，这样可以直接访问index.html）
echo "启动前端服务（后台运行）..."
echo "前端目录: $(pwd)"
nohup python3 -m http.server 8000 > "$SCRIPT_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo "前端服务已启动 (PID: $FRONTEND_PID)"
echo "前端日志: $SCRIPT_DIR/frontend.log"
echo "访问地址: http://localhost:8000/index.html"

# ==================== 完成 ====================
echo ""
echo "=========================================="
echo "服务重启完成！"
echo "=========================================="
echo ""
echo "后端服务: http://localhost:5001"
echo "前端服务: http://localhost:8000/index.html"
echo ""
echo "⚠️  重要提示："
echo "   1. 如果前端显示404，请确保访问: http://localhost:8000/index.html"
echo "   2. 如果预约功能仍然报错，请手动执行数据库迁移:"
echo "      mysql -u root -p psychological_platform < database/add_cancel_reason_simple.sql"
echo "      或者: mysql -u root psychological_platform -e \"ALTER TABLE appointments ADD COLUMN cancel_reason TEXT NULL AFTER status;\""
echo ""
echo "查看后端日志: tail -f $SCRIPT_DIR/backend.log"
echo "查看前端日志: tail -f $SCRIPT_DIR/frontend.log"
echo ""
echo "停止服务:"
echo "  后端: kill $BACKEND_PID"
echo "  前端: kill $FRONTEND_PID"
echo "  或使用: lsof -ti:5001 | xargs kill -9"
echo "         lsof -ti:8000 | xargs kill -9"
echo ""

