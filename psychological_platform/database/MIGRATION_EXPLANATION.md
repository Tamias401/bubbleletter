# 数据库迁移说明

## 为什么需要迁移？

### 背景
在集成新功能时，我们在数据库模型中添加了两个新字段和一个新表：

1. **`questions.ai_reply`** - 存储AI生成的回复内容
2. **`questions.forwarded_to_teacher`** - 标记问题是否已转发给教师
3. **`appointments`表** - 存储学生预约信息

### 问题
如果您的数据库是在添加这些功能之前创建的，那么：
- `questions`表中**没有**`ai_reply`和`forwarded_to_teacher`字段
- 数据库中**没有**`appointments`表

当后端代码尝试访问这些字段时，会报错：
- `Unknown column 'ai_reply' in 'field list'`
- `Unknown column 'forwarded_to_teacher' in 'field list'`
- `Table 'psychological_platform.appointments' doesn't exist`

### 解决方案
需要执行数据库迁移，添加这些缺失的字段和表。

## 迁移方式

### 方式1：执行迁移脚本（推荐）
```bash
mysql -u root -p < psychological_platform/database/migrate_add_new_fields.sql
```

### 方式2：手动执行SQL
如果脚本执行失败，可以手动执行SQL语句。

### 方式3：重新初始化数据库（会丢失数据）
如果数据库中没有重要数据，可以重新执行初始化脚本：
```bash
mysql -u root -p < psychological_platform/database/init.sql
```

## 如何检查是否需要迁移？

执行以下SQL检查：

```sql
USE psychological_platform;

-- 检查ai_reply字段是否存在
SHOW COLUMNS FROM questions LIKE 'ai_reply';

-- 检查forwarded_to_teacher字段是否存在
SHOW COLUMNS FROM questions LIKE 'forwarded_to_teacher';

-- 检查appointments表是否存在
SHOW TABLES LIKE 'appointments';
```

如果查询结果为空，说明需要迁移。

## 迁移后的效果

迁移成功后：
- ✅ 学生提交问题后，可以生成并显示AI回复
- ✅ 学生可以选择"匿名发送给老师"，问题会被标记为已转发
- ✅ 学生可以创建预约，教师可以查看和管理预约
- ✅ 所有新功能正常工作

