#!/bin/bash
# 快速修复预约功能 - 添加cancel_reason字段

echo "正在修复预约功能..."
echo ""

# 尝试执行数据库迁移
echo "方法1: 使用SQL文件迁移"
mysql -u root psychological_platform < "$(dirname "$0")/database/add_cancel_reason_simple.sql" 2>&1

if [ $? -eq 0 ]; then
    echo "✅ 数据库迁移成功！"
else
    echo ""
    echo "方法2: 直接执行SQL命令"
    mysql -u root psychological_platform -e "ALTER TABLE appointments ADD COLUMN cancel_reason TEXT NULL AFTER status;" 2>&1
    
    if [ $? -eq 0 ]; then
        echo "✅ 数据库迁移成功！"
    else
        echo ""
        echo "❌ 自动迁移失败，请手动执行以下命令："
        echo ""
        echo "mysql -u root -p psychological_platform"
        echo "然后执行："
        echo "ALTER TABLE appointments ADD COLUMN cancel_reason TEXT NULL AFTER status;"
        echo ""
        exit 1
    fi
fi

echo ""
echo "修复完成！请重启后端服务以使更改生效。"
echo "运行: ./restart.sh"

