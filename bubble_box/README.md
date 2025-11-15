# 泡泡日记 - 心理平台

一个完整的学生端+教师端心理交互平台，支持学生提交心理问题，AI预回答，教师实时接收通知并回复，以及线下预约管理。

## ✨ 功能特性

### 学生端
- ✅ 情绪泡泡池界面（马卡龙色系设计）
- ✅ 问题分类选择（学业压力、人际矛盾、情绪低落等）
- ✅ 问题提交（AI自动生成暖心回复）
- ✅ 查看AI回复和教师回复
- ✅ 线下预约管理
- ✅ 回复管理
- ✅ 实时接收教师回复通知（WebSocket）

### 教师端
- ✅ 学生泡泡罐界面
- ✅ 实时接收新问题通知（WebSocket）
- ✅ 待回复问题管理
- ✅ 已自助解决问题查看
- ✅ 线下预约管理（周历视图）
- ✅ 回复管理
- ✅ 数据看板（统计图表、心理课主题建议）

### 数据库管理后台
- ✅ 实时查看各表数据统计
- ✅ 支持用户、分类、问题、回复、预约等表的增删改查
- ✅ 自动解密加密内容
- ✅ 搜索和分页功能
- ✅ 与主页一致的马卡龙色系设计

### 后端功能
- ✅ JWT身份认证
- ✅ 数据加密存储（使用Fernet加密）
- ✅ WebSocket实时推送
- ✅ RESTful API设计
- ✅ MySQL数据库存储
- ✅ AI服务集成（自动生成回复）

## 🚀 快速启动

### 一键启动（推荐）

#### 启动主页（学生端+教师端）
```bash
cd psychological_platform
./start.sh
```

#### 启动数据库管理后台
```bash
cd psychological_platform
./start_db_manager.sh
```

### 手动启动

#### 1. 环境准备

确保已安装：
- Python 3.10+ (通过conda环境py310)
- MySQL 5.7+
- conda环境（py310）

#### 2. 激活conda环境

```bash
conda deactivate && conda activate py310
```

#### 3. 配置数据库连接

**方法1：使用配置脚本（推荐）**
```bash
cd psychological_platform/backend
python setup_db_config.py
```

**方法2：手动创建.env文件**

在 `backend/` 目录下创建 `.env` 文件：
```env
DATABASE_URI=mysql+pymysql://root:你的MySQL密码@localhost:3306/psychological_platform?charset=utf8mb4
JWT_SECRET_KEY=your-secret-key-change-in-production
ENCRYPTION_KEY=your-encryption-key-32-chars!!
HOST=0.0.0.0
PORT=5001
```

#### 4. 初始化数据库

```bash
mysql -u root -p < psychological_platform/database/init.sql
```

#### 5. 安装后端依赖

```bash
cd psychological_platform/backend
pip install -r requirements.txt
```

#### 6. 启动后端服务

```bash
cd psychological_platform/backend
python app.py
```

后端服务将在 `http://localhost:5001` 启动。

#### 7. 启动前端（主页）

**方式1：使用HTTP服务器（推荐）**
```bash
cd psychological_platform/frontend
python -m http.server 8000
```
然后访问：`http://localhost:8000/index.html`

**方式2：直接打开HTML文件**
直接在浏览器中打开 `frontend/index.html` 文件

#### 8. 启动数据库管理后台

**后端服务：**
```bash
cd psychological_platform/database
./start_db_manager.sh
```

**前端界面：**
```bash
cd psychological_platform/database
python -m http.server 8002
```
然后访问：`http://localhost:8002/db_manager.html`

## 📁 项目结构

```
psychological_platform/
├── backend/                 # 后端代码
│   ├── app.py              # Flask主应用
│   ├── models.py           # 数据库模型
│   ├── config.py           # 配置文件
│   ├── encryption.py       # 加密服务
│   ├── ai_service.py       # AI服务
│   ├── requirements.txt    # Python依赖
│   └── setup_db_config.py # 数据库配置脚本
├── frontend/               # 前端代码
│   └── index.html          # 主页（学生端+教师端）
├── database/              # 数据库脚本和管理工具
│   ├── init.sql           # 初始化SQL
│   ├── verify_and_migrate.sql  # 数据库验证和迁移
│   ├── db_manager.py      # 数据库管理后端
│   ├── db_manager.html    # 数据库管理前端
│   └── start_db_manager.sh # 数据库管理启动脚本
├── start.sh               # 主页一键启动脚本
├── start_db_manager.sh    # 数据库管理一键启动脚本
└── README.md             # 项目文档
```

## 🛠️ 技术栈

