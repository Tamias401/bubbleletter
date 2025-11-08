#!/bin/bash

# 重启后端服务脚本

echo "正在停止现有的后端服务..."

# 查找并停止所有运行中的app.py进程
pkill -f "python.*app.py" 2>/dev/null || true
pkill -f "app.py" 2>/dev/null || true

# 等待进程完全停止
sleep 2

# 检查是否还有进程在运行
remaining=$(ps aux | grep -E "app.py|python.*app.py" | grep -v grep | wc -l | tr -d ' ')
if [ "$remaining" -gt 0 ]; then
    echo "警告: 仍有 $remaining 个进程在运行，尝试强制停止..."
    pkill -9 -f "python.*app.py" 2>/dev/null || true
    sleep 1
fi

echo "后端服务已停止"
echo ""
echo "正在启动后端服务..."

# 激活conda环境
if command -v conda &> /dev/null; then
    if [ -n "$CONDA_DEFAULT_ENV" ]; then
        conda deactivate 2>/dev/null || true
    fi
    source "$(conda info --base)/etc/profile.d/conda.sh" 2>/dev/null || true
    conda activate py310 2>/dev/null || {
        export PATH="/Applications/anaconda3/envs/py310/bin:$PATH"
    }
else
    export PATH="/Applications/anaconda3/envs/py310/bin:$PATH"
fi

# 检查Python版本
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "当前Python版本: $python_version"

# 进入后端目录
cd "$(dirname "$0")/backend"

# 启动服务
echo "启动后端服务..."
python app.py

