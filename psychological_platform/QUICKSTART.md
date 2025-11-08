# 快速启动指南

## 前置要求

1. Python 3.10+ (通过conda环境py310)
2. MySQL 5.7+
3. 浏览器（Chrome/Firefox/Safari/Edge）

## 快速启动步骤

### 1. 配置数据库连接

**重要：** 如果遇到数据库连接错误，必须先配置数据库连接！

#### 方法1：使用配置脚本（推荐）

```bash
cd psychological_platform/backend
conda deactivate && conda activate py310
python setup_db_config.py
```

脚本会引导您输入MySQL配置信息并自动创建`.env`文件。

#### 方法2：手动创建.env文件

在 `backend/` 目录下创建 `.env` 文件：

```env
DATABASE_URI=mysql+pymysql://root:你的MySQL密码@localhost:3306/psychological_platform?charset=utf8mb4
JWT_SECRET_KEY=your-secret-key-change-in-production
ENCRYPTION_KEY=your-encryption-key-32-chars!!
HOST=0.0.0.0
PORT=5000
```

**注意：** 如果密码包含特殊字符，需要进行URL编码（如 `@` → `%40`）

#### 方法3：直接修改config.py

编辑 `backend/config.py`，修改第14行的默认连接字符串中的密码。

### 2. 准备数据库

#### 方式1：首次初始化（推荐）

```bash
# 直接执行初始化脚本（会自动处理重复数据）
mysql -u root -p < psychological_platform/database/init.sql
```

或者登录MySQL后执行：
```bash
mysql -u root -p
source /Users/mac/python/AI_assisstant/psychological_platform/database/init.sql
```

**注意**：脚本已使用 `INSERT IGNORE`，可以安全地重复执行，不会报错。

#### 方式2：重置数据库（会删除所有数据）

如果需要完全重置数据库：
```bash
mysql -u root -p < psychological_platform/database/reset_database.sql
mysql -u root -p < psychological_platform/database/init.sql
```

**如果数据库已存在且数据正常，可以跳过此步骤。**

### 3. 启动后端服务

**确保已完成步骤1的数据库配置！**

```bash
cd psychological_platform
./start_backend.sh
```

或者手动启动：
```bash
conda deactivate && conda activate py310
cd psychological_platform/backend
pip install -r requirements.txt
python app.py
```

后端服务将在 `http://localhost:5000` 启动。

### 4. 打开前端页面

#### 学生端
- 方式1: 直接在浏览器中打开 `frontend/student/index.html`
- 方式2: 使用HTTP服务器
  ```bash
  cd frontend/student
  python -m http.server 8000
  ```
  然后访问 http://localhost:8000

#### 教师端
- 方式1: 直接在浏览器中打开 `frontend/teacher/index.html`
- 方式2: 使用HTTP服务器
  ```bash
  cd frontend/teacher
  python -m http.server 8001
  ```
  然后访问 http://localhost:8001

## 测试流程

1. **注册学生账号**
   - 打开学生端
   - 点击"注册"
   - 填写信息（角色自动为学生）
   - 注册成功后登录

2. **注册教师账号**
   - 打开教师端
   - 点击"注册"
   - 填写信息（角色自动为教师）
   - 注册成功后登录

3. **学生提交问题**
   - 在学生端选择分类
   - 输入问题内容（至少10个字符）
   - 点击"提交问题"

4. **教师接收通知**
   - 教师端会自动收到新问题通知
   - 点击问题查看详情
   - 输入回复内容
   - 点击"提交回复"

5. **学生查看回复**
   - 学生端会自动收到回复通知
   - 点击问题查看教师回复

## 常见问题

### 1. 后端启动失败 - 数据库连接错误

**错误信息**: `Access denied for user 'root'@'localhost' (using password: YES)`

**原因**: MySQL密码配置不正确

**解决方法**:
1. 运行配置脚本：`cd backend && python setup_db_config.py`
2. 或手动创建 `.env` 文件，设置正确的数据库密码
3. 或直接修改 `config.py` 中的默认密码

**详细说明**: 请查看 `DATABASE_SETUP.md` 文件

**问题**: MySQL服务未启动
**解决**: 
- macOS: `brew services start mysql`
- Linux: `sudo systemctl start mysql`

**问题**: 模块导入错误
**解决**: 确保已安装所有依赖 `pip install -r requirements.txt`

### 2. 前端无法连接后端

**问题**: CORS错误
**解决**: 检查后端CORS配置，确保允许前端域名

**问题**: API请求失败
**解决**: 检查后端服务是否正常运行，API地址是否正确

### 3. WebSocket连接失败

**问题**: WebSocket连接被拒绝
**解决**: 
- 检查后端服务是否运行
- 检查token是否正确传递
- 查看浏览器控制台和服务器日志

### 4. 数据加密问题

**问题**: 数据无法解密
**解决**: 确保ENCRYPTION_KEY配置正确，不要随意更改

## 开发模式

后端默认运行在debug模式，代码修改后会自动重载。

前端代码修改后需要刷新浏览器。

## 生产部署注意事项

1. 修改JWT_SECRET_KEY为强随机密钥
2. 修改ENCRYPTION_KEY为32字符强密钥
3. 配置HTTPS
4. 限制CORS允许的域名
5. 使用生产级WSGI服务器（如gunicorn）
6. 配置数据库连接池
7. 设置日志记录
8. 配置防火墙和安全组

