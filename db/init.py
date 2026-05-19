"""
数据库初始化模块
用于创建所有表和索引
"""
import os
import config
from .connection import get_db_connection


def init_db():
    """
    初始化数据库，创建所有表和索引
    """
    print("正在初始化数据库...")

    os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)

    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL UNIQUE,
                password VARCHAR(200) NOT NULL,
                address VARCHAR(100),
                join_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_activate BOOLEAN DEFAULT 1,
                is_staff BOOLEAN DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS email_captcha (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email VARCHAR(100) NOT NULL UNIQUE,
                captcha VARCHAR(100) NOT NULL,
                used BOOLEAN DEFAULT 0 NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS question (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(100) NOT NULL,
                content TEXT NOT NULL,
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                author_id INTEGER,
                FOREIGN KEY (author_id) REFERENCES user(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS answer (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                question_id INTEGER,
                author_id INTEGER,
                FOREIGN KEY (question_id) REFERENCES question(id),
                FOREIGN KEY (author_id) REFERENCES user(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS software (
                id INTEGER PRIMARY KEY,
                title VARCHAR(100) NOT NULL,
                content TEXT NOT NULL,
                link TEXT NOT NULL,
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                label VARCHAR(100),
                category VARCHAR(100),
                img_path VARCHAR(100),
                is_show BOOLEAN DEFAULT 1
            )
        """)

        _create_indexes(cursor)
        conn.commit()

    print("数据库初始化完成！")


def _create_indexes(cursor):
    """
    创建数据库索引以优化查询性能
    """
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_user_email 
        ON user(email)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_email_captcha_email 
        ON email_captcha(email)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_question_author 
        ON question(author_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_answer_question 
        ON answer(question_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_answer_author 
        ON answer(author_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_software_category 
        ON software(category)
    """)


def reset_db():
    """
    重置数据库（删除所有表并重新创建）
    """
    print("正在重置数据库...")

    if os.path.exists(config.DB_PATH):
        os.remove(config.DB_PATH)
        print("已删除现有数据库文件")

    init_db()
    print("数据库重置完成！")