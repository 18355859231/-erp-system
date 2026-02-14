"""数据库上下文管理器 - 自动管理连接的获取和归还"""
from contextlib import contextmanager
from app.utils.db_utils import DatabaseManager

@contextmanager
def get_postgres_cursor():
    """
    PostgreSQL游标上下文管理器
    自动获取连接、创建游标、提交事务、归还连接
    
    使用示例:
    with get_postgres_cursor() as cursor:
        cursor.execute("SELECT * FROM users")
        results = cursor.fetchall()
    """
    conn = None
    cursor = None
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        yield cursor
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@contextmanager
def get_postgres_connection():
    """
    PostgreSQL连接上下文管理器
    自动获取连接、提交事务、归还连接
    
    使用示例:
    with get_postgres_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users")
        results = cursor.fetchall()
        cursor.close()
    """
    conn = None
    try:
        conn = DatabaseManager.get_postgres_connection()
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)
