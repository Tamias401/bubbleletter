#!/usr/bin/env python3
"""
数据库配置辅助脚本
帮助用户设置正确的数据库连接配置
"""

import os
import sys

def create_env_file():
    """创建.env配置文件"""
    print("=" * 60)
    print("数据库配置设置")
    print("=" * 60)
    print()
    
    # 获取用户输入
    print("请输入MySQL数据库配置信息：")
    print()
    
    db_user = input("数据库用户名 [root]: ").strip() or "root"
    db_password = input("数据库密码（无密码请直接回车）: ").strip()
    
    db_host = input("数据库主机 [localhost]: ").strip() or "localhost"
    db_port = input("数据库端口 [3306]: ").strip() or "3306"
    db_name = input("数据库名称 [psychological_platform]: ").strip() or "psychological_platform"
    
    # 构建连接字符串
    # 对密码中的特殊字符进行URL编码
    from urllib.parse import quote_plus
    encoded_password = quote_plus(db_password)
    if db_password:
        database_uri = f"mysql+pymysql://{db_user}:{encoded_password}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"
    else:
        database_uri = f"mysql+pymysql://{db_user}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"
    
    # 生成.env文件内容
    env_content = f"""# 数据库配置
DATABASE_URI={database_uri}

# JWT / Session 密钥（生产环境请换成强随机值）
JWT_SECRET_KEY=your-secret-key-change-in-production-please-use-strong-random-key
SECRET_KEY=your-secret-key-change-in-production-please-use-strong-random-key

# 加密密钥（必须是 32 字符，用于加密问题和回复内容）
ENCRYPTION_KEY=your-encryption-key-32-chars!!

# 服务器配置（macOS 上请勿使用 5000，AirPlay 常占用该端口）
HOST=0.0.0.0
PORT=5001

# AI（不填则应用仍可启动，但 AI 回复不可用）
MODELSCOPE_API_KEY=
"""
    
    # 写入文件
    env_file_path = os.path.join(os.path.dirname(__file__), '.env')
    try:
        with open(env_file_path, 'w', encoding='utf-8') as f:
            f.write(env_content)
        print()
        print(f"✅ 配置文件已创建: {env_file_path}")
        print()
        print("配置内容（隐藏密码）:")
        print(f"  用户: {db_user}")
        print(f"  主机: {db_host}")
        print(f"  端口: {db_port}")
        print(f"  数据库: {db_name}")
        print()
        
        # 测试连接
        print("正在测试数据库连接...")
        if test_connection(database_uri):
            print("✅ 数据库连接测试成功！")
            return True
        else:
            print("⚠️  数据库连接测试失败，请检查配置")
            print("   配置文件已保存，您可以稍后手动修改")
            return False
            
    except Exception as e:
        print(f"❌ 创建配置文件失败: {e}")
        return False

def test_connection(database_uri):
    """测试数据库连接"""
    try:
        from sqlalchemy import create_engine, text
        engine = create_engine(database_uri)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"   错误信息: {e}")
        return False

def main():
    """主函数"""
    env_file = os.path.join(os.path.dirname(__file__), '.env')
    
    if os.path.exists(env_file):
        print(f"⚠️  配置文件 {env_file} 已存在")
        overwrite = input("是否覆盖？(y/N): ").strip().lower()
        if overwrite != 'y':
            print("已取消")
            return
    
    if create_env_file():
        print()
        print("=" * 60)
        print("配置完成！现在可以启动后端服务了：")
        print("  python app.py")
        print("=" * 60)
    else:
        print()
        print("=" * 60)
        print("配置已保存，但连接测试失败。")
        print("请检查：")
        print("  1. MySQL服务是否运行")
        print("  2. 数据库用户名和密码是否正确")
        print("  3. 数据库是否已创建")
        print("=" * 60)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        sys.exit(1)



