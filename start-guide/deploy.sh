#!/bin/bash

# 生产环境部署脚本
# 使用方法: ./deploy.sh [server_user] [server_host] [domain]

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SERVER_USER="${1:-ubuntu}"
SERVER_HOST="${2:-your-server-ip}"
DOMAIN="${3:-your-domain.com}"

echo "=========================================="
echo "生产环境部署脚本"
echo "=========================================="
echo "服务器: $SERVER_USER@$SERVER_HOST"
echo "域名: $DOMAIN"
echo ""

# 检查参数
if [ "$SERVER_HOST" == "your-server-ip" ] || [ "$DOMAIN" == "your-domain.com" ]; then
    echo "⚠️  请提供服务器IP和域名"
    echo "使用方法: ./deploy.sh [user] [server_ip] [domain]"
    echo "示例: ./deploy.sh ubuntu 192.168.1.100 example.com"
    exit 1
fi

# 确认部署
read -p "确认部署到 $SERVER_USER@$SERVER_HOST? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
fi

echo ""
echo "【1/5】打包项目文件..."
cd "$ROOT"
tar --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='venv' \
    --exclude='*.log' \
    --exclude='.env' \
    -czf /tmp/psychological_platform.tar.gz .

echo "✅ 打包完成"
echo ""

echo "【2/5】上传文件到服务器..."
scp /tmp/psychological_platform.tar.gz $SERVER_USER@$SERVER_HOST:/tmp/
echo "✅ 上传完成"
echo ""

echo "【3/5】在服务器上解压和配置..."
ssh $SERVER_USER@$SERVER_HOST << 'ENDSSH'
set -e

# 创建目录
sudo mkdir -p /var/www/psychological_platform
sudo chown -R $USER:$USER /var/www/psychological_platform

# 解压文件
cd /var/www/psychological_platform
tar -xzf /tmp/psychological_platform.tar.gz
rm /tmp/psychological_platform.tar.gz

# 创建虚拟环境
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# 创建日志目录
mkdir -p /var/www/psychological_platform/logs

echo "✅ 文件解压和依赖安装完成"
ENDSSH

echo ""

echo "【4/5】配置环境变量..."
echo "请在服务器上创建 .env 文件："
echo "  cd /var/www/psychological_platform/backend"
echo "  nano .env"
echo ""
echo "参考内容："
echo "  DATABASE_URI=mysql+pymysql://user:password@localhost:3306/psychological_platform?charset=utf8mb4"
echo "  JWT_SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
echo "  ENCRYPTION_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(16))')"
echo "  HOST=0.0.0.0"
echo "  PORT=5001"
echo "  FLASK_ENV=production"
echo ""

read -p "是否现在SSH到服务器配置? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ssh $SERVER_USER@$SERVER_HOST
fi

echo ""
echo "【5/5】部署说明..."
echo ""
echo "接下来的步骤："
echo "1. 配置数据库："
echo "   mysql -u root -p < /var/www/psychological_platform/database/init.sql"
echo ""
echo "2. 配置Supervisor（参考 DEPLOYMENT.md）"
echo ""
echo "3. 配置Nginx（参考 DEPLOYMENT.md，替换域名：$DOMAIN）"
echo ""
echo "4. 配置SSL证书："
echo "   sudo certbot --nginx -d $DOMAIN -d www.$DOMAIN"
echo ""
echo "详细步骤请参考: start-guide/DEPLOYMENT.md"
echo ""
echo "=========================================="
echo "部署脚本执行完成"
echo "=========================================="

