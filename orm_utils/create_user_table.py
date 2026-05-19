import sqlite3
import os

DB_PATH = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\data\monitor_data.db"

def create_user_table():
    print("Connecting to database: %s" % DB_PATH)
    
    try:
        conn = sqlite3.connect(DB_PATH)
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
            CREATE INDEX IF NOT EXISTS idx_user_email 
            ON user(email)
        """)
        
        conn.commit()
        conn.close()
        
        print("User table created successfully!")
        
        verify_table()
        
    except Exception as e:
        print("Error creating user table: %s" % e)


def verify_table():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        print("\nTable structure verification:")
        cursor.execute("PRAGMA table_info(user)")
        columns = cursor.fetchall()
        
        print("Column count: %d" % len(columns))
        print("Columns:")
        for col in columns:
            col_id, name, col_type, not_null, default_val, pk = col
            props = []
            if not_null:
                props.append("NOT NULL")
            if pk:
                props.append("PRIMARY KEY")
            print("  - %s (%s) %s" % (name, col_type, " ".join(props)))
        
        cursor.execute("PRAGMA index_list(user)")
        indexes = cursor.fetchall()
        print("\nIndex count: %d" % len(indexes))
        for idx in indexes:
            print("  - %s" % idx[1])
        
        conn.close()
        
    except Exception as e:
        print("Error verifying table structure: %s" % e)


def check_existing_tables():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if tables:
            print("\nExisting tables in database:")
            for table in tables:
                print("  - %s" % table[0])
        else:
            print("\nDatabase is empty, creating new table...")
        
        conn.close()
        
    except Exception as e:
        print("Error checking tables: %s" % e)


if __name__ == "__main__":
    print("=" * 60)
    print("Create user table based on models/user.py")
    print("=" * 60)
    
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print("Created directory: %s" % db_dir)
    
    check_existing_tables()
    create_user_table()
    
    print("\n" + "=" * 60)