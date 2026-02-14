import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    """应用配置类"""
    
    # Flask配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # PostgreSQL配置（连接虚拟机上的Docker容器）
    POSTGRES_CONFIG = {
        'host': os.getenv('POSTGRES_HOST', '192.168.182.134'),
        'port': int(os.getenv('POSTGRES_PORT', 5432)),
        'database': os.getenv('POSTGRES_DB', 'erp_api'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'postgres')
    }
    
    # MongoDB配置（连接虚拟机上的Docker容器）
    MONGODB_CONFIG = {
        'uri': os.getenv('MONGODB_URI', 'mongodb://root:mongo@192.168.182.134:27017/admin'),
        'database': os.getenv('MONGODB_DB', 'erp_api')
    }
    
    # Redis配置（本地）
    REDIS_CONFIG = {
        'host': os.getenv('REDIS_HOST', 'localhost'),
        'port': int(os.getenv('REDIS_PORT', 6379)),
        'db': int(os.getenv('REDIS_DB', 0)),
        'password': os.getenv('REDIS_PASSWORD', None),
        'decode_responses': True
    }
    
    # 图片服务器配置
    PHOTO_SERVER_URL = os.getenv('PHOTO_SERVER_URL', 'http://192.168.182.134:9999')
    
    # Neo4j配置
    NEO4J_CONFIG = {
        'uri': os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
        'user': os.getenv('NEO4J_USER', 'neo4j'),
        'password': os.getenv('NEO4J_PASSWORD', 'neo4j')
    }
