"""
数据库迁移工具
用于数据库结构升级和数据迁移
"""
import sqlite3
import config


def get_table_columns(table_name):
    """
    获取表的所有列
    
    参数:
        table_name: 表名
    
    返回:
        列名集合
    """
    try:
        conn = sqlite3.connect(config.DB_PATH)
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = {row[1] for row in cursor.fetchall()}
        conn.close()
        return columns
    except Exception as e:
        print(f"获取表列失败 {table_name}: {e}")
        return set()


def add_column(table_name, column_name, column_type):
    """
    向表中添加新列
    
    参数:
        table_name: 表名
        column_name: 新列名
        column_type: 列类型
    
    返回:
        是否成功
    """
    try:
        conn = sqlite3.connect(config.DB_PATH)
        cursor = conn.cursor()
        
        columns = get_table_columns(table_name)
        if column_name in columns:
            print(f"  ℹ️  列已存在: {column_name}")
            conn.close()
            return True
        
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")
        conn.commit()
        conn.close()
        print(f"  ✅ 添加列: {column_name}")
        return True
    
    except Exception as e:
        print(f"  ❌ 添加列失败 {column_name}: {e}")
        return False


def migrate_add_user_fields():
    """
    为用户表添加新字段
    """
    print("正在迁移用户表...")
    
    new_columns = [
        ("phone", "VARCHAR(20)"),
        ("avatar", "VARCHAR(200)"),
        ("last_login", "DATETIME"),
        ("login_count", "INTEGER DEFAULT 0")
    ]
    
    added_count = 0
    for col_name, col_type in new_columns:
        if add_column("user", col_name, col_type):
            added_count += 1
    
    print(f"用户表迁移完成！共添加 {added_count} 个新列")


def migrate_add_software_fields():
    """
    为软件表添加新字段
    """
    print("正在迁移软件表...")
    
    new_columns = [
        ("version", "VARCHAR(20)"),
        ("download_count", "INTEGER DEFAULT 0"),
        ("rating", "REAL DEFAULT 0"),
        ("description", "TEXT")
    ]
    
    added_count = 0
    for col_name, col_type in new_columns:
        if add_column("software", col_name, col_type):
            added_count += 1
    
    print(f"软件表迁移完成！共添加 {added_count} 个新列")


def check_migration_status():
    """
    检查迁移状态
    
    返回:
        dict: 迁移状态信息
    """
    status = {
        "user_table": {
            "required": ["phone", "avatar", "last_login", "login_count"],
            "missing": []
        },
        "software_table": {
            "required": ["version", "download_count", "rating", "description"],
            "missing": []
        }
    }
    
    user_columns = get_table_columns("user")
    status["user_table"]["missing"] = [
        col for col in status["user_table"]["required"] if col not in user_columns
    ]
    
    software_columns = get_table_columns("software")
    status["software_table"]["missing"] = [
        col for col in status["software_table"]["required"] if col not in software_columns
    ]
    
    return status


def run_migrations():
    """
    执行所有迁移
    """
    print("=" * 60)
    print("数据库迁移工具")
    print("=" * 60)
    
    print("\n1. 检查迁移状态...")
    status = check_migration_status()
    
    for table, info in status.items():
        missing = info["missing"]
        print(f"   {table}: {len(info['required']) - len(missing)}/{len(info['required'])} 字段已存在")
        if missing:
            print(f"   缺失字段: {', '.join(missing)}")
    
    print("\n2. 执行迁移...")
    
    migrate_add_user_fields()
    migrate_add_software_fields()
    
    print("\n3. 验证迁移结果...")
    status = check_migration_status()
    
    all_ok = True
    for table, info in status.items():
        if info["missing"]:
            all_ok = False
            print(f"   ❌ {table}: 仍有 {len(info['missing'])} 个字段缺失")
        else:
            print(f"   ✅ {table}: 所有字段已添加")
    
    if all_ok:
        print("\n✅ 所有迁移已成功完成！")
    else:
        print("\n⚠️  部分迁移未完成")
    
    print("\n" + "=" * 60)