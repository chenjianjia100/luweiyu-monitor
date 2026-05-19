import sqlite3
import config

def check_users():
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, username, email, is_staff, is_activate FROM user")
    users = cursor.fetchall()
    
    print("=== 当前数据库中的用户 ===")
    if users:
        for user in users:
            print(f"ID: {user[0]}")
            print(f"  用户名: {user[1]}")
            print(f"  邮箱: {user[2]}")
            print(f"  管理员权限: {'是' if user[3] else '否'}")
            print(f"  状态: {'激活' if user[4] else '禁用'}")
            print()
    else:
        print("数据库中没有用户")
    
    cursor.execute("SELECT COUNT(*) FROM user")
    count = cursor.fetchone()[0]
    print(f"总计: {count} 个用户")
    
    conn.close()

if __name__ == "__main__":
    check_users()