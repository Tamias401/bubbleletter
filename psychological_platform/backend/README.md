# 后端服务文档

## 概述

心理交互平台的后端服务，基于Flask框架开发，提供RESTful API和WebSocket实时通信功能。

## 文件说明

### app.py
主应用文件，包含：
- Flask应用初始化
- 路由定义（认证、问题、回复等）
- WebSocket事件处理
- 数据库初始化

### models.py
数据库模型定义：
- `User`: 用户模型（学生和教师）
- `Category`: 问题分类模型
- `Question`: 问题模型
- `Reply`: 回复模型

### config.py
配置文件，包含：
- 数据库连接配置
- JWT配置
- 加密密钥配置
- 服务器配置

### encryption.py
数据加密服务：
- 使用Fernet对称加密
- 支持文本加密和解密
- 使用PBKDF2派生密钥

### requirements.txt
Python依赖包列表

## 运行方式

```bash
# 激活conda环境
conda deactivate && conda activate py310

# 安装依赖
pip install -r requirements.txt

# 运行服务
python app.py
```

## 环境变量

创建`.env`文件（可选，会覆盖config.py中的默认值）：

```env
DATABASE_URI=mysql+pymysql://root:password@localhost:3306/psychological_platform?charset=utf8mb4
JWT_SECRET_KEY=your-secret-key-change-in-production
ENCRYPTION_KEY=your-encryption-key-32-chars!!
HOST=0.0.0.0
PORT=5000
```

## API端点

详见主README.md中的API文档部分。

## WebSocket

使用Flask-SocketIO实现WebSocket功能，支持：
- 实时推送新问题给教师
- 实时推送回复给学生
- 基于JWT的WebSocket认证

## 数据库

使用Flask-SQLAlchemy作为ORM，支持MySQL数据库。

首次运行时会自动创建表结构并插入默认分类数据。



