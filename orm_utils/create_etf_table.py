import sqlite3
import os

DB_PATH = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\data\monitor_data.db"


def create_etf_table():
    print("Connecting to database: %s" % DB_PATH)

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS etf (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                etf_code VARCHAR(50) NOT NULL UNIQUE,
                etf_name VARCHAR(100) NOT NULL,
                tracking_index_code VARCHAR(50),
                level_1_industry VARCHAR(100),
                level_2_industry VARCHAR(100),
                fund_company VARCHAR(200),
                establish_date DATE,
                management_fee REAL,
                custody_fee REAL,
                remark TEXT,
                is_del BOOLEAN DEFAULT 0,
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                create_user VARCHAR(100),
                update_time DATETIME,
                update_user VARCHAR(100)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_etf_code
            ON etf(etf_code)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_etf_name
            ON etf(etf_name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_etf_tracking_index
            ON etf(tracking_index_code)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_etf_is_del
            ON etf(is_del)
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS etf_daily_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                etf_id INTEGER NOT NULL,
                trade_date DATE NOT NULL,
                close_price REAL,
                daily_change_percent REAL,
                trading_volume REAL,
                fund_scale REAL,
                iopv REAL,
                premium_discount_percent REAL,
                ttm_pe REAL,
                pb_ratio REAL,
                pe_percentile_5y REAL,
                dividend_yield REAL,
                avg_volume_20d REAL,
                return_1m REAL,
                return_3m REAL,
                return_1y REAL,
                max_drawdown_1y REAL,
                update_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_del BOOLEAN DEFAULT 0,
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                create_user VARCHAR(100),
                UNIQUE(etf_id, trade_date),
                FOREIGN KEY (etf_id) REFERENCES etf(id)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_etf_daily_etf_id
            ON etf_daily_metrics(etf_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_etf_daily_trade_date
            ON etf_daily_metrics(trade_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_etf_daily_is_del
            ON etf_daily_metrics(is_del)
        """)

        conn.commit()
        conn.close()

        print("ETF tables created successfully!")

        verify_table()

    except Exception as e:
        print("Error creating ETF tables: %s" % e)


def verify_table():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        for table_name in ['etf', 'etf_daily_metrics']:
            print("\n" + "=" * 60)
            print("Table: %s" % table_name)
            print("=" * 60)

            cursor.execute("PRAGMA table_info(%s)" % table_name)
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

            cursor.execute("PRAGMA index_list(%s)" % table_name)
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
    print("Create ETF tables for industry ETF management")
    print("=" * 60)

    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print("Created directory: %s" % db_dir)

    check_existing_tables()
    create_etf_table()

    print("\n" + "=" * 60)
