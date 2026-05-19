from contextlib import contextmanager
import sqlite3
import config


@contextmanager
def get_db_connection():
    """
    获取数据库连接（上下文管理器）
    
    使用示例:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM user")
            result = cursor.fetchall()
    """
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def get_connection():
    """
    获取数据库连接（非上下文管理器版本）
    
    使用示例:
        conn = get_connection()
        cursor = conn.cursor()
        # ... 操作
        conn.close()
    """
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db_transaction():
    """
    获取数据库事务（上下文管理器）
    
    使用示例:
        with get_db_transaction() as (conn, cursor):
            cursor.execute("INSERT INTO ...")
            cursor.execute("UPDATE ...")
            # 如果发生异常，自动回滚
            # 否则自动提交
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        yield conn, cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()