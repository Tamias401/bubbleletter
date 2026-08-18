import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / '.env')

class Config:
    # 数据库配置
    # 注意：默认使用空密码，如果您的MySQL有密码，请：
    # 1. 运行 python setup_db_config.py 进行配置
    # 2. 或创建 .env 文件设置 DATABASE_URI
    # 3. 或直接修改下面的默认值
    # 空密码格式: mysql+pymysql://root@localhost:3306/数据库名?charset=utf8mb4
    # 有密码格式: mysql+pymysql://root:密码@localhost:3306/数据库名?charset=utf8mb4
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URI',
        'mysql+pymysql://root@localhost:3306/psychological_platform?charset=utf8mb4'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT配置
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24小时
    
    # Session配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')  # Session密钥
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = 86400  # 24小时
    
    # 加密密钥（用于数据加密）
    ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY', 'your-encryption-key-32-chars!!')
    
    # WebSocket配置
    SOCKETIO_CORS_ALLOWED_ORIGINS = "*"
    
    # 服务器配置
    # 注意：macOS的AirPlay接收器默认占用5000端口
    # 如果5000端口被占用，可以：
    # 1. 修改为其他端口（如5001）
    # 2. 或关闭AirPlay接收器：系统设置 > 通用 > AirDrop和隔空播放 > AirPlay接收器 > 关闭
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5001))  # 改为5001避免与AirPlay冲突

