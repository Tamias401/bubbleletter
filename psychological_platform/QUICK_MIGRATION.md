# 数据库迁移快速指南

## ✅ 迁移状态

根据检查，数据库字段已经存在：
- ✅ `ai_reply` 字段已存在
- ✅ `forwarded_to_teacher` 字段已存在
- ✅ `appointments` 表已存在

## 如果遇到字段不存在的错误

如果将来遇到 `Unknown column 'ai_reply' in 'field list'` 错误，执行：

```bash
cd psychological_platform/database
./run_migration.sh
```

或者手动执行：

```bash
cd psychological_platform/database
mysql -u root psychological_platform < migrate_add_new_fields_simple.sql
```

## 验证字段是否存在

```bash
mysql -u root psychological_platform -e "DESCRIBE questions;" | grep -E "ai_reply|forwarded_to_teacher"
```

如果看到这两个字段，说明迁移成功。