### 后端
- Flask 3.0.0
- Flask-SQLAlchemy 3.1.1
- Flask-JWT-Extended 4.6.0
- Flask-SocketIO 5.3.6
- PyMySQL 1.1.0
- cryptography 41.0.7
- bcrypt 4.1.2

### 前端
- 原生HTML/CSS/JavaScript
- Tailwind CSS（CDN）
- Socket.IO Client 4.5.4
- Chart.js（数据可视化）
- Marked（Markdown渲染）

### 数据库
- MySQL 5.7+

## 📡 API接口

### 认证接口

#### 注册
- **POST** `/api/register`
- 请求体：
```json
{
  "username": "student1",
  "password": "123456",
  "role": "student",
  "real_name": "张三",
  "email": "zhangsan@example.com"
}
```

#### 登录
- **POST** `/api/login`
- 请求体：
```json
{
  "username": "student1",
  "password": "123456"
}
```

### 问题接口

#### 提交问题（学生）
- **POST** `/api/questions`
- 需要JWT认证（学生角色）
- 请求体：
```json
{
  "emotion_name": "学业压力",
  "content": "最近学习压力很大..."
}
```

#### 获取问题列表
- **GET** `/api/questions`
- 需要JWT认证
- 查询参数：
  - `status` (可选): 状态（pending/answered/closed）

### 回复接口

#### 提交回复（教师）
- **POST** `/api/questions/<question_id>/replies`
- 需要JWT认证（教师角色）
- 请求体：
```json
{
  "content": "建议你..."
}
```

### 预约接口

#### 创建预约
- **POST** `/api/appointments`
- 需要JWT认证（学生角色）
- 请求体：
```json
{
  "real_name": "张三",
  "appointment_time": "周一 14:00-14:30",
  "question_id": 1
}
```

## 🔌 WebSocket事件

### 连接
客户端连接时需要传递token：
```javascript
const socket = io('http://localhost:5001', {
  auth: { token: 'your-jwt-token' }
});
```

### 事件

#### 学生端
- `new_reply`: 收到教师回复时触发
- `appointment_updated`: 预约状态更新时触发

#### 教师端
- `new_question`: 收到新问题时触发
- `forwarded_question`: 收到学生转发的问题时触发
- `new_appointment`: 收到新预约时触发
- `student_self_resolved`: 学生自助解决问题时触发

## 🔒 安全特性

1. **JWT认证**: 所有API接口都需要JWT token验证
2. **角色权限**: 学生和教师有不同的权限
3. **数据加密**: 敏感内容使用Fernet加密存储
4. **密码加密**: 使用bcrypt加密存储密码

## ⚠️ 注意事项

1. **生产环境部署前**，请修改以下配置：
   - `JWT_SECRET_KEY`: 使用强随机密钥
   - `ENCRYPTION_KEY`: 使用32字符的强密钥
   - 数据库密码
   - CORS设置（限制允许的域名）

2. **WebSocket连接**需要token验证，确保前端正确传递token

3. **数据库连接字符串**中的字符集应设置为`utf8mb4`以支持中文

4. **端口说明**：
   - 后端服务：5001
   - 主页前端：8000
   - 数据库管理前端：8002

## 🐛 常见问题

### 数据库连接错误
- 检查MySQL服务是否启动
- 检查数据库密码配置是否正确
- 运行 `python setup_db_config.py` 重新配置

### 前端无法连接后端
- 检查后端服务是否正常运行
- 检查CORS配置
- 确保使用HTTP服务器访问前端（不要使用file://协议）

### WebSocket连接失败
- 检查后端服务是否运行
- 检查token是否正确传递
- 查看浏览器控制台和服务器日志

## 📝 开发说明

### 数据库初始化
首次运行时会自动创建数据库表并插入默认分类数据。

### 测试账号
系统支持自动注册测试账号：
- 学生账号：student1 / 123456
- 教师账号：teacher1 / 123456

### 数据库管理
使用数据库管理后台可以：
- 实时查看各表数据
- 进行增删改查操作
- 查看加密内容的解密结果

## 🌐 生产环境部署

详细的部署指南请参考：[DEPLOYMENT.md](DEPLOYMENT.md)

### 快速部署
```bash
# 使用部署脚本（需要先配置服务器）
./deploy.sh [user] [server_ip] [domain]
```

### 部署要点
1. 使用Gunicorn作为WSGI服务器
2. 使用Nginx作为反向代理
3. 使用Supervisor管理进程
4. 配置SSL证书（Let's Encrypt）
5. 设置防火墙规则
6. 配置数据库备份

## 📄 许可证

MIT License
