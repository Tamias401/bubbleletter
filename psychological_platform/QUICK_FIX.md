# 快速修复指南

## 🔧 立即执行的修复步骤

### 1. 数据库迁移（必须执行）

如果数据库已存在，需要添加新字段：

```bash
cd psychological_platform/database
mysql -u root -p < migrate_add_new_fields.sql
```

或者手动执行：

```sql
USE psychological_platform;

-- 添加AI回复字段
ALTER TABLE questions ADD COLUMN ai_reply TEXT;

-- 添加转发标记字段  
ALTER TABLE questions ADD COLUMN forwarded_to_teacher BOOLEAN DEFAULT FALSE;

-- 创建预约表（如果不存在）
-- 见 migrate_add_new_fields.sql 文件
```

### 2. 重启后端服务

```bash
cd psychological_platform/backend
conda activate py310
python app.py
```

### 3. 清除浏览器缓存

- 按 `Cmd+Shift+R` (Mac) 或 `Ctrl+Shift+R` (Windows) 强制刷新
- 或清除浏览器缓存后重新加载

## ✅ 已修复的问题

### 1. 学生端提交问题500错误
- ✅ 添加了字段存在性检查
- ✅ 修复了encryption_service引用错误
- ✅ 添加了详细的错误日志

### 2. 教师端无法收到学生信息
- ✅ 添加了数据加载功能（从后端API获取）
- ✅ 添加了WebSocket实时更新
- ✅ 动态更新泡泡列表

### 3. 返回按钮问题
- ✅ 添加了元素存在性检查
- ✅ 改进了事件绑定逻辑

### 4. 数据看板403错误
- ✅ 确保token正确传递
- ✅ 添加了角色验证

### 5. 颜色匹配错误
- ✅ 改进了颜色提取逻辑
- ✅ 添加了默认值处理

## 🧪 测试步骤

### 学生端测试
1. 打开前端页面
2. 确保已登录（token在localStorage中）
3. 点击情绪泡泡
4. 输入倾诉内容
5. 提交问题
6. 检查是否显示AI回复

### 教师端测试
1. 使用教师账号登录
2. 进入教师端
3. 检查泡泡列表是否加载数据
4. 点击待回复泡泡
5. 输入回复并发送
6. 检查数据看板是否正常

## 📝 注意事项

1. **数据库迁移是必须的**：如果不执行，学生端提交问题会失败
2. **Token管理**：确保登录后token保存在localStorage中，key为`token`
3. **WebSocket**：需要Socket.IO库，已添加到HTML中
4. **AI服务**：如果AI服务不可用，会使用预设回复

## 🐛 如果还有问题

1. **检查后端日志**：查看控制台输出的错误信息
2. **检查数据库**：确认字段已添加
3. **检查网络**：确认前后端连接正常
4. **检查Token**：在浏览器控制台执行 `localStorage.getItem('token')` 查看token

## 📞 常见错误解决

### 错误：`Column 'ai_reply' doesn't exist`
**解决**：执行数据库迁移脚本

### 错误：`403 FORBIDDEN` 在数据看板
**解决**：确保使用教师账号登录，token正确传递

### 错误：教师端显示"暂无数据"
**解决**：
1. 检查是否已登录（教师账号）
2. 检查后端API是否正常
3. 查看浏览器控制台的错误信息

### 错误：WebSocket连接失败
**解决**：
1. 检查后端是否运行
2. 检查token是否有效
3. 查看后端日志中的WebSocket错误

