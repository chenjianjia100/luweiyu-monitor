import sqlite3
import os

DB_PATH = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\data\monitor_data.db"

def create_prompt_table():
    print("Connecting to database: %s" % DB_PATH)
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt (
                id INTEGER PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                content TEXT NOT NULL,
                remark TEXT,
                is_del BOOLEAN DEFAULT 0,
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                create_user VARCHAR(100),
                update_time DATETIME,
                update_user VARCHAR(100)
            )
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_prompt_id 
            ON prompt(id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_prompt_title 
            ON prompt(title)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_prompt_is_del 
            ON prompt(is_del)
        """)
        
        conn.commit()
        conn.close()
        
        print("Prompt table created successfully!")
        
        verify_table()
        
    except Exception as e:
        print("Error creating prompt table: %s" % e)


def verify_table():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        print("\nTable structure verification:")
        cursor.execute("PRAGMA table_info(prompt)")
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
            if default_val:
                props.append("DEFAULT %s" % default_val)
            print("  - %s (%s) %s" % (name, col_type, " ".join(props)))
        
        cursor.execute("PRAGMA index_list(prompt)")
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
    print("Create prompt table for LLM prompts management")
    print("=" * 60)
    
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print("Created directory: %s" % db_dir)
    
    check_existing_tables()
    create_prompt_table()
    
    print("\n" + "=" * 60)