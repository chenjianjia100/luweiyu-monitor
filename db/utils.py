import os
import shutil
from datetime import datetime
import config
from .connection import get_db_connection


def check_db_exists():
    """检查数据库文件是否存在"""
    return os.path.exists(config.DB_PATH)


def get_db_info():
    """
    获取数据库信息
    
    返回:
        数据库信息字典
    """
    info = {
        'db_path': config.DB_PATH,
        'db_exists': check_db_exists(),
        'table_count': 0,
        'tables': []
    }

    if info['db_exists']:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            info['table_count'] = len(tables)
            info['tables'] = [t['name'] for t in tables]

            for table in info['tables']:
                cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
                count = cursor.fetchone()['count']
                info[f'{table}_count'] = count

    return info


def vacuum_database():
    """
    优化数据库（清理碎片，减小文件大小）
    
    返回:
        操作是否成功
    """
    try:
        with get_db_connection() as conn:
            conn.execute("VACUUM")
            conn.commit()
        return True
    except Exception as e:
        print(f"数据库优化失败: {e}")
        return False


def analyze_database():
    """
    分析数据库并更新统计信息（优化查询计划）
    
    返回:
        操作是否成功
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()

            for table in tables:
                conn.execute(f"ANALYZE {table['name']}")

            conn.commit()
        return True
    except Exception as e:
        print(f"数据库分析失败: {e}")
        return False


def backup_database(backup_path=None):
    """
    备份数据库
    
    参数:
        backup_path: 备份文件路径，默认在data/backups/目录
    
    返回:
        备份文件路径或None（失败时）
    """
    if not check_db_exists():
        return None

    if backup_path is None:
        backup_dir = os.path.join(os.path.dirname(config.DB_PATH), 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = os.path.join(backup_dir, f'backup_{timestamp}.db')

    try:
        shutil.copy2(config.DB_PATH, backup_path)
        return backup_path
    except Exception as e:
        print(f"数据库备份失败: {e}")
        return None