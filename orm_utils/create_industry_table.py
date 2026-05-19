import sqlite3
import os

DB_PATH = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\data\monitor_data.db"

def create_industry_table():
    print("Connecting to database: %s" % DB_PATH)
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS industry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                industry_code VARCHAR(50) NOT NULL UNIQUE,
                industry_name VARCHAR(100) NOT NULL,
                component_count INTEGER DEFAULT 0,
                static_pe REAL,
                static_pe_percentile REAL,
                ttm_pe REAL,
                ttm_pe_percentile REAL,
                pb_ratio REAL,
                pb_ratio_percentile REAL,
                static_dividend_yield REAL,
                static_dividend_yield_percentile REAL,
                is_del BOOLEAN DEFAULT 0,
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                create_user VARCHAR(100),
                update_time DATETIME,
                update_user VARCHAR(100)
            )
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_industry_code 
            ON industry(industry_code)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_industry_name 
            ON industry(industry_name)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_industry_is_del 
            ON industry(is_del)
        """)
        
        conn.commit()
        conn.close()
        
        print("Industry table created successfully!")
        
        verify_table()
        
    except Exception as e:
        print("Error creating industry table: %s" % e)


def verify_table():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        print("\nTable structure verification:")
        cursor.execute("PRAGMA table_info(industry)")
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
        
        cursor.execute("PRAGMA index_list(industry)")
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
    print("Create industry table for stock market index data")
    print("=" * 60)
    
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print("Created directory: %s" % db_dir)
    
    check_existing_tables()
    create_industry_table()
    
    print("\n" + "=" * 60)