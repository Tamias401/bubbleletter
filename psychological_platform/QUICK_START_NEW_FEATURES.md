# 新功能快速启动指南

## 🎉 新功能概览

1. **AI自动回复** - 学生提交问题后，系统自动生成个性化AI回复
2. **预约功能** - 学生可以预约线下见面
3. **数据看板** - 教师可以查看统计数据
4. **新前端界面** - 精美的泡泡主题界面

## 🚀 快速启动

### 1. 安装新依赖

```bash
cd psychological_platform/backend
conda activate py310
pip install openai==1.12.0
```

### 2. 更新数据库

如果数据库已存在，需要添加新字段：

```bash
mysql -u root -p psychological_platform << EOF
ALTER TABLE questions ADD COLUMN IF NOT EXISTS ai_reply TEXT;
ALTER TABLE questions ADD COLUMN IF NOT EXISTS forwarded_to_teacher BOOLEAN DEFAULT FALSE;
EOF
```

然后创建预约表（如果不存在）：

```bash
mysql -u root -p < psychological_platform/database/init.sql
```

### 3. 启动后端

```bash
cd psychological_platform/backend
conda activate py310
python app.py
```

后端会在 `http://localhost:5001` 启动。

### 4. 访问前端

打开浏览器访问：
```
file:///Users/mac/python/AI_assisstant/psychological_platform/frontend/index.html
```

或者使用HTTP服务器：
```bash
cd psychological_platform/frontend
python -m http.server 8000
```

然后访问：`http://localhost:8000/index.html`

## 📝 使用流程

### 学生端

1. **登录**（需要先实现登录功能，或使用现有登录页面）
2. **选择情绪泡泡** - 点击对应的情绪类型
3. **输入倾诉内容** - 在信封页面输入（最多500字）
4. **提交** - 系统自动生成AI回复
5. **选择后续操作**：
   - 感觉好多了 → 结束
   - 匿名发送给老师 → 转发给教师
   - 线下见面 → 预约功能

### 教师端

1. **登录**（教师账号）
2. **查看泡泡罐** - 查看学生的问题和预约
3. **数据看板** - 点击底部"数据看板"按钮查看统计
4. **回复问题** - 点击待回复泡泡，输入回复内容
5. **管理预约** - 查看和确认预约

## 🔧 配置说明

### AI服务配置

AI服务使用ModelScope的MiniMax模型，默认API Key已配置。

如需修改，在 `backend/.env` 文件中添加：
```env
MODELSCOPE_API_KEY=your-api-key
```

### 情绪分类映射

前端情绪类型会自动映射到后端分类：
- 学业压力 → 学习压力
- 人际矛盾 → 人际关系
- 情绪低落 → 焦虑抑郁
- 家庭困扰 → 其他
- 自我认同 → 自我认知

## ⚠️ 注意事项

1. **登录功能**：新前端需要token才能使用API。需要：
   - 在入口页面添加登录功能
   - 或使用现有的登录页面，登录后跳转到新前端

2. **Token管理**：前端从 `localStorage` 读取token，确保登录后保存：
   ```javascript
   localStorage.setItem('token', access_token);
   ```

3. **数据库迁移**：如果已有数据，需要手动添加新字段（见步骤2）

4. **AI回复**：如果AI服务调用失败，会使用预设回复作为降级方案

## 🐛 常见问题

### Q: AI回复没有生成？
A: 检查：
1. 是否安装了 `openai` 包
2. 网络连接是否正常
3. ModelScope API是否可用
4. 查看后端日志中的错误信息

### Q: 前端无法连接后端？
A: 检查：
1. 后端是否在 `http://localhost:5001` 运行
2. 浏览器控制台是否有CORS错误
3. Token是否有效

### Q: 数据库字段不存在？
A: 执行数据库更新脚本（见步骤2）

## 📚 相关文档

- `INTEGRATION_SUMMARY.md` - 详细集成说明
- `FRONTEND_ANALYSIS.md` - 前端功能分析
- `INTEGRATION_PLAN.md` - 集成计划

## 🎯 下一步

1. 添加登录功能到新前端入口页面
2. 完善教师端泡泡列表数据加载
3. 优化错误处理和用户提示
4. 添加更多AI回复模板
5. 实现预约管理界面

