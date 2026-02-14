import psycopg2
from psycopg2 import pool
from pymongo import MongoClient
import redis
from neo4j import GraphDatabase
from app.config import Config

class DatabaseManager:
    """数据库管理类（优化版 - 使用连接池）"""
    
    _postgres_pool = None
    _mongodb_client = None
    _redis_client = None
    _neo4j_driver = None
    
    @classmethod
    def init_postgres_pool(cls):
        """初始化PostgreSQL连接池"""
        if cls._postgres_pool is None:
            try:
                cls._postgres_pool = pool.SimpleConnectionPool(
                    minconn=5,
                    maxconn=50,  # 增加连接池大小以避免耗尽
                    **Config.POSTGRES_CONFIG
                )
                print("✓ PostgreSQL连接池初始化成功 (5-50连接)")
            except Exception as e:
                print(f"✗ PostgreSQL连接池初始化失败: {e}")
                raise
    
    @classmethod
    def get_postgres_connection(cls):
        """从连接池获取PostgreSQL连接"""
        try:
            if cls._postgres_pool is None:
                cls.init_postgres_pool()
            return cls._postgres_pool.getconn()
        except Exception as e:
            print(f"PostgreSQL连接失败: {e}")
            raise
    
    @classmethod
    def return_postgres_connection(cls, conn):
        """归还PostgreSQL连接到连接池"""
        if cls._postgres_pool and conn:
            cls._postgres_pool.putconn(conn)
    
    @classmethod
    def get_mongodb_connection(cls):
        """获取MongoDB数据库对象"""
        try:
            if cls._mongodb_client is None:
                cls._mongodb_client = MongoClient(
                    Config.MONGODB_CONFIG['uri'],
                    maxPoolSize=10,
                    minPoolSize=1
                )
                print("✓ MongoDB连接初始化成功")
            return cls._mongodb_client[Config.MONGODB_CONFIG['database']]
        except Exception as e:
            print(f"MongoDB连接失败: {e}")
            raise
    
    @classmethod
    def get_redis_client(cls):
        """获取Redis客户端（可选）"""
        try:
            if cls._redis_client is None:
                cls._redis_client = redis.Redis(
                    **Config.REDIS_CONFIG,
                    max_connections=10
                )
                # 测试连接
                cls._redis_client.ping()
                print("✓ Redis连接成功")
            return cls._redis_client
        except Exception as e:
            print(f"⚠ Redis连接失败，缓存功能将被禁用: {e}")
            cls._redis_client = None
            return None
    
    @classmethod
    def get_neo4j_driver(cls):
        """获取Neo4j驱动"""
        try:
            if cls._neo4j_driver is None:
                cls._neo4j_driver = GraphDatabase.driver(
                    Config.NEO4J_CONFIG['uri'],
                    auth=(Config.NEO4J_CONFIG['user'], Config.NEO4J_CONFIG['password'])
                )
            return cls._neo4j_driver
        except Exception as e:
            print(f"Neo4j连接失败: {e}")
            raise
    
    @classmethod
    def close_all(cls):
        """关闭所有数据库连接"""
        if cls._postgres_pool:
            cls._postgres_pool.closeall()
        if cls._mongodb_client:
            cls._mongodb_client.close()
        if cls._redis_client:
            cls._redis_client.close()
        if cls._neo4j_driver:
            cls._neo4j_driver.close()
