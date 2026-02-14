import json
from app.utils.db_utils import DatabaseManager

class CacheService:
    """缓存服务类"""
    
    @staticmethod
    def get_cache(key):
        """获取缓存"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            if not redis_client:
                return None
            value = redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            print(f"获取缓存失败: {e}")
            return None
    
    @staticmethod
    def set_cache(key, value, expire=300):
        """设置缓存"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            if not redis_client:
                return False
            redis_client.setex(key, expire, json.dumps(value, ensure_ascii=False))
            return True
        except Exception as e:
            print(f"设置缓存失败: {e}")
            return False
    
    @staticmethod
    def delete_cache(key):
        """删除缓存"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            redis_client.delete(key)
            return True
        except Exception as e:
            print(f"删除缓存失败: {e}")
            return False
    
    @staticmethod
    def clear_pattern(pattern):
        """清除匹配模式的缓存"""
        try:
            redis_client = DatabaseManager.get_redis_client()
            keys = redis_client.keys(pattern)
            if keys:
                redis_client.delete(*keys)
            return True
        except Exception as e:
            print(f"清除缓存失败: {e}")
            return False
