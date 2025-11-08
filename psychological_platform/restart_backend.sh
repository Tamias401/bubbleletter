#!/bin/bash

# 重启后端服务脚本（包含数据库迁移）

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DB_DIR="$SCRIPT_DIR/database"

echo "=========================================="
echo "后端服务重启脚本（含数据库迁移）"
echo "=========================================="
echo ""

# ==================== 步骤1: 数据库迁移 ====================
echo "步骤1: 检查并执行数据库迁移..."

if [ -f "$DB_DIR/migrate_add_new_fields.sql" ]; then
    echo "  执行数据库迁移脚本..."
    
    # 执行迁移脚本（忽略重复字段错误）
    mysql -u root psychological_platform < "$DB_DIR/migrate_add_new_fields.sql" 2>&1 | \
        grep -v "Duplicate column name" | \
        grep -v "already exists" || true
    
    # 检查迁移是否成功（检查字段是否存在）
    if mysql -u root psychological_platform -e "DESCRIBE questions;" 2>/dev/null | grep -q "ai_reply"; then
        echo "  ✅ 数据库迁移完成（字段已存在）"
    else
        echo "  ⚠️  警告: 无法验证数据库迁移，请手动检查"
    fi
else
    echo "  ⚠️  警告: 未找到迁移脚本 $DB_DIR/migrate_add_new_fields.sql"
fi

echo ""

# ==================== 步骤2: 停止现有服务 ====================
echo "步骤2: 停止现有的后端服务..."

# 查找并停止所有运行中的app.py进程
pkill -f "python.*app.py" 2>/dev/null || true
pkill -f "app.py" 2>/dev/null || true

# 等待进程完全停止
sleep 2

# 检查是否还有进程在运行
remaining=$(ps aux | grep -E "app.py|python.*app.py" | grep -v grep | wc -l | tr -d ' ')
if [ "$remaining" -gt 0 ]; then
    echo "  警告: 仍有 $remaining 个进程在运行，尝试强制停止..."
    pkill -9 -f "python.*app.py" 2>/dev/null || true
    sleep 1
fi

echo "  ✅ 后端服务已停止"
echo ""

# ==================== 步骤3: 启动服务 ====================
echo "步骤3: 启动后端服务..."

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
echo "  Python版本: $python_version"

# 进入后端目录
cd "$SCRIPT_DIR/backend"

# 启动服务
echo ""
echo "=========================================="
echo "后端服务正在启动..."
echo "服务地址: http://localhost:5001"
echo "按 Ctrl+C 停止服务"
echo "=========================================="
echo ""

python app.py

