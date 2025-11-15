#!/bin/bash

# 数据库管理程序启动脚本

echo "=========================================="
echo "数据库管理程序启动脚本"
echo "=========================================="

# 激活conda环境
echo "激活conda环境..."
conda deactivate 2>/dev/null
conda activate qwen3

# 检查Python版本
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "当前Python版本: $PYTHON_VERSION"

# 检查是否是Python 3.12或3.13
if [[ ! "$PYTHON_VERSION" =~ ^3\.(12|13)\. ]]; then
    echo "警告: Python版本不是3.12或3.13，尝试重新激活环境..."
    conda deactivate 2>/dev/null
    conda activate qwen3
    PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
    echo "重新检查Python版本: $PYTHON_VERSION"
fi

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 检查依赖
echo "检查依赖..."
python -c "import flask, flask_cors, flask_sqlalchemy, pymysql" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "缺少依赖，请先安装: pip install flask flask-cors flask-sqlalchemy pymysql"
    exit 1
fi

# 启动数据库管理程序
echo "启动数据库管理程序..."
echo "访问地址: http://localhost:5002"
echo "前端文件: file://$SCRIPT_DIR/db_manager.html"
echo ""
echo "提示: 如果使用file://协议打开前端，请确保后端服务已启动"
echo "=========================================="

python db_manager.py




