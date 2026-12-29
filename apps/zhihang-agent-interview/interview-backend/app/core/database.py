import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import os

# 数据库配置（与 auth.py 保持一致）
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "zhihang"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "123456"),
    "port": int(os.getenv("DB_PORT", "5432"))
}

@contextmanager
def get_db_connection():
    """
    获取数据库连接的上下文管理器
    使用方式：
    with get_db_connection() as conn:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute("SELECT * FROM ...")
    """
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)
        yield conn
        conn.commit()  # 自动提交事务
    except Exception as e:
        if conn:
            conn.rollback()  # 出错时回滚
        print(f"❌ 数据库操作失败: {e}")
        raise
    finally:
        if conn:
            conn.close()  # 确保连接关闭

def execute_query(query: str, params: tuple = None):
    """
    执行查询语句并返回所有结果
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        results = cursor.fetchall()
        cursor.close()
        return results

def execute_one(query: str, params: tuple = None):
    """
    执行查询语句并返回单条结果
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        result = cursor.fetchone()
        cursor.close()
        return result

def execute_update(query: str, params: tuple = None):
    """
    执行更新/插入/删除语句
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        cursor.close()
        # 连接会在 context manager 中自动 commit
