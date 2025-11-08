# 前端集成总结

## 已完成的工作

### 1. AI服务模块 ✅
- 创建了 `backend/ai_service.py`
- 基于ModelScope的MiniMax模型
- 支持根据情绪类型生成个性化AI回复
- 支持数据总结功能（预留）

### 2. 数据库扩展 ✅
- 在 `Question` 模型中添加了：
  - `ai_reply`: AI生成的回复（不加密）
  - `forwarded_to_teacher`: 是否已转发给教师
- 新增 `Appointment` 模型：
  - 学生预约线下见面
  - 状态：pending, confirmed, cancelled, completed
- 更新了数据库初始化脚本 `database/init.sql`

### 3. 后端API扩展 ✅
- **问题提交API** (`POST /api/questions`):
  - 支持 `emotion_name` 参数（前端新设计）
  - 自动生成AI回复
  - 返回AI回复内容
  
- **转发给教师API** (`POST /api/questions/{id}/forward`):
  - 学生可以将问题匿名转发给教师
  
- **预约相关API**:
  - `POST /api/appointments`: 创建预约
  - `GET /api/appointments`: 获取预约列表
  - `PUT /api/appointments/{id}`: 更新预约状态
  
- **数据统计API** (`GET /api/dashboard/stats`):
  - 高频问题TOP3
  - 咨询次数统计（最近4周）
  - 高频咨询学生（匿名）
  - 心理课主题建议

### 4. 前端集成 ✅
- 将新前端HTML文件整合到 `frontend/index.html`
- 添加了API请求工具函数
- 更新了学生端功能：
  - 提交问题调用后端API
  - 显示后端返回的AI回复
  - 转发给教师功能
  - 预约功能
- 更新了教师端功能：
  - 数据看板从后端获取真实数据
  - 图表动态更新

### 5. 情绪分类映射 ✅
- 前端情绪类型 → 后端分类：
  - 学业压力 → 学习压力
  - 人际矛盾 → 人际关系
  - 情绪低落 → 焦虑抑郁
  - 家庭困扰 → 其他
  - 自我认同 → 自我认知

## 使用说明

### 1. 安装新依赖
```bash
cd psychological_platform/backend
conda activate py310
pip install openai==1.12.0
```

### 2. 更新数据库
如果数据库已存在，需要手动添加新字段：
```sql
ALTER TABLE questions ADD COLUMN ai_reply TEXT;
ALTER TABLE questions ADD COLUMN forwarded_to_teacher BOOLEAN DEFAULT FALSE;

CREATE TABLE IF NOT EXISTS appointments (
    -- 见 database/init.sql
);
```

或者重新执行初始化脚本（会保留现有数据）：
```bash
mysql -u root -p < psychological_platform/database/init.sql
```

### 3. 配置AI服务
在 `.env` 文件中添加（可选，有默认值）：
```env
MODELSCOPE_API_KEY=ms-eb4207b7-b200-43d9-bce2-a49c0b7b43b1
```

### 4. 启动服务
```bash
cd psychological_platform/backend
conda activate py310
python app.py
```

### 5. 访问前端
打开浏览器访问：
- 学生端/教师端入口：`frontend/index.html`
- 或通过HTTP服务器：`http://localhost:8000/frontend/index.html`

## 注意事项

1. **登录功能**：新前端需要先登录才能使用。需要在入口页面添加登录功能，或使用现有的登录页面。

2. **Token管理**：前端从 `localStorage` 读取token，需要确保在登录后保存token。

3. **AI回复**：如果AI服务调用失败，会使用预设的回复内容作为降级方案。

4. **教师端数据加载**：教师端需要登录后才能查看数据看板和泡泡列表。

5. **WebSocket**：实时通知功能已集成，但需要确保WebSocket连接正常。

## 待完善功能

1. **登录页面集成**：在入口页面添加登录/注册功能
2. **教师端泡泡列表**：从后端获取真实数据
3. **预约管理界面**：教师端预约管理功能
4. **错误处理优化**：更完善的错误提示和处理
5. **数据加密**：确保所有敏感数据都正确加密

## API文档

### 学生端API

#### 提交问题
```
POST /api/questions
Headers: Authorization: Bearer {token}
Body: {
  "emotion_name": "学业压力",  // 或 "category_id": 1
  "content": "倾诉内容"
}
Response: {
  "message": "问题提交成功",
  "question": {...},
  "ai_reply": "AI生成的回复"
}
```

#### 转发给教师
```
POST /api/questions/{id}/forward
Headers: Authorization: Bearer {token}
Response: {
  "message": "问题已转发给教师"
}
```

#### 创建预约
```
POST /api/appointments
Headers: Authorization: Bearer {token}
Body: {
  "real_name": "真实姓名",
  "appointment_time": "周一 14:00-14:30",
  "question_id": 1  // 可选
}
```

### 教师端API

#### 获取统计数据
```
GET /api/dashboard/stats
Headers: Authorization: Bearer {token}
Response: {
  "top_questions": {
    "labels": ["学习压力", "人际关系", "焦虑抑郁"],
    "data": [45, 30, 25]
  },
  "weekly_stats": [
    {"week": "第1周", "count": 28},
    ...
  ],
  "student_stats": {
    "labels": ["匿名A", "匿名B", ...],
    "data": [8, 6, ...]
  },
  "topic_suggestions": [
    {"rank": 1, "topic": "人际交往技巧提升"},
    ...
  ]
}
```

#### 获取预约列表
```
GET /api/appointments?status=pending
Headers: Authorization: Bearer {token}
```

#### 更新预约状态
```
PUT /api/appointments/{id}
Headers: Authorization: Bearer {token}
Body: {
  "status": "confirmed"  // 或 "cancelled", "completed"
}
```

## 技术栈

- **后端**: Flask, SQLAlchemy, Flask-JWT-Extended, Flask-SocketIO
- **AI服务**: ModelScope MiniMax模型
- **前端**: HTML, Tailwind CSS, Chart.js, Font Awesome
- **数据库**: MySQL

## 版本信息

- **分支**: feature/新功能开发
- **集成日期**: 2024
- **状态**: ✅ 基础功能已完成，待测试和优化

