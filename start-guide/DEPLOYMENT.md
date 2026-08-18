# 生产环境部署指南

本地开发请先看仓库根目录 [README.md](../README.md)，不要用本文档替代 `start-guide/start.sh`。

本文档介绍如何将本仓库部署到生产服务器。克隆后的**项目根目录**应包含 `backend/`、`frontend/`、`database/`。

## 📋 前置要求

### 服务器要求
- **操作系统**: Ubuntu 20.04+ / CentOS 7+ / Debian 10+
- **Python**: 3.10+
- **MySQL**: 5.7+ 或 8.0+
- **内存**: 至少 2GB RAM
- **磁盘**: 至少 10GB 可用空间

### 软件要求
- Nginx（反向代理和静态文件服务）
- Supervisor 或 systemd（进程管理）
- SSL证书（Let's Encrypt推荐）

## 🚀 部署步骤

### 1. 服务器环境准备

#### 1.1 更新系统
```bash
sudo apt update && sudo apt upgrade -y  # Ubuntu/Debian
# 或
sudo yum update -y  # CentOS
```

#### 1.2 安装基础软件
```bash
# Ubuntu/Debian
sudo apt install -y python3 python3-pip python3-venv mysql-server nginx git

# CentOS
sudo yum install -y python3 python3-pip mysql-server nginx git
```

#### 1.3 安装MySQL
```bash
# Ubuntu/Debian
sudo apt install -y mysql-server
sudo systemctl start mysql
sudo systemctl enable mysql

# CentOS
sudo yum install -y mysql-server
sudo systemctl start mysqld
sudo systemctl enable mysqld
```

#### 1.4 配置MySQL
```bash
sudo mysql_secure_installation
```

创建数据库和用户：
```sql
CREATE DATABASE psychological_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'psy_user'@'localhost' IDENTIFIED BY 'your_strong_password';
GRANT ALL PRIVILEGES ON psychological_platform.* TO 'psy_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2. 部署项目代码

#### 2.1 克隆或上传项目
```bash
# 方式1: 使用git
cd /var/www
sudo git clone <your-repo-url> psychological_platform
sudo chown -R $USER:$USER psychological_platform
# 目录内应能看到 backend/、frontend/、database/
```

#### 2.2 创建Python虚拟环境
```bash
cd /var/www/psychological_platform/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn  # 生产级WSGI服务器
```

### 3. 配置环境变量

#### 3.1 创建生产环境配置文件
```bash
cd /var/www/psychological_platform/backend
nano .env
```

`.env` 文件内容：
```env
# 数据库配置
DATABASE_URI=mysql+pymysql://psy_user:your_strong_password@localhost:3306/psychological_platform?charset=utf8mb4

# JWT密钥（使用强随机密钥）
JWT_SECRET_KEY=your-very-strong-secret-key-change-this-in-production-min-32-chars

# 加密密钥（必须32字符）
ENCRYPTION_KEY=your-encryption-key-32-chars-exactly!!

# 服务器配置
HOST=0.0.0.0
PORT=5001
FLASK_ENV=production
MODELSCOPE_API_KEY=your-modelscope-token
```

**重要**: 使用强随机密钥生成工具：
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"  # JWT密钥
python3 -c "import secrets; print(secrets.token_hex(16))"  # 加密密钥（32字符）
```

#### 3.2 初始化数据库
```bash
mysql -u psy_user -p psychological_platform < /var/www/psychological_platform/database/init.sql
mysql -u psy_user -p psychological_platform < /var/www/psychological_platform/database/verify_and_migrate.sql
```

### 4. 配置Gunicorn

#### 4.1 创建Gunicorn配置文件
```bash
cd /var/www/psychological_platform/backend
nano gunicorn_config.py
```

`gunicorn_config.py` 内容：
```python
import multiprocessing
import os

# 服务器socket
bind = "127.0.0.1:5001"
backlog = 2048

# Worker进程
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "eventlet"  # 支持WebSocket
worker_connections = 1000
timeout = 30
keepalive = 2

# 日志
accesslog = "/var/www/psychological_platform/logs/gunicorn_access.log"
errorlog = "/var/www/psychological_platform/logs/gunicorn_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# 进程命名
proc_name = "psychological_platform"

# 服务器钩子
def on_starting(server):
    server.log.info("服务器启动中...")

def on_reload(server):
    server.log.info("服务器重载中...")

def when_ready(server):
    server.log.info("服务器已就绪，监听 %s", server.address)

def worker_int(worker):
    worker.log.info("Worker收到INT或QUIT信号")

def pre_fork(server, worker):
    pass

def post_fork(server, worker):
    server.log.info("Worker spawned (pid: %s)", worker.pid)

def post_worker_init(worker):
    worker.log.info("Worker初始化完成 (pid: %s)", worker.pid)
```

