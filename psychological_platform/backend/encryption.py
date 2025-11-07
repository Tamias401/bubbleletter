from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os

class EncryptionService:
    """数据加密服务"""
    
    def __init__(self, key=None):
        if key:
            # 如果提供了密钥，使用PBKDF2派生密钥
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'psychological_platform_salt',
                iterations=100000,
                backend=default_backend()
            )
            key_bytes = key.encode() if isinstance(key, str) else key
            derived_key = base64.urlsafe_b64encode(kdf.derive(key_bytes))
            self.cipher = Fernet(derived_key)
        else:
            # 如果没有提供密钥，生成新密钥（仅用于测试）
            key = Fernet.generate_key()
            self.cipher = Fernet(key)
    
    def encrypt(self, plaintext):
        """加密文本"""
        if not plaintext:
            return None
        try:
            plaintext_bytes = plaintext.encode('utf-8') if isinstance(plaintext, str) else plaintext
            encrypted = self.cipher.encrypt(plaintext_bytes)
            return encrypted.decode('utf-8')
        except Exception as e:
            print(f"加密过程出错: {e}")
            print(f"明文类型: {type(plaintext)}, 长度: {len(plaintext) if plaintext else 0}")
            raise
    
    def decrypt(self, ciphertext):
        """解密文本"""
        if not ciphertext:
            return None
        ciphertext_bytes = ciphertext.encode('utf-8') if isinstance(ciphertext, str) else ciphertext
        decrypted = self.cipher.decrypt(ciphertext_bytes)
        return decrypted.decode('utf-8')

# 全局加密服务实例（在app初始化时设置）
encryption_service = None
_encryption_lock = None

def init_encryption(key):
    """初始化加密服务"""
    global encryption_service, _encryption_lock
    try:
        encryption_service = EncryptionService(key)
        # 测试加密服务是否正常工作
        test_text = "test_encryption"
        encrypted = encryption_service.encrypt(test_text)
        decrypted = encryption_service.decrypt(encrypted)
        if decrypted != test_text:
            raise ValueError("加密服务测试失败：加密解密不匹配")
        print("加密服务初始化并测试成功")
        return encryption_service
    except Exception as e:
        print(f"加密服务初始化失败: {e}")
        import traceback
        traceback.print_exc()
        raise

