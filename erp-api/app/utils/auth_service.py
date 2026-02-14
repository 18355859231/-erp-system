from app.utils.db_utils import DatabaseManager
from werkzeug.security import check_password_hash

class AuthService:
    """认证服务类"""
    
    @staticmethod
    def verify_user(username, password):
        """验证用户（从数据库查询并验证密码）"""
        try:
            # 从PostgreSQL查询用户
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, username, password, email, nickname
                FROM t_author
                WHERE username = %s
            """, (username,))
            
            user = cursor.fetchone()
            cursor.close()
            
            if not user:
                return False
            
            # 验证密码哈希
            stored_password_hash = user[2]
            return check_password_hash(stored_password_hash, password)
            
        except Exception as e:
            print(f"验证用户失败: {e}")
            return False
    
    @staticmethod
    def store_token(username, token, expire=3600):
        """存储Token到Redis"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            if not redis_client:
                return True  # Redis不可用时，只依赖JWT验证
            # 使用用户名作为key，Token作为value
            redis_client.setex(f'token:{username}', expire, token)
            return True
        except Exception as e:
            print(f"存储Token失败: {e}")
            return True  # 失败时也返回True，只依赖JWT验证
    
    @staticmethod
    def verify_token(username, token):
        """验证Token"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            if not redis_client:
                return True  # Redis不可用时，只依赖JWT验证
            stored_token = redis_client.get(f'token:{username}')
            if stored_token is None:
                return False
            # Redis返回的是bytes，需要解码
            if isinstance(stored_token, bytes):
                stored_token = stored_token.decode('utf-8')
            return stored_token == token
        except Exception as e:
            print(f"验证Token失败: {e}")
            return True  # 失败时也返回True，只依赖JWT验证
    
    @staticmethod
    def revoke_token(token):
        """撤销Token（加入黑名单）"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            if not redis_client:
                return True  # Redis不可用时，返回True
            # 将Token加入黑名单，设置过期时间
            redis_client.setex(f'blacklist:{token}', 3600, '1')
            return True
        except Exception as e:
            print(f"撤销Token失败: {e}")
            return False
    
    @staticmethod
    def is_token_blacklisted(token):
        """检查Token是否在黑名单中"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            if not redis_client:
                return False  # Redis不可用时，认为不在黑名单
            result = redis_client.get(f'blacklist:{token}')
            return result is not None
        except Exception as e:
            print(f"检查Token黑名单失败: {e}")
            return False