#### 4.2 创建日志目录
```bash
mkdir -p /var/www/psychological_platform/logs
```

### 5. 配置Supervisor（进程管理）

#### 5.1 安装Supervisor
```bash
sudo apt install -y supervisor  # Ubuntu/Debian
# 或
sudo yum install -y supervisor  # CentOS
```

#### 5.2 创建Supervisor配置
```bash
sudo nano /etc/supervisor/conf.d/psychological_platform.conf
```

配置内容：
```ini
[program:psychological_platform]
command=/var/www/psychological_platform/backend/venv/bin/gunicorn -c /var/www/psychological_platform/backend/gunicorn_config.py app:app
directory=/var/www/psychological_platform/backend
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/www/psychological_platform/logs/supervisor.log
environment=PATH="/var/www/psychological_platform/backend/venv/bin"
```

#### 5.3 启动服务
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start psychological_platform
sudo supervisorctl status
```

### 6. 配置Nginx

#### 6.1 创建Nginx配置
```bash
sudo nano /etc/nginx/sites-available/psychological_platform
```

配置内容：
```nginx
# 上游服务器（后端API）
upstream backend {
    server 127.0.0.1:5001;
    keepalive 32;
}

# HTTP服务器（重定向到HTTPS）
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    
    # Let's Encrypt验证
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }
    
    # 重定向到HTTPS
    location / {
        return 301 https://$server_name$request_uri;
    }
}

