# 泡泡来信

学生端 + 教师端心理交互平台：学生提交倾诉，AI 预回答，教师实时接收并回复，支持线下预约。

## 环境要求

- **Python 3.10+**（conda / venv / 系统 Python 均可。请先激活你要用的环境，例如 `conda activate qwen3`）
- **MySQL 5.7+ 或 8.0**，且本机服务已启动
- 不要用浏览器 `file://` 打开前端，必须走 HTTP（脚本默认 `8000` 端口）

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端主页 | http://127.0.0.1:8000/index.html | 学生端 + 教师端 |
| 后端 API | http://127.0.0.1:5001 | Flask + Socket.IO |
| 数据库管理（可选） | http://127.0.0.1:8002/db_manager.html | API 在 5002 |

macOS 上 **不要占用 5000**（AirPlay 接收器常用）。

## 首次配置（只需一次）

在仓库**根目录**执行：

```bash
# 1. 创建数据库（无密码示例；有密码则加 -p）
mysql -u root < database/init.sql

# 2. Python 依赖
python3 -m pip install -r backend/requirements.txt

# 3. 本地配置（可选但推荐）
cp backend/.env.example backend/.env
```

编辑 `backend/.env`：

- `DATABASE_URI`：与你的 MySQL 账号密码一致。无密码用  
  `mysql+pymysql://root@localhost:3306/psychological_platform?charset=utf8mb4`
- `MODELSCOPE_API_KEY`：不填时后端仍能启动，但 AI 回复不可用
- 也可用交互脚本：`python3 backend/setup_db_config.py`

已有旧库时，补字段：

```bash
mysql -u root psychological_platform < database/verify_and_migrate.sql
```

## 快速启动

先激活 Python 环境，再启动。端口被占用时先停掉：

```bash
chmod +x start-guide/*.sh
./start-guide/stop.sh          # 若 5001/8000 已被占用
./start-guide/start.sh
```

浏览器打开：**http://127.0.0.1:8000/index.html**

默认测试账号（首次启动后端时自动创建）：

- 学生：`student1` / `123456`
- 教师：`teacher1` / `123456`

停止：

```bash
./start-guide/stop.sh
```

重启：`./start-guide/restart.sh`

数据库管理后台（可选）：`./start-guide/start_db_manager.sh`

脚本会检查 Python 版本、依赖、数据库连通性和 `/api/health`。若失败，看 `logs/backend.log`。

### 手动启动（两个终端）

```bash
# 终端 1 — 后端
cd backend
python3 app.py

# 终端 2 — 前端（必须在 frontend 目录，才能访问 /index.html）
cd frontend
python3 -m http.server 8000
```

## 项目结构

```
.
├── backend/                 # Flask API
│   ├── app.py
│   ├── config.py            # 读取 backend/.env
│   ├── .env.example
│   └── requirements.txt
├── frontend/index.html      # 学生端 + 教师端
├── database/
│   ├── init.sql             # 建库建表
│   ├── verify_and_migrate.sql
│   ├── reset_database.sql
│   ├── db_manager.py        # 管理后台 API（5002）
│   └── db_manager.html
├── start-guide/
│   ├── start.sh
│   ├── stop.sh
│   ├── restart.sh
│   ├── start_db_manager.sh
│   └── DEPLOYMENT.md        # 生产环境
└── USER_GUIDE.md            # 使用说明
```

## 功能特性

### 学生端
- 情绪泡泡池（马卡龙色系）
- 分类倾诉与 AI 暖心回复
- 查看教师回复、线下预约、回复管理
- WebSocket 实时通知

### 教师端
- 学生泡泡罐、待回复管理
- 已自助解决查看、周历预约、数据看板

### 后端
- JWT 认证、Fernet 加密存储、Socket.IO、MySQL

## API（需 JWT，除非另行说明）

健康检查（无需登录）：`GET /api/health`

### 注册
`POST /api/register`

```json
{
  "username": "student1",
  "password": "123456",
  "role": "student",
  "real_name": "张三",
  "email": "zhangsan@example.com"
}
```

### 登录
`POST /api/login`

```json
{
  "username": "student1",
  "password": "123456"
}
```

### 提交问题（学生）
`POST /api/questions`

```json
{
  "emotion_name": "学业压力",
  "content": "最近学习压力很大..."
}
```

### 问题列表
`GET /api/questions`  可选 `status=pending|answered|closed`

### 教师回复
`POST /api/questions/<question_id>/replies`

```json
{ "content": "建议你..." }
```

### 创建预约（学生）
`POST /api/appointments`

```json
{
  "real_name": "张三",
  "appointment_time": "周一 14:00-14:30",
  "question_id": 1
}
```

## WebSocket

```javascript
const socket = io('http://127.0.0.1:5001', {
  auth: { token: 'your-jwt-token' }
});
```

学生：`new_reply`、`appointment_updated`  
教师：`new_question`、`forwarded_question`、`new_appointment`、`student_self_resolved`

## 常见问题

**数据库连接失败**  
确认 MySQL 在跑，库名是 `psychological_platform`，`DATABASE_URI` 与真实密码一致。无密码不要写成 `root:@localhost`。

**启动脚本报端口占用**  
执行 `./start-guide/stop.sh` 后再 `start.sh`。不要和旧进程叠跑。

**前端打不开接口 / CORS**  
必须用 `http://127.0.0.1:8000/index.html`，不要双击打开 HTML。

**`/api/categories` 返回 401**  
正常，该接口需要登录。探活请用 `/api/health`。

**AI 没有回复**  
在 `backend/.env` 填写 `MODELSCOPE_API_KEY` 后重启后端。

## 生产环境

见 [start-guide/DEPLOYMENT.md](start-guide/DEPLOYMENT.md)。生产环境务必更换 `JWT_SECRET_KEY`、`ENCRYPTION_KEY`（32 字符）和数据库密码。

## 许可证

MIT License
