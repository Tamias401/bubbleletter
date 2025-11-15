#!/bin/bash

# 执行数据库迁移脚本（空密码版本）

echo "正在执行数据库迁移..."
echo "注意：如果字段已存在会报错，但可以忽略"

cd "$(dirname "$0")"

# 使用空密码执行迁移
mysql -u root psychological_platform < migrate_add_new_fields_simple.sql 2>&1 | grep -v "Duplicate column name" || echo "迁移完成"

echo ""
echo "迁移脚本执行完成！"
echo ""
echo "如果看到 'Duplicate column name' 错误，说明字段已存在，可以忽略。"
echo "如果看到其他错误，请检查MySQL连接和权限。"