# HTTPS服务器
server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;
    
    # SSL证书配置
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # 安全头
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # 日志
    access_log /var/log/nginx/psychological_platform_access.log;
    error_log /var/log/nginx/psychological_platform_error.log;
    
    # 客户端最大上传大小
    client_max_body_size 10M;
    
    # 主页前端
    location / {
        root /var/www/psychological_platform/frontend;
        try_files $uri $uri/ /index.html;
        index index.html;
        
        # 缓存静态资源
        location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # 后端API
    location /api {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # WebSocket支持
    location /socket.io {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket超时设置
        proxy_connect_timeout 7d;
        proxy_send_timeout 7d;
        proxy_read_timeout 7d;
    }
    
    # 数据库管理后台（可选，建议限制访问）
    location /db-manager {
        # 可以添加IP白名单或基本认证
        # allow 192.168.1.0/24;
        # deny all;
        # auth_basic "Database Manager";
        # auth_basic_user_file /etc/nginx/.htpasswd;
        
        alias /var/www/psychological_platform/database;
        try_files $uri $uri/ /db_manager.html;
        index db_manager.html;
    }
    
    # 数据库管理API（可选）
    location /db-api {
        # 同样建议添加访问限制
        proxy_pass http://127.0.0.1:5002;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### 6.2 启用配置
```bash
sudo ln -s /etc/nginx/sites-available/psychological_platform /etc/nginx/sites-enabled/
sudo nginx -t  # 测试配置
sudo systemctl restart nginx
```

### 7. 配置SSL证书（Let's Encrypt）

#### 7.1 安装Certbot
```bash
sudo apt install -y certbot python3-certbot-nginx  # Ubuntu/Debian
# 或
sudo yum install -y certbot python3-certbot-nginx  # CentOS
```

#### 7.2 获取证书
```bash
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

#### 7.3 自动续期
```bash
sudo certbot renew --dry-run  # 测试
# Certbot会自动配置cron任务
```

### 8. 配置数据库管理后台（可选）

如果需要部署数据库管理后台：

#### 8.1 创建数据库管理后台的Supervisor配置
```bash
sudo nano /etc/supervisor/conf.d/db_manager.conf
```

```ini
[program:db_manager]
command=/var/www/psychological_platform/backend/venv/bin/python /var/www/psychological_platform/database/db_manager.py
directory=/var/www/psychological_platform/database
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/www/psychological_platform/logs/db_manager.log
environment=PATH="/var/www/psychological_platform/backend/venv/bin"
```

#### 8.2 启动服务
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start db_manager
```

### 9. 防火墙配置

#### 9.1 配置UFW（Ubuntu）
```bash
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

#### 9.2 配置firewalld（CentOS）
```bash
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --reload
```

### 10. 安全加固

#### 10.1 限制数据库管理后台访问
编辑Nginx配置，添加IP白名单：
```nginx
location /db-manager {
    allow 192.168.1.0/24;  # 允许的IP段
    allow 10.0.0.0/8;      # 允许的IP段
    deny all;              # 拒绝其他所有访问
    # ... 其他配置
}
```

#### 10.2 配置基本认证（可选）
```bash
sudo apt install -y apache2-utils
sudo htpasswd -c /etc/nginx/.htpasswd admin
```

在Nginx配置中启用：
```nginx
auth_basic "Database Manager";
auth_basic_user_file /etc/nginx/.htpasswd;
```

#### 10.3 定期备份数据库
创建备份脚本：
```bash
sudo nano /usr/local/bin/backup_database.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/psychological_platform"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
mysqldump -u psy_user -p'your_password' psychological_platform | gzip > $BACKUP_DIR/backup_$DATE.sql.gz
# 保留最近7天的备份
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +7 -delete
```

添加到cron：
```bash
sudo chmod +x /usr/local/bin/backup_database.sh
sudo crontab -e
# 添加：0 2 * * * /usr/local/bin/backup_database.sh
```

## 🔧 维护操作

### 查看服务状态
```bash
sudo supervisorctl status
sudo systemctl status nginx
sudo systemctl status mysql
```

### 查看日志
```bash
# 应用日志
tail -f /var/www/psychological_platform/logs/gunicorn_error.log
tail -f /var/www/psychological_platform/logs/supervisor.log

# Nginx日志
tail -f /var/log/nginx/psychological_platform_error.log
tail -f /var/log/nginx/psychological_platform_access.log
```

### 重启服务
```bash
# 重启应用
sudo supervisorctl restart psychological_platform

# 重启Nginx
sudo systemctl restart nginx

# 重启MySQL
sudo systemctl restart mysql
```

### 更新代码
```bash
cd /var/www/psychological_platform
git pull  # 或上传新代码
source backend/venv/bin/activate
pip install -r backend/requirements.txt
sudo supervisorctl restart psychological_platform
```

## 📊 监控建议

### 1. 系统监控
- 使用 `htop` 或 `top` 监控系统资源
- 使用 `df -h` 监控磁盘空间
- 使用 `free -h` 监控内存使用

### 2. 应用监控
- 监控Gunicorn worker进程
- 监控数据库连接数
- 监控API响应时间

### 3. 日志监控
- 定期检查错误日志
- 设置日志轮转（logrotate）

## ⚠️ 注意事项

1. **生产环境配置**：
   - 必须修改所有默认密钥
   - 使用强密码
   - 限制数据库管理后台访问

2. **性能优化**：
   - 根据服务器配置调整Gunicorn worker数量
   - 配置MySQL连接池
   - 启用Nginx缓存

3. **安全建议**：
   - 定期更新系统和依赖
   - 使用防火墙限制访问
   - 定期备份数据库
   - 监控异常访问

4. **域名配置**：
   - 将 `your-domain.com` 替换为实际域名
   - 确保DNS记录正确指向服务器IP

## 🆘 故障排查

### 服务无法启动
1. 检查日志：`sudo supervisorctl tail -f psychological_platform stderr`
2. 检查端口占用：`sudo netstat -tulpn | grep 5001`
3. 检查权限：确保www-data用户有访问权限

### 数据库连接失败
1. 检查MySQL服务：`sudo systemctl status mysql`
2. 测试连接：`mysql -u psy_user -p`
3. 检查防火墙：确保MySQL端口开放

### Nginx 502错误
1. 检查后端服务是否运行
2. 检查Nginx错误日志
3. 检查upstream配置

## 📚 参考资源

- [Gunicorn文档](https://docs.gunicorn.org/)
- [Nginx文档](https://nginx.org/en/docs/)
- [Supervisor文档](http://supervisord.org/)
- [Let's Encrypt文档](https://letsencrypt.org/docs/)

