# 心理交互平台

一个完整的学生端+教师端心理交互平台，支持学生提交心理问题，教师实时接收通知并回复。

## 功能特性

### 学生端
- ✅ 用户注册/登录（JWT认证）
- ✅ 问题分类选择
- ✅ 问题提交（前端表单验证）
- ✅ 查看自己的问题列表
- ✅ 查看问题详情和教师回复
- ✅ 实时接收教师回复通知（WebSocket）

### 教师端
- ✅ 用户注册/登录（JWT认证）
- ✅ 实时接收新问题通知（WebSocket）
- ✅ 按分类筛选问题
- ✅ 按状态筛选问题（待回复/已回复/已关闭）
- ✅ 查看问题详情
- ✅ 回复学生问题
- ✅ 查看历史回复

### 后端功能
- ✅ JWT身份认证
- ✅ 数据加密存储（使用Fernet加密）
- ✅ WebSocket实时推送
- ✅ RESTful API设计
- ✅ MySQL数据库存储

## 项目结构

```
psychological_platform/
├── backend/                 # 后端代码
│   ├── app.py              # Flask主应用
│   ├── models.py           # 数据库模型
│   ├── config.py           # 配置文件
│   ├── encryption.py       # 加密服务
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端代码
│   ├── student/           # 学生端
│   │   ├── index.html
│   │   ├── style.css
│   │   └── app.js
│   └── teacher/           # 教师端
│       ├── index.html
│       ├── style.css
│       └── app.js
├── database/              # 数据库脚本
│   └── init.sql          # 初始化SQL
└── README.md             # 项目文档
```

## 技术栈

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
- Socket.IO Client 4.5.4

### 数据库
- MySQL 5.7+

## 安装和运行

### 1. 环境准备

确保已安装：
- Python 3.10+
- MySQL 5.7+
- conda环境（py310）

### 2. 激活conda环境

```bash
conda deactivate && conda activate py310
```

### 3. 安装后端依赖

```bash
cd psychological_platform/backend
pip install -r requirements.txt
```

### 4. 配置数据库

1. 创建MySQL数据库：

```bash
mysql -u root -p < ../database/init.sql
```

或者手动执行SQL脚本创建数据库和表。

2. 配置数据库连接：

编辑 `backend/config.py` 或创建 `.env` 文件：

```env
DATABASE_URI=mysql+pymysql://root:password@localhost:3306/psychological_platform?charset=utf8mb4
JWT_SECRET_KEY=your-secret-key-change-in-production
ENCRYPTION_KEY=your-encryption-key-32-chars!!
HOST=0.0.0.0
PORT=5000
```

### 5. 启动后端服务

```bash
cd psychological_platform/backend
python app.py
```

后端服务将在 `http://localhost:5000` 启动。

### 6. 启动前端

#### 学生端
直接在浏览器中打开：
```
psychological_platform/frontend/student/index.html
```

或者使用简单的HTTP服务器：
```bash
cd psychological_platform/frontend/student
python -m http.server 8000
```
然后访问 `http://localhost:8000`

#### 教师端
直接在浏览器中打开：
```
psychological_platform/frontend/teacher/index.html
```

或者使用简单的HTTP服务器：
```bash
cd psychological_platform/frontend/teacher
python -m http.server 8001
```
然后访问 `http://localhost:8001`

## API接口文档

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
- 响应：
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "student1",
    "role": "student"
  }
}
```

### 分类接口

#### 获取所有分类
- **GET** `/api/categories`
- 需要JWT认证
- 响应：
```json
[
  {
    "id": 1,
    "name": "学习压力",
    "description": "关于学习方面的心理压力问题"
  }
]
```

### 问题接口

#### 提交问题（学生）
- **POST** `/api/questions`
- 需要JWT认证（学生角色）
- 请求体：
```json
{
  "category_id": 1,
  "content": "最近学习压力很大..."
}
```

#### 获取问题列表
- **GET** `/api/questions`
- 需要JWT认证
- 查询参数：
  - `category_id` (可选): 分类ID
  - `status` (可选): 状态（pending/answered/closed）
- 学生只能看到自己的问题，教师可以看到所有问题

#### 获取问题详情
- **GET** `/api/questions/<question_id>`
- 需要JWT认证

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

## WebSocket事件

### 连接
客户端连接时需要传递token：
```javascript
const socket = io('http://localhost:5000', {
  auth: { token: 'your-jwt-token' }
});
```

### 事件

#### 学生端
- `new_reply`: 收到教师回复时触发
  ```javascript
  socket.on('new_reply', (data) => {
    console.log('收到回复:', data);
  });
  ```

#### 教师端
- `new_question`: 收到新问题时触发
  ```javascript
  socket.on('new_question', (data) => {
    console.log('收到新问题:', data);
  });
  ```

## 数据加密

所有问题和回复的内容都使用Fernet对称加密存储在数据库中。加密密钥在配置文件中设置，请确保在生产环境中使用强密钥。

## 安全特性

1. **JWT认证**: 所有API接口都需要JWT token验证
2. **角色权限**: 学生和教师有不同的权限
3. **数据加密**: 敏感内容加密存储
4. **密码加密**: 使用bcrypt加密存储密码

## 注意事项

1. 生产环境部署前，请修改以下配置：
   - `JWT_SECRET_KEY`: 使用强随机密钥
   - `ENCRYPTION_KEY`: 使用32字符的强密钥
   - 数据库密码
   - CORS设置（限制允许的域名）

2. WebSocket连接需要token验证，确保前端正确传递token

3. 数据库连接字符串中的字符集应设置为`utf8mb4`以支持中文

## 开发说明

### 数据库初始化
首次运行时会自动创建数据库表并插入默认分类数据。

### 测试账号
可以通过注册接口创建测试账号，或直接在数据库中插入测试数据。

## 许可证

MIT License



