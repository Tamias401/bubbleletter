#!/bin/bash

# 激活conda环境
# 如果conda未初始化，使用source方式激活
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
cd "$(dirname "$0")/backend"

# 检查依赖是否安装
if [ ! -d "venv" ] && [ ! -f ".installed" ]; then
    echo "正在安装依赖..."
    pip install -r requirements.txt
    touch .installed
fi

# 启动服务
echo "启动后端服务..."
python app.py

